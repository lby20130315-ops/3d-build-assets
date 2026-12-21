#!/usr/bin/env python3
"""Search the 3d-build-assets open-source 3D asset manifest.

Examples:
  python3 scripts/search_assets.py --query "image to 3d" --commercial allowed
  python3 scripts/search_assets.py --scene education --limit 10
  python3 scripts/search_assets.py --category cad --json
  python3 scripts/search_assets.py --category ai-generation --commercial only --sort stars
"""
from __future__ import annotations

import argparse
import json
import re
import sys

from common import (
    COMMERCIAL_CHOICES,
    COMMERCIAL_HELP,
    as_list,
    commercial_ok,
    load_assets,
    print_table,
)

STOPWORDS = {
    "to", "for", "the", "a", "an", "and", "or", "of", "in", "on", "with", "by",
    "de", "from", "model", "models", "tool", "tools",
}

FIELD_WEIGHTS = [
    ("id", 6),
    ("name", 5),
    ("tags", 4),
    ("subcategory", 3),
    ("category", 2),
    ("outputs", 2),
    ("inputs", 2),
    ("scenes", 2),
    ("note", 2),
    ("license", 1),
]


def tokenize(query: str):
    return [t for t in re.split(r"[\s,;/|]+", query.lower().strip()) if t and t not in STOPWORDS]


def field_text(asset, key):
    value = asset.get(key)
    if isinstance(value, list):
        return " ".join(str(v) for v in value).lower()
    return str(value or "").lower()


def score_asset(asset, query: str, tokens):
    q = query.lower().strip()
    score = 0
    if q:
        for key, weight in FIELD_WEIGHTS:
            if q in field_text(asset, key):
                score += weight * 3
    for tok in tokens:
        for key, weight in FIELD_WEIGHTS:
            if tok in field_text(asset, key):
                score += weight
    return score


def matches_filters(asset, args, tokens, query):
    if args.category and asset.get("category") != args.category:
        return False
    if args.scene and args.scene not in asset.get("scenes", []):
        return False
    if args.license_class and asset.get("license_class") != args.license_class:
        return False
    if args.runtime:
        runtimes = set(asset.get("runtime", []))
        if not runtimes.intersection(args.runtime):
            return False
    if not commercial_ok(asset, args.commercial):
        return False
    if query:
        hay = " ".join(field_text(asset, k) for k, _ in FIELD_WEIGHTS)
        if not all(tok in hay for tok in tokens):
            return False
    return True


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Search open-source 3D model assets (3d-build-assets skill).",
        epilog="Commercial modes: " + COMMERCIAL_HELP,
    )
    p.add_argument("-q", "--query", default="", help="free-text keywords, e.g. 'pbr image to 3d'")
    p.add_argument("-c", "--category", help="ai-generation | parametric-human | asset-library | cad | modeling-tool | reconstruction | render-engine | optimization | dataset")
    p.add_argument("-s", "--scene", help="education | game | ecommerce | architecture | mechanical | culture | character | web | rapid-prototype | maker | scene")
    p.add_argument("--runtime", action="append", help="filter by runtime (repeatable or comma separated): local-gpu, browser, cli, python-lib, blender-addon, online-service ...")
    p.add_argument("--license-class", help="cc0 | permissive | copyleft | attribution | conditional | research-only | mixed | unknown")
    p.add_argument("--commercial", choices=COMMERCIAL_CHOICES, default="any", help=COMMERCIAL_HELP)
    p.add_argument("--sort", choices=["relevance", "stars", "name"], default="relevance")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = p.parse_args(argv)

    args.runtime = [r for chunk in as_list(args.runtime) for r in as_list(chunk)]
    assets, meta = load_assets()
    query = args.query.strip()
    tokens = tokenize(query)

    hits = []
    for asset in assets:
        if not matches_filters(asset, args, tokens, query):
            continue
        hits.append((score_asset(asset, query, tokens), asset))

    if args.sort == "name" or (args.sort == "relevance" and not query):
        hits.sort(key=lambda x: (-(x[1].get("stars") or 0), x[1]["id"]))
    elif args.sort == "stars":
        hits.sort(key=lambda x: (-(x[1].get("stars") or 0), x[1]["id"]))
    else:
        hits.sort(key=lambda x: (-x[0], -(x[1].get("stars") or 0), x[1]["id"]))

    total = len(hits)
    hits = hits[: max(0, args.limit)]

    if args.json:
        payload = {
            "query": query,
            "filters": {
                "category": args.category,
                "scene": args.scene,
                "runtime": args.runtime,
                "license_class": args.license_class,
                "commercial": args.commercial,
            },
            "total": total,
            "returned": len(hits),
            "assets": [a for _, a in hits],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"3d-build-assets · manifest updated {meta.get('updated_at')} · {total} match(es), showing {len(hits)}")
    if not hits:
        print("No match. Try broader keywords or drop filters (e.g. --commercial any).")
        return 0

    rows = []
    for _, a in hits:
        rows.append([
            a.get("stars") if a.get("stars") is not None else "—",
            a["id"],
            a.get("category", ""),
            a.get("commercial", ""),
            a.get("license_class", ""),
            a.get("license", ""),
            a.get("name", ""),
        ])
    print_table(
        ["stars", "id", "category", "commercial", "license_class", "license", "name"],
        rows,
        max_widths=[7, 24, 17, 11, 13, 34, 32],
    )
    print("\n→ 详情：python3 scripts/resolve_asset.py <id>   ·  商用前请核对仓库 LICENSE 原文。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Show full details for one asset id from the 3d-build-assets manifest.

Examples:
  python3 scripts/resolve_asset.py hunyuan3d-2.1
  python3 scripts/resolve_asset.py trellis --json
  python3 scripts/resolve_asset.py "makehuman"
"""
from __future__ import annotations

import argparse
import json
import sys

from common import load_assets, short_list


def find_asset(assets, key):
    key = key.strip().lower()
    exact = [a for a in assets if a["id"].lower() == key]
    if exact:
        return exact, []
    fuzzy = [
        a for a in assets
        if key in a["id"].lower()
        or key in a.get("name", "").lower()
        or any(key in t.lower() for t in a.get("tags", []))
    ]
    return [], fuzzy


def show(asset):
    order = [
        "id", "name", "category", "subcategory", "license", "license_class",
        "commercial", "stars", "repo", "homepage", "runtime", "inputs", "outputs",
        "formats", "scenes", "tags", "install", "note",
    ]
    print(f"# {asset.get('name')}  ({asset.get('id')})")
    for key in order:
        if key not in asset:
            continue
        value = asset[key]
        if isinstance(value, list):
            value = short_list([str(v) for v in value])
        if value is None or value == "":
            value = "—"
        print(f"{key:14s}: {value}")
    print("\n许可证提示：license_class/commercial 为筛选辅助；商用前请打开仓库 LICENSE 原文确认。")


def main(argv=None):
    p = argparse.ArgumentParser(description="Resolve one 3D asset by id from the 3d-build-assets manifest.")
    p.add_argument("asset_id", help="asset id, or a keyword such as 'hunyuan'")
    p.add_argument("--json", action="store_true", help="print raw JSON")
    args = p.parse_args(argv)

    assets, meta = load_assets()
    exact, fuzzy = find_asset(assets, args.asset_id)

    if exact:
        asset = exact[0]
    elif len(fuzzy) == 1:
        asset = fuzzy[0]
    elif len(fuzzy) > 1:
        print(f"'{args.asset_id}' 匹配到多个资产，请用更精确的 id：")
        for a in sorted(fuzzy, key=lambda x: -(x.get("stars") or 0)):
            print(f"  - {a['id']}  ({a.get('name')})")
        return 1
    else:
        print(f"未找到 '{args.asset_id}'。运行 `python3 scripts/search_assets.py --query <kw>` 查看可选项。")
        return 1

    if args.json:
        print(json.dumps(asset, ensure_ascii=False, indent=2))
    else:
        show(asset)
    return 0


if __name__ == "__main__":
    sys.exit(main())

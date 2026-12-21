#!/usr/bin/env python3
"""Build a slot-by-slot asset plan for a 3D Build scenario.

Examples:
  python3 scripts/plan_scene.py --list
  python3 scripts/plan_scene.py --scene education --commercial allowed
  python3 scripts/plan_scene.py --scene mechanical --platform web --json
"""
from __future__ import annotations

import argparse
import json
import sys

from common import (
    COMMERCIAL_CHOICES,
    COMMERCIAL_HELP,
    asset_index,
    commercial_ok,
    load_assets,
    load_scenarios,
    print_table,
)


def filter_ids(ids, index, mode):
    out = []
    for aid in ids:
        a = index.get(aid)
        if a and commercial_ok(a, mode):
            out.append(a)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Plan assets for a 3D Build scenario (3d-build-assets skill).")
    p.add_argument("-s", "--scene", help="scene id, e.g. education / game / mechanical")
    p.add_argument("--platform", default="", help="optional: web | desktop | mobile | unity | unreal | blender ...")
    p.add_argument("--commercial", choices=COMMERCIAL_CHOICES, default="any", help=COMMERCIAL_HELP)
    p.add_argument("--list", action="store_true", help="list all scene ids")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    scenes = load_scenarios()
    assets, meta = load_assets()
    index = asset_index(assets)

    if args.list or not args.scene:
        rows = [[s["id"], s["name"], ", ".join(s.get("platforms", []))] for s in scenes]
        if args.json:
            print(json.dumps([{"id": s["id"], "name": s["name"], "platforms": s.get("platforms", [])} for s in scenes], ensure_ascii=False, indent=2))
        else:
            print_table(["id", "name", "platforms"], rows, max_widths=[18, 28, 40])
        return 0

    scene = next((s for s in scenes if s["id"] == args.scene), None)
    if not scene:
        print(f"未知场景 '{args.scene}'。可用：{', '.join(s['id'] for s in scenes)}")
        return 1

    plan = {}
    for slot, ids in scene.get("slots", {}).items():
        plan[slot] = filter_ids(ids, index, args.commercial)

    if args.json:
        print(json.dumps({
            "scene": scene,
            "commercial": args.commercial,
            "platform": args.platform or None,
            "plan": plan,
            "manifest_updated_at": meta.get("updated_at"),
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"Scene: {scene['id']} — {scene['name']}")
    print(f"Goal: {scene.get('goal', '')}")
    print(f"Platforms: {', '.join(scene.get('platforms', []))}" + (f"  ·  requested: {args.platform}" if args.platform else ""))
    budget = scene.get("budget", {})
    if budget:
        print("Budget (starting points): " + ", ".join(f"{k}={v}" for k, v in budget.items()))
    desc = {"any": "全部资产（含仅研究与未声明）", "allowed": "可商用（yes + conditional）", "only": "仅无条件可商用（yes）"}
    print(f"Commercial filter: {args.commercial} — {desc[args.commercial]}")
    print()

    for slot, items in plan.items():
        print(f"[{slot}]")
        if not items:
            print("  (no candidate passes the filter — try --commercial any)")
            continue
        for a in items:
            stars = a.get("stars")
            print(
                f"  - {a['id']:<22} {a.get('name', ''):<36} "
                f"license={a.get('license_class')}/{a.get('commercial')}"
                + (f"  stars={stars}" if stars else "")
            )
        print()

    if scene.get("steps"):
        print("Next steps:")
        for i, step in enumerate(scene["steps"], 1):
            print(f"  {i}. {step}")
        print()
    if scene.get("pitfalls"):
        print("Pitfalls:")
        for item in scene["pitfalls"]:
            print(f"  ! {item}")
        print()
    print("→ 详情：python3 scripts/resolve_asset.py <id>   ·  许可核对与格式规范见 references/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

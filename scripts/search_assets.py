#!/usr/bin/env python3
"""搜索 data/assets.json 中的开源 3D 资产。

示例：
  python3 scripts/search_assets.py --query "image to 3d" --commercial allowed
  python3 scripts/search_assets.py --category cad --commercial only
  python3 scripts/search_assets.py --scene education --runtime web
  python3 scripts/search_assets.py --query human --json
"""
from __future__ import annotations

import argparse
import sys

from common import (
    COMMERCIAL_LABEL,
    format_asset_line,
    load_assets_doc,
    normalize_category,
    print_json,
)


def score(a: dict, q: str) -> int:
    hay = " ".join(
        [
            a.get("id", ""),
            a.get("name", ""),
            a.get("subcategory", ""),
            a.get("note", ""),
            a.get("category", ""),
            " ".join(a.get("tags", [])),
            " ".join(a.get("scenes", [])),
            " ".join(a.get("inputs", [])),
            " ".join(a.get("outputs", [])),
            " ".join(a.get("formats", [])),
            " ".join(a.get("runtime", [])),
        ]
    ).lower()
    tokens = [t for t in q.lower().split() if t]
    s = 0
    for t in tokens:
        if t in a.get("id", "").lower() or t in a.get("name", "").lower():
            s += 5
        if t in hay:
            s += 1
    return s


def main(argv: list[str] | None = None) -> int:
    doc = load_assets_doc()
    enums = doc.get("enums", {})
    p = argparse.ArgumentParser(description="搜索开源 3D 资产清单")
    p.add_argument("-q", "--query", help="关键词（中英文均可，多个词空格分隔）")
    p.add_argument("-c", "--category", help=f"类别：{' / '.join(enums.get('category', []))}")
    p.add_argument("-s", "--scene", help="场景 id（education/game/ecommerce/...）")
    p.add_argument("--runtime", help="运行环境，如 web / desktop / cli / cloud")
    p.add_argument("--license-class", dest="license_class", help=f"许可分类：{' / '.join(enums.get('license_class', []))}")
    p.add_argument(
        "--commercial",
        choices=["any", "allowed", "only"],
        default="any",
        help="any=全部；allowed=yes+conditional；only=仅 yes",
    )
    p.add_argument("--sort", choices=["relevance", "stars", "name"], default="relevance")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true", help="输出 JSON")
    args = p.parse_args(argv)

    cat = normalize_category(args.category)
    if cat and cat not in enums.get("category", []):
        print(f"未知类别 {args.category!r}；可用：{', '.join(enums.get('category', []))}", file=sys.stderr)
        return 2

    items = list(doc["assets"])
    if args.query:
        q = args.query.strip().lower()
        items = [a for a in items if score(a, q) > 0]
    if cat:
        items = [a for a in items if a["category"] == cat]
    if args.scene:
        s = args.scene.strip().lower()
        items = [a for a in items if s in [x.lower() for x in a.get("scenes", [])]]
    if args.runtime:
        r = args.runtime.strip().lower()
        items = [a for a in items if any(r in x.lower() for x in a.get("runtime", []))]
    if args.license_class:
        lc = args.license_class.strip().lower()
        items = [a for a in items if (a.get("license_class") or "").lower() == lc]
    if args.commercial == "allowed":
        items = [a for a in items if a.get("commercial") in ("yes", "conditional")]
    elif args.commercial == "only":
        items = [a for a in items if a.get("commercial") == "yes"]

    if args.sort == "stars":
        items.sort(key=lambda a: -(a.get("stars") or 0))
    elif args.sort == "name":
        items.sort(key=lambda a: a["name"].lower())
    elif args.query:
        q = args.query.strip().lower()
        items.sort(key=lambda a: (-score(a, q), -(a.get("stars") or 0)))

    total = len(items)
    items = items[: args.limit]

    if args.json:
        print_json({"count": total, "returned": len(items), "assets": items})
        return 0

    if not items:
        print("没有匹配的资产。试试放宽 --commercial 或换个关键词；也可以 --list 场景计划。")
        return 1

    print(f"命中 {total} 条，显示 {len(items)} 条（数据更新至 {doc.get('updated_at', '?')}；许可是筛选辅助，商用前请核对 LICENSE）\n")
    for a in items:
        line = format_asset_line(a)
        print(line)
        print()
    print("提示：python3 scripts/resolve_asset.py <id> 查看详情；--json 输出完整字段。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

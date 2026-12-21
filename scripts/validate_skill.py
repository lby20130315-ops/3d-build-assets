#!/usr/bin/env python3
"""Self-check the 3d-build-assets skill package.

Checks:
  - SKILL.md frontmatter (name / description) and relative links to files
  - data/assets.json schema, enums, unique ids, URLs
  - data/scenarios.json slot references
  - every reference/template/script file is reachable from SKILL.md
  - all python scripts parse

Exit code 0 = OK (warnings allowed), 1 = errors found.
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CATEGORIES = ["ai-generation", "parametric-human", "asset-library", "cad", "modeling-tool", "reconstruction", "render-engine", "optimization", "dataset"]
LICENSE_CLASSES = ["cc0", "permissive", "copyleft", "attribution", "conditional", "research-only", "mixed", "unknown"]
COMMERCIAL = ["yes", "conditional", "no", "unknown"]

REQUIRED_ASSET_FIELDS = ["id", "name", "category", "license", "license_class", "commercial", "scenes", "tags", "note"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    errors, warnings = [], []

    # ---------- SKILL.md ----------
    skill_path = os.path.join(ROOT, "SKILL.md")
    if not os.path.exists(skill_path):
        errors.append("SKILL.md missing")
        skill_text = ""
    else:
        skill_text = read(skill_path)
        m = re.match(r"^---\n(.*?)\n---\n", skill_text, re.S)
        if not m:
            errors.append("SKILL.md: missing YAML frontmatter block")
        else:
            fm = m.group(1)
            for field in ("name", "description"):
                if not re.search(rf"^{field}:\s*\S", fm, re.M):
                    errors.append(f"SKILL.md: frontmatter missing '{field}'")
            name_m = re.search(r"^name:\s*(.+)$", fm, re.M)
            if name_m and name_m.group(1).strip() != os.path.basename(ROOT):
                warnings.append(
                    f"SKILL.md name '{name_m.group(1).strip()}' != folder '{os.path.basename(ROOT)}' (rename folder when installing)"
                )

        # local links & path mentions
        linked = set()
        for target in re.findall(r"\]\(([^)#]+)\)", skill_text):
            target = target.strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            linked.add(os.path.normpath(target))
            if not os.path.exists(os.path.join(ROOT, target)):
                errors.append(f"SKILL.md links to missing file: {target}")
        for target in re.findall(r"(?<![\w/])((?:references|templates|scripts|data)/[\w.\-/]+\.\w+)", skill_text):
            linked.add(os.path.normpath(target))
            if not os.path.exists(os.path.join(ROOT, target)):
                errors.append(f"SKILL.md mentions missing file: {target}")
        for sub in ("references", "templates", "scripts"):
            d = os.path.join(ROOT, sub)
            if os.path.isdir(d):
                for fn in sorted(os.listdir(d)):
                    if fn.startswith(".") or fn == "__pycache__":
                        continue
                    rel = os.path.join(sub, fn)
                    if os.path.isdir(os.path.join(ROOT, rel)):
                        continue
                    if rel not in linked:
                        warnings.append(f"{rel} is not referenced from SKILL.md")

    # ---------- assets.json ----------
    assets_path = os.path.join(ROOT, "data", "assets.json")
    assets, meta = [], {}
    try:
        data = json.loads(read(assets_path))
        meta = data.get("meta", data)
        assets = data["assets"]
        for key in ("schema_version", "updated_at", "assets"):
            if key not in data:
                errors.append(f"assets.json: missing top-level '{key}'")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"assets.json: cannot parse ({exc})")

    ids = set()
    for i, a in enumerate(assets):
        tag = a.get("id") or f"index {i}"
        for field in REQUIRED_ASSET_FIELDS:
            if field not in a or a[field] in (None, "", []):
                errors.append(f"asset '{tag}': missing/empty '{field}'")
        if a.get("id") in ids:
            errors.append(f"asset '{tag}': duplicate id")
        ids.add(a.get("id"))
        if not re.match(r"^[a-z0-9][a-z0-9.\-]*$", str(a.get("id", ""))):
            errors.append(f"asset '{tag}': id must be lowercase slug (a-z, 0-9, '.', '-')")
        if a.get("category") not in CATEGORIES:
            errors.append(f"asset '{tag}': unknown category '{a.get('category')}'")
        if a.get("license_class") not in LICENSE_CLASSES:
            errors.append(f"asset '{tag}': unknown license_class '{a.get('license_class')}'")
        if a.get("commercial") not in COMMERCIAL:
            errors.append(f"asset '{tag}': unknown commercial '{a.get('commercial')}'")
        for key in ("repo", "homepage"):
            val = a.get(key)
            if val is not None and not str(val).startswith(("http://", "https://")):
                errors.append(f"asset '{tag}': {key} is not an http(s) URL")
        if a.get("stars") is not None and not isinstance(a.get("stars"), int):
            errors.append(f"asset '{tag}': stars must be int or null")
        for key in ("runtime", "inputs", "outputs", "formats", "scenes", "tags"):
            if not isinstance(a.get(key, []), list):
                errors.append(f"asset '{tag}': '{key}' must be a list")

    # ---------- scenarios.json ----------
    scenes_path = os.path.join(ROOT, "data", "scenarios.json")
    scene_ids, scenes = set(), []
    try:
        sdata = json.loads(read(scenes_path))
        scenes = sdata["scenes"]
    except Exception as exc:  # noqa: BLE001
        errors.append(f"scenarios.json: cannot parse ({exc})")

    for s in scenes:
        sid = s.get("id", "?")
        if sid in scene_ids:
            errors.append(f"scenario '{sid}': duplicate id")
        scene_ids.add(sid)
        for field in ("name", "goal", "slots", "steps", "pitfalls"):
            if not s.get(field):
                errors.append(f"scenario '{sid}': missing '{field}'")
        for slot, aids in s.get("slots", {}).items():
            if not isinstance(aids, list) or not aids:
                errors.append(f"scenario '{sid}': slot '{slot}' must be a non-empty list")
                continue
            for aid in aids:
                if aid not in ids:
                    errors.append(f"scenario '{sid}': slot '{slot}' references unknown asset '{aid}'")

    for a in assets:
        for sc in a.get("scenes", []):
            if scene_ids and sc not in scene_ids:
                errors.append(f"asset '{a.get('id')}': scene '{sc}' not defined in scenarios.json")

    uncovered = sorted(sc for sc in scene_ids if not any(sc in a.get("scenes", []) for a in assets))
    if uncovered:
        warnings.append("scenes with no asset pointing at them: " + ", ".join(uncovered))

    # ---------- scripts syntax ----------
    scripts_dir = os.path.join(ROOT, "scripts")
    for fn in sorted(os.listdir(scripts_dir)):
        if fn.endswith(".py"):
            path = os.path.join(scripts_dir, fn)
            try:
                ast.parse(read(path))
            except SyntaxError as exc:
                errors.append(f"scripts/{fn}: syntax error ({exc})")

    # ---------- summary ----------
    from collections import Counter

    print(f"3d-build-assets self-check @ {ROOT}")
    print(f"assets: {len(assets)} · scenarios: {len(scenes)} · updated_at: {meta.get('updated_at', '?')}")
    print("by category:      " + ", ".join(f"{k}={v}" for k, v in sorted(Counter(a.get('category') for a in assets).items())))
    print("by license_class: " + ", ".join(f"{k}={v}" for k, v in sorted(Counter(a.get('license_class') for a in assets).items())))
    print("by commercial:    " + ", ".join(f"{k}={v}" for k, v in sorted(Counter(a.get('commercial') for a in assets).items())))
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        print(f"FAILED with {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"OK ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())

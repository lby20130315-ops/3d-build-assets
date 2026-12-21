"""data/assets.json 与 data/scenarios.json 的读取与格式化工具。"""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_PATH = ROOT / "data" / "assets.json"
SCENARIOS_PATH = ROOT / "data" / "scenarios.json"


def _load(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_assets_doc() -> dict:
    return _load(ASSETS_PATH)


def load_scenarios_doc() -> dict:
    return _load(SCENARIOS_PATH)


def load_assets() -> list[dict]:
    return load_assets_doc()["assets"]


def load_scenarios() -> list[dict]:
    return load_scenarios_doc()["scenes"]


def get_asset(asset_id: str) -> dict | None:
    for a in load_assets():
        if a["id"] == asset_id:
            return a
    return None


def get_scenario(scene_id: str) -> dict | None:
    for s in load_scenarios():
        if s["id"] == scene_id:
            return s
    return None


COMMERCIAL_LABEL = {
    "yes": "✅ 可商用",
    "conditional": "⚠️ 有条件商用",
    "no": "🚫 非商用（研究/教育等）",
    "unknown": "❓ 许可未明确，需核对",
}


_ALIASES = {
    "ai": "ai-generation",
    "aigc": "ai-generation",
    "gen": "ai-generation",
    "text-to-3d": "ai-generation",
    "image-to-3d": "ai-generation",
    "human": "parametric-human",
    "parametric": "parametric-human",
    "assets": "asset-library",
    "library": "asset-library",
    "mechanical": "cad",
    "industrial": "cad",
    "tools": "modeling-tool",
    "tool": "modeling-tool",
    "recon": "reconstruction",
    "engine": "render-engine",
    "render": "render-engine",
    "optimize": "optimization",
    "optimization": "optimization",
    "data": "dataset",
}


def normalize_category(value: str | None) -> str | None:
    if not value:
        return None
    v = value.strip().lower()
    return _ALIASES.get(v, v)


def truncate(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    return text[: max(1, width - 1)] + "…"


def format_asset_line(a: dict, width: int = 78) -> str:
    mark = COMMERCIAL_LABEL.get(a.get("commercial", "unknown"), a.get("commercial", "?"))
    stars = a.get("stars") or 0
    star_txt = f"★{stars/1000:.1f}k" if stars >= 1000 else f"★{stars}"
    head = f"{a['id']}  [{a['category']}] {a['name']}  {mark}  {star_txt}"
    note = truncate(a.get("note", "").replace("\n", " "), width)
    return f"{head}\n     └ {note}"


def print_json(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def terminal_width(default: int = 100) -> int:
    try:
        return min(shutil_terminal_size(), 140)
    except Exception:
        return default


def shutil_terminal_size() -> int:
    import shutil

    return shutil.get_terminal_size((100, 20)).columns

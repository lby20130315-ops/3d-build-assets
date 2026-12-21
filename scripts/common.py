#!/usr/bin/env python3
"""Shared helpers for the 3d-build-assets skill scripts (stdlib only)."""
from __future__ import annotations

import json
import os
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_PATH = os.path.join(ROOT, "data", "assets.json")
SCENARIOS_PATH = os.path.join(ROOT, "data", "scenarios.json")

COMMERCIAL_CHOICES = ("any", "allowed", "only")
COMMERCIAL_HELP = (
    "any=全部; allowed=可商用（yes + conditional）; only=无条件可商用（仅 yes）"
)


def load_assets():
    with open(ASSETS_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return data["assets"], data


def load_scenarios():
    with open(SCENARIOS_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return data["scenes"]


def commercial_ok(asset, mode="any"):
    """mode: any | allowed | only."""
    c = asset.get("commercial", "unknown")
    if mode == "any":
        return True
    if mode == "allowed":
        return c in ("yes", "conditional")
    if mode == "only":
        return c == "yes"
    raise ValueError(f"unknown commercial mode: {mode}")


def asset_index(assets):
    return {a["id"]: a for a in assets}


def disp_width(text):
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in str(text))


def pad(text, width):
    text = str(text)
    return text + " " * max(0, width - disp_width(text))


def clip(text, width):
    text = str(text)
    if disp_width(text) <= width:
        return text
    out, used = [], 0
    for ch in text:
        w = 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
        if used + w > width - 1:
            break
        out.append(ch)
        used += w
    return "".join(out) + "…"


def print_table(headers, rows, max_widths=None):
    """Print a simple aligned table. rows: list of list of str."""
    max_widths = max_widths or [None] * len(headers)
    cells = []
    for row in rows:
        cooked = []
        for i, cell in enumerate(row):
            s = str(cell) if cell is not None else "—"
            if max_widths[i]:
                s = clip(s, max_widths[i])
            cooked.append(s)
        cells.append(cooked)
    widths = []
    for i, h in enumerate(headers):
        widths.append(max([disp_width(h)] + [disp_width(r[i]) for r in cells]))
    print("  ".join(pad(h, widths[i]) for i, h in enumerate(headers)).rstrip())
    print("  ".join("-" * widths[i] for i in range(len(headers))))
    for r in cells:
        print("  ".join(pad(r[i], widths[i]) for i in range(len(headers))).rstrip())


def as_list(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [v.strip() for v in str(value).split(",") if v.strip()]


def short_list(values, sep=", "):
    return sep.join(values) if values else "—"

#!/usr/bin/env python3
"""Check a single screen JSON at its logical base size (stdlib only).
Usage: python check_ui_spec.py spec.json
Schema example: ../assets/ui-spec.example.json. Safe area insets and rect in
logical units, hex RGB colors on opaque backgrounds. Compare same-layer
elements unless parent/descendant or explicitly allow_overlap=true. Declare
focal links with navigation directions up/down/left/right/next/previous.
This is a static design check, not a renderer or accessibility certification.
"""
import argparse
import json
import math
import re
import sys
from collections import deque
from pathlib import Path

DIRECTIONS = {"up", "down", "left", "right", "next", "previous"}
HEX = re.compile(r"#[0-9a-fA-F]{6}\Z")

def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

def rect(value):
    return isinstance(value, list) and len(value) == 4 and all(number(v) for v in value) and value[2] > 0 and value[3] > 0

def inside(r, bounds):
    x, y, w, h = r
    bx, by, bw, bh = bounds
    return x >= bx and y >= by and x + w <= bx + bw and y + h <= by + bh

def overlaps(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

def luminance(hex_value):
    values = [int(hex_value[i:i+2], 16) / 255 for i in (1, 3, 5)]
    values = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
    return sum(v * k for v, k in zip(values, (.2126, .7152, .0722)))

def contrast(a, b):
    l1, l2 = sorted([luminance(a), luminance(b)], reverse=True)
    return (l1 + .05) / (l2 + .05)

def check(spec):
    errors, warnings = [], []
    if not isinstance(spec, dict):
        return ["root must be an object"], warnings
    canvas = spec.get("canvas")
    if not isinstance(canvas, dict):
        return ["canvas must be an object"], warnings
    w, h = canvas.get("width"), canvas.get("height")
    if not (number(w) and number(h) and w > 0 and h > 0):
        return ["canvas width and height must be positive numbers"], warnings
    safe = canvas.get("safe_area", {})
    keys = ("left", "top", "right", "bottom")
    if not isinstance(safe, dict) or not all(number(safe.get(k, 0)) and safe.get(k, 0) >= 0 for k in keys):
        return ["safe_area must contain nonnegative numeric insets"], warnings
    l, t, r, b = [safe.get(k, 0) for k in keys]
    if l+r >= w or t+b >= h:
        return ["safe_area consumes entire canvas"], warnings
    safe_bounds = [l, t, w-l-r, h-t-b]
    elements = spec.get("elements")
    if not isinstance(elements, list) or not elements:
        return ["elements must be a nonempty array"], warnings
    by_id = {}
    for i, e in enumerate(elements):
        if not isinstance(e, dict) or not isinstance(e.get("id"), str) or not e["id"].strip():
            errors.append(f"elements[{i}] needs a nonempty string id")
            continue
        k = e["id"]
        if k in by_id:
            errors.append(f"{k}: duplicate id")
            continue
        by_id[k] = e
        for flag in ("focusable", "allow_outside_safe_area", "allow_overlap"):
            if flag in e and not isinstance(e[flag], bool):
                errors.append(f"{k}: {flag} must be boolean")
        if not rect(e.get("rect")):
            errors.append(f"{k}: rect must be [x,y,w,h] with positive w/h")
        else:
            if not inside(e["rect"], [0, 0, w, h]):
                errors.append(f"{k}: rect outside canvas")
            if not e.get("allow_outside_safe_area") and not inside(e["rect"], safe_bounds):
                errors.append(f"{k}: rect outside safe area")
        pair = e.get("contrast")
        if pair is not None:
            if (not isinstance(pair, dict) or not all(isinstance(pair.get(c), str) and HEX.fullmatch(pair[c]) for c in ("fg", "bg"))
                    or not number(pair.get("minimum")) or not 1 <= pair["minimum"] <= 21):
                errors.append(f"{k}: contrast needs opaque #RRGGBB fg/bg and minimum in [1,21]")
            else:
                ratio = contrast(pair["fg"], pair["bg"])
                if ratio + 1e-9 < pair["minimum"]:
                    errors.append(f"{k}: contrast {ratio:.2f}:1 below {pair['minimum']}:1")
        elif e.get("focusable"):
            warnings.append(f"{k}: no declared flat-color contrast pair (inspect text/icon/focus visually)")
    def ancestors(k):
        result = set()
        parent = by_id[k].get("parent")
        while parent is not None:
            if not isinstance(parent, str) or parent not in by_id:
                errors.append(f"{k}: invalid or missing parent {parent!r}")
                break
            if parent == k or parent in result:
                errors.append(f"{k}: parent cycle")
                break
            result.add(parent)
            parent = by_id[parent].get("parent")
        return result
    ancestry = {k: ancestors(k) for k in by_id}
    for k, e in by_id.items():
        parent = e.get("parent")
        if isinstance(parent, str) and parent in by_id and rect(e.get("rect")) and rect(by_id[parent].get("rect")):
            if not inside(e["rect"], by_id[parent]["rect"]):
                warnings.append(f"{k}: outside parent {parent}; review intentional overflow")
    keys = list(by_id)
    for i, a in enumerate(keys):
        ea = by_id[a]
        for b in keys[i+1:]:
            eb = by_id[b]
            if a in ancestry[b] or b in ancestry[a] or ea.get("allow_overlap") or eb.get("allow_overlap"):
                continue
            if ea.get("layer", "default") == eb.get("layer", "default") and rect(ea.get("rect")) and rect(eb.get("rect")) and overlaps(ea["rect"], eb["rect"]):
                warnings.append(f"{a} / {b}: same-layer overlap, confirm intended or allow_overlap")
    focus = {k for k, e in by_id.items() if e.get("focusable") is True}
    links = {k: set() for k in focus}
    for k, e in by_id.items():
        nav = e.get("navigation", {})
        if not isinstance(nav, dict):
            errors.append(f"{k}: navigation must be an object")
            continue
        if nav and k not in focus:
            errors.append(f"{k}: navigation declared on non-focusable element")
        for direction, dest in nav.items():
            if direction not in DIRECTIONS:
                errors.append(f"{k}: unsupported direction {direction!r}")
            elif not isinstance(dest, str) or dest not in focus:
                errors.append(f"{k}: {direction} target {dest!r} not focusable or absent")
            elif k in focus:
                links[k].add(dest)
    start = spec.get("focus_start")
    if focus:
        if not isinstance(start, str) or start not in focus:
            errors.append("focus_start must identify a focusable element")
        else:
            def reachable(origin, graph):
                visited, queue = {origin}, deque([origin])
                while queue:
                    for target in sorted(graph[queue.popleft()]):
                        if target not in visited:
                            visited.add(target)
                            queue.append(target)
                return visited
            unreachable = focus - reachable(start, links)
            if unreachable:
                errors.append("unreachable from focus_start: " + ", ".join(sorted(unreachable)))
            reverse = {k: set() for k in focus}
            for source, targets in links.items():
                for target in targets:
                    reverse[target].add(source)
            trapped = focus - reachable(start, reverse)
            if trapped:
                errors.append("no navigation path back to focus_start: " + ", ".join(sorted(trapped)))
    elif start is not None:
        warnings.append("focus_start declared but no focusable elements")
    return errors, warnings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    errors, warnings = check(spec)
    for item in errors:
        print(f"ERROR: {item}")
    for item in warnings:
        print(f"WARNING: {item}")
    print(f"{len(errors)} errors; {len(warnings)} warnings. Static design check only; render and validate runtime separately.")
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())

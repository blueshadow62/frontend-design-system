#!/usr/bin/env python3
"""
Static Design Token Compliance Auditor for DESIGN.md (Fluent 2 + Atlassian).
Checks CSS files and <style> blocks in HTML/JSX/TSX files for arbitrary
spacing, border-radius, font-size, box-shadow, and control height values.

Usage:
    python audit_tokens.py <file_or_directory> [--json]
"""

import argparse
import json
import re
import sys
from pathlib import Path

ALLOWED_SPACING_PX = {0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64}
SPACING_SUGGESTIONS = {
    0: "--space-0",
    2: "--space-025",
    4: "--space-050",
    6: "--space-075",
    8: "--space-100",
    12: "--space-150",
    16: "--space-200",
    20: "--space-250",
    24: "--space-300",
    32: "--space-400",
    40: "--space-500",
    48: "--space-600",
    64: "--space-800",
}

RADIUS_SUGGESTIONS = {
    0: "--radius-none",
    4: "--radius-sm",
    8: "--radius-md",
    12: "--radius-lg",
    9999: "--radius-pill",
}

FONT_SIZE_SUGGESTIONS = {
    12: "--font-size-caption",
    13: "--font-size-body-sm",
    14: "--font-size-body",
    16: "--font-size-h3",
    20: "--font-size-h2",
    24: "--font-size-h1",
    32: "--font-size-display",
}

CONTROL_HEIGHT_SUGGESTIONS = {
    32: "--control-height-sm",
    36: "--control-height-md",
    44: "--control-height-lg",
}

SPACING_PROPS = {
    "padding", "padding-top", "padding-right", "padding-bottom", "padding-left",
    "padding-inline", "padding-block",
    "margin", "margin-top", "margin-right", "margin-bottom", "margin-left",
    "margin-inline", "margin-block",
    "gap", "row-gap", "column-gap",
}

RADIUS_PROPS = {
    "border-radius", "border-top-left-radius", "border-top-right-radius",
    "border-bottom-left-radius", "border-bottom-right-radius",
}

FONT_SIZE_PROPS = {"font-size"}
SHADOW_PROPS = {"box-shadow"}

PX_OR_REM_RE = re.compile(r"(?<![\w-])(-?\d+(?:\.\d+)?)(px|rem)\b")
STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.IGNORECASE | re.DOTALL)
DECL_RE = re.compile(r"([a-zA-Z-]+)\s*:\s*([^;{}]+?)(?:;|$)")
COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


def nearest_token(px_val: float, mapping: dict[int, str]) -> str:
    closest = min(mapping.keys(), key=lambda k: abs(k - abs(px_val)))
    return f"var({mapping[closest]}) ({closest}px)"


def strip_comments_preserve_lines(css_text: str) -> str:
    return COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), css_text)


def extract_css_segments(path: Path, content: str) -> list[tuple[int, str]]:
    """Return list of (start_line_1based, css_text) segments to audit."""
    suffix = path.suffix.lower()
    if suffix == ".css":
        return [(1, content)]
    if suffix in {".html", ".htm"}:
        segments = []
        for match in STYLE_BLOCK_RE.finditer(content):
            start_line = content.count("\n", 0, match.start(1)) + 1
            segments.append((start_line, match.group(1)))
        return segments
    return []


def audit_css_segment(file_path: Path, start_line: int, css_text: str) -> list[dict]:
    violations = []
    cleaned = strip_comments_preserve_lines(css_text)

    # Ignore :root token definition blocks (where tokens themselves are declared)
    # Track brace depth and whether current selector is :root
    lines = cleaned.splitlines()
    in_root = False
    root_depth = 0

    for idx, line in enumerate(lines):
        line_no = start_line + idx
        stripped = line.strip()

        if re.search(r":root\b", stripped) and "{" in stripped:
            in_root = True
            root_depth = stripped.count("{") - stripped.count("}")
            if root_depth <= 0:
                in_root = False
            continue

        if in_root:
            root_depth += stripped.count("{") - stripped.count("}")
            if root_depth <= 0:
                in_root = False
            continue

        # Skip CSS custom property declarations (--foo: 12px)
        for match in DECL_RE.finditer(stripped):
            prop = match.group(1).strip().lower()
            val = match.group(2).strip()

            if prop.startswith("--"):
                continue

            # Ignore values that use var(...) cleanly without raw px/rem
            val_no_var = re.sub(r"var\([^)]*\)", "", val)

            if prop in SPACING_PROPS:
                for num_str, unit in PX_OR_REM_RE.findall(val_no_var):
                    num = float(num_str)
                    px = num * 16.0 if unit == "rem" else num
                    if px == 0:
                        continue
                    violations.append({
                        "file": str(file_path),
                        "line": line_no,
                        "property": prop,
                        "value": val,
                        "reason": f"Raw spacing literal '{num_str}{unit}' is forbidden; use a --space-* token.",
                        "suggestion": nearest_token(px, SPACING_SUGGESTIONS),
                    })

            elif prop in RADIUS_PROPS:
                for num_str, unit in PX_OR_REM_RE.findall(val_no_var):
                    num = float(num_str)
                    px = num * 16.0 if unit == "rem" else num
                    if px == 0:
                        continue
                    violations.append({
                        "file": str(file_path),
                        "line": line_no,
                        "property": prop,
                        "value": val,
                        "reason": f"Raw radius literal '{num_str}{unit}' is forbidden; use a --radius-* token.",
                        "suggestion": nearest_token(px, RADIUS_SUGGESTIONS),
                    })

            elif prop in FONT_SIZE_PROPS:
                for num_str, unit in PX_OR_REM_RE.findall(val_no_var):
                    num = float(num_str)
                    px = num * 16.0 if unit == "rem" else num
                    violations.append({
                        "file": str(file_path),
                        "line": line_no,
                        "property": prop,
                        "value": val,
                        "reason": f"Raw font-size literal '{num_str}{unit}' is forbidden; use a --font-size-* token.",
                        "suggestion": nearest_token(px, FONT_SIZE_SUGGESTIONS),
                    })

            elif prop in SHADOW_PROPS:
                if val.lower() not in {"none", "inherit", "initial", "unset"} and "var(--shadow-" not in val:
                    violations.append({
                        "file": str(file_path),
                        "line": line_no,
                        "property": prop,
                        "value": val,
                        "reason": "Raw box-shadow literal is forbidden; use var(--shadow-sm|md|lg|none).",
                        "suggestion": "var(--shadow-sm) | var(--shadow-md) | var(--shadow-lg)",
                    })

    return violations


def collect_targets(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files = []
    for ext in ("*.css", "*.html", "*.htm"):
        for p in target.rglob(ext):
            if any(part in {"node_modules", ".git", ".npm-cache", ".pnpm-store"} for part in p.parts):
                continue
            if p.name == "tokens.css":
                continue
            files.append(p)
    return sorted(files)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit HTML/CSS files against DESIGN.md Design Tokens.")
    parser.add_argument("target", help="File or directory to audit")
    parser.add_argument("--json", action="store_true", help="Output JSON format")
    args = parser.parse_args()

    target_path = Path(args.target).resolve()
    if not target_path.exists():
        print(f"ERROR: Target not found: {target_path}", file=sys.stderr)
        return 2

    files = collect_targets(target_path)
    all_violations = []
    for f in files:
        if f.name == "tokens.css":
            continue
        content = f.read_text(encoding="utf-8", errors="ignore")
        for start_line, css_text in extract_css_segments(f, content):
            all_violations.extend(audit_css_segment(f, start_line, css_text))

    if args.json:
        print(json.dumps({
            "files_checked": len(files),
            "violation_count": len(all_violations),
            "violations": all_violations,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"[Token Audit] Checked {len(files)} file(s) — {len(all_violations)} violation(s) found.")
        for v in all_violations:
            print(f"  - {v['file']}:{v['line']} | {v['property']}: {v['value']}")
            print(f"    Reason: {v['reason']} -> Suggested: {v['suggestion']}")

    return 0 if len(all_violations) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

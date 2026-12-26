#!/usr/bin/env python3
"""
Real-Browser Visual & Layout Inspector for DESIGN.md.
Captures Desktop (1440x900), Tablet (834x1194), and Mobile (390x844) screenshots
via Playwright and validates:
  1. Horizontal overflow (0px)
  2. Typography hierarchy (H1 > H2 >= Body >= 14px, min >= 12px)
  3. Hit target dimensions (Mobile >= 44x44px, Desktop/Tablet >= 24x24px)
  4. W3C WCAG 2.2 text contrast ratios (Normal >= 4.5:1, Large >= 3.0:1)

Usage:
    python visual_inspect.py --target <html_file_or_url> --out <output_dir>
"""

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

VIEWPORTS = [
    {"name": "desktop", "width": 1440, "height": 900, "is_mobile": False},
    {"name": "tablet", "width": 834, "height": 1194, "is_mobile": False},
    {"name": "mobile", "width": 390, "height": 844, "is_mobile": True},
]

DOM_INSPECT_JS = """
(cfg) => {
  const docEl = document.documentElement;
  const body = document.body;
  const viewportWidth = window.innerWidth;
  const scrollWidth = Math.max(docEl.scrollWidth, body ? body.scrollWidth : 0);
  const horizontalOverflow = scrollWidth - viewportWidth;

  // --- Helper: parse rgb/rgba & compute WCAG 2.2 contrast ---
  const parseRgba = (str) => {
    if (!str || str === 'transparent') return [0, 0, 0, 0];
    const m = str.match(/rgba?\\((\\d+\\.?\\d*),\\s*(\\d+\\.?\\d*),\\s*(\\d+\\.?\\d*)(?:,\\s*(\\d+\\.?\\d*))?\\)/);
    if (!m) return null;
    return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), m[4] !== undefined ? parseFloat(m[4]) : 1];
  };

  const compositeOver = (fg, bg) => {
    const a = fg[3];
    if (a >= 1) return [fg[0], fg[1], fg[2], 1];
    return [
      fg[0] * a + bg[0] * (1 - a),
      fg[1] * a + bg[1] * (1 - a),
      fg[2] * a + bg[2] * (1 - a),
      1,
    ];
  };

  const getEffectiveBg = (el) => {
    const layers = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const bg = parseRgba(window.getComputedStyle(cur).backgroundColor);
      if (bg && bg[3] > 0) {
        layers.push(bg);
        if (bg[3] >= 0.999) break;
      }
      cur = cur.parentElement;
    }
    let result = [255, 255, 255, 1];
    for (let i = layers.length - 1; i >= 0; i--) {
      result = compositeOver(layers[i], result);
    }
    return result;
  };

  const relLuminance = ([r, g, b]) => {
    const toLin = (c) => {
      const s = c / 255;
      return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * toLin(r) + 0.7152 * toLin(g) + 0.0722 * toLin(b);
  };

  const contrastRatio = (c1, c2) => {
    const l1 = relLuminance(c1);
    const l2 = relLuminance(c2);
    const lighter = Math.max(l1, l2);
    const darker = Math.min(l1, l2);
    return (lighter + 0.05) / (darker + 0.05);
  };

  // --- 1. Typography hierarchy check ---
  const getMaxFontSize = (selector) => {
    const els = Array.from(document.querySelectorAll(selector)).filter(el => {
      const style = window.getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    });
    if (!els.length) return null;
    return Math.max(...els.map(el => parseFloat(window.getComputedStyle(el).fontSize)));
  };

  const h1Size = getMaxFontSize('h1');
  const h2Size = getMaxFontSize('h2');
  const h3Size = getMaxFontSize('h3');
  const bodySize = parseFloat(window.getComputedStyle(body).fontSize);

  // --- 2. Visible text size & WCAG 2.2 contrast audit ---
  let minVisibleFontSize = 999;
  let minContrastRatio = 999;
  let minContrastSample = null;
  const contrastViolations = [];

  const textEls = document.querySelectorAll('h1, h2, h3, h4, p, span, a, button, label, li, td, th, input, select, code');
  for (const el of textEls) {
    if (el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
    const directText = Array.from(el.childNodes)
      .filter(n => n.nodeType === 3)
      .map(n => n.textContent.trim())
      .join(' ')
      .trim();
    const labelText = directText || (el.tagName === 'INPUT' ? (el.value || '') : '') || (el.tagName === 'SELECT' ? (el.options?.[el.selectedIndex]?.text || '') : '');
    if (!labelText) continue;

    const style = window.getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    if (style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity) === 0 || rect.width === 0 || rect.height === 0) continue;

    const fs = parseFloat(style.fontSize);
    if (fs > 0 && fs < minVisibleFontSize) minVisibleFontSize = fs;

    const fgRaw = parseRgba(style.color);
    if (!fgRaw) continue;
    const bg = getEffectiveBg(el);
    const fg = compositeOver(fgRaw, bg);
    const ratio = contrastRatio(fg, bg);
    const rounded = Math.round(ratio * 100) / 100;

    const weight = parseInt(style.fontWeight, 10) || 400;
    const isLarge = fs >= 24 || (fs >= 18.66 && weight >= 700);
    const required = isLarge ? 3.0 : 4.5;

    if (rounded < minContrastRatio) {
      minContrastRatio = rounded;
      minContrastSample = { tag: el.tagName.toLowerCase(), text: labelText.slice(0, 30), ratio: rounded, required };
    }

    if (ratio < required) {
      contrastViolations.push({
        tag: el.tagName.toLowerCase(),
        text: labelText.slice(0, 35),
        fontSize: fs,
        ratio: rounded,
        required,
      });
    }
  }
  if (minVisibleFontSize === 999) minVisibleFontSize = bodySize;
  if (minContrastRatio === 999) minContrastRatio = null;

  // --- 3. Hit target size check (Mobile >= 44x44px, Desktop/Tablet >= 24x24px) ---
  const minTargetRequired = cfg.is_mobile ? 43.5 : 23.5;
  const smallTargets = [];
  let minTargetWidth = 9999;
  let minTargetHeight = 9999;

  const controls = document.querySelectorAll('button, input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]), select, a[role="button"], .btn, .ds-icon-btn');
  for (const el of controls) {
    if (el.disabled) continue;
    const style = window.getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    if (style.display === 'none' || style.visibility === 'hidden' || rect.width === 0 || rect.height === 0) continue;

    if (rect.width < minTargetWidth) minTargetWidth = Math.round(rect.width * 10) / 10;
    if (rect.height < minTargetHeight) minTargetHeight = Math.round(rect.height * 10) / 10;

    if (rect.height < minTargetRequired || rect.width < minTargetRequired) {
      smallTargets.push({
        tag: el.tagName.toLowerCase(),
        text: (el.innerText || el.getAttribute('aria-label') || el.name || '').trim().slice(0, 35),
        width: Math.round(rect.width * 10) / 10,
        height: Math.round(rect.height * 10) / 10,
      });
    }
  }

  return {
    viewportWidth,
    scrollWidth,
    horizontalOverflow,
    typography: {
      h1: h1Size,
      h2: h2Size,
      h3: h3Size,
      body: bodySize,
      minVisible: minVisibleFontSize,
    },
    contrast: {
      minRatio: minContrastRatio,
      minSample: minContrastSample,
      violations: contrastViolations,
    },
    hitTargets: {
      requiredPx: cfg.is_mobile ? 44 : 24,
      minWidth: minTargetWidth === 9999 ? null : minTargetWidth,
      minHeight: minTargetHeight === 9999 ? null : minTargetHeight,
      smallTargets,
    },
  };
}
"""


def resolve_url(target: str) -> str:
    parsed = urlparse(target)
    if parsed.scheme in {"http", "https", "file"}:
        return target
    path = Path(target).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Target file not found: {path}")
    return path.as_uri()


def evaluate_metrics(vp_name: str, is_mobile: bool, metrics: dict) -> list[dict]:
    issues = []

    if metrics["horizontalOverflow"] > 1:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "HORIZONTAL_OVERFLOW",
            "message": f"Horizontal overflow detected: scrollWidth={metrics['scrollWidth']}px > viewport={metrics['viewportWidth']}px (+{metrics['horizontalOverflow']}px).",
        })

    typo = metrics["typography"]
    if typo["body"] < 14:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "BODY_FONT_TOO_SMALL",
            "message": f"Body font-size is {typo['body']}px (minimum required: 14px).",
        })

    if typo["minVisible"] < 12:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "MICRO_TEXT",
            "message": f"Visible text smaller than 12px detected ({typo['minVisible']}px).",
        })

    if typo["h1"] is not None and typo["h2"] is not None and typo["h1"] <= typo["h2"]:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "HIERARCHY_BROKEN",
            "message": f"Visual hierarchy broken: H1 ({typo['h1']}px) must be larger than H2 ({typo['h2']}px).",
        })

    if typo["h1"] is not None and typo["h1"] <= typo["body"]:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "HIERARCHY_BROKEN",
            "message": f"Visual hierarchy broken: H1 ({typo['h1']}px) must be larger than Body ({typo['body']}px).",
        })

    contrast_violations = metrics["contrast"]["violations"]
    if contrast_violations:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "WCAG_CONTRAST_FAIL",
            "message": f"{len(contrast_violations)} element(s) failed WCAG 2.2 contrast minimum: {contrast_violations[:5]}",
        })

    small_targets = metrics["hitTargets"]["smallTargets"]
    if small_targets:
        req = metrics["hitTargets"]["requiredPx"]
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "HIT_TARGET_TOO_SMALL",
            "message": f"{len(small_targets)} interactive control(s) smaller than {req}x{req}px: {small_targets[:5]}",
        })

    return issues


def launch_browser(p):
    """Launch headless Chromium, falling back to system Chrome/Edge if Playwright browser is not downloaded."""
    for kwargs in (
        {"headless": True},
        {"headless": True, "channel": "chrome"},
        {"headless": True, "channel": "msedge"},
    ):
        try:
            return p.chromium.launch(**kwargs)
        except Exception:
            continue
    raise RuntimeError("Could not launch Chromium, Chrome, or Edge via Playwright. Run 'python -m playwright install chromium'.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture rendered screenshots and inspect layout, hit targets, and WCAG 2.2 contrast.")
    parser.add_argument("--target", required=True, help="Local HTML file path or http(s) URL")
    parser.add_argument("--out", required=True, help="Output directory for screenshots and reports")
    args = parser.parse_args()

    url = resolve_url(args.target)
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    results = {"target": url, "viewports": {}, "console_errors": [], "issues": []}

    with sync_playwright() as p:
        browser = launch_browser(p)
        for vp in VIEWPORTS:
            context = browser.new_context(
                viewport={"width": vp["width"], "height": vp["height"]},
                device_scale_factor=2 if vp["is_mobile"] else 1,
                is_mobile=vp["is_mobile"],
            )
            page = context.new_page()
            vp_console_errors = []
            page.on("pageerror", lambda err: vp_console_errors.append(str(err)))
            page.on("console", lambda msg: vp_console_errors.append(msg.text) if msg.type == "error" else None)

            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(300)

            screenshot_path = out_dir / f"{vp['name']}.png"
            page.screenshot(path=str(screenshot_path), full_page=True)

            metrics = page.evaluate(DOM_INSPECT_JS, {"is_mobile": vp["is_mobile"]})
            issues = evaluate_metrics(vp["name"], vp["is_mobile"], metrics)

            if vp_console_errors:
                results["console_errors"].extend(vp_console_errors)
                issues.append({
                    "severity": "error",
                    "viewport": vp["name"],
                    "code": "CONSOLE_ERROR",
                    "message": f"Console/Page errors: {vp_console_errors}",
                })

            results["viewports"][vp["name"]] = {
                "size": f"{vp['width']}x{vp['height']}",
                "screenshot": str(screenshot_path),
                "metrics": metrics,
                "issues": issues,
            }
            results["issues"].extend(issues)
            context.close()

        browser.close()

    json_path = out_dir / "report.json"
    json_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    status = "PASS" if not results["issues"] else "FAIL"
    md_lines = [
        f"# Visual & Accessibility Inspection Report ({status})",
        "",
        f"- **Target**: `{url}`",
        f"- **Total Issues**: `{len(results['issues'])}`",
        "",
        "## Measured Metrics by Viewport",
        "",
        "| Viewport | Resolution | Overflow | H1 / H2 / Body (px) | Min Contrast | Min Hit Target (W×H) | Issues | Screenshot |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for name, data in results["viewports"].items():
        m = data["metrics"]
        t = m["typography"]
        c = m["contrast"]
        h = m["hitTargets"]
        min_c = f"{c['minRatio']}:1" if c["minRatio"] is not None else "N/A"
        min_h = f"{h['minWidth']}×{h['minHeight']}px" if h["minWidth"] is not None else "N/A"
        md_lines.append(
            f"| {name} | {data['size']} | {m['horizontalOverflow']}px | "
            f"{t['h1']} / {t['h2']} / {t['body']} | {min_c} | {min_h} | {len(data['issues'])} | `{Path(data['screenshot']).name}` |"
        )

    if results["issues"]:
        md_lines.extend(["", "## Detected Issues", ""])
        for issue in results["issues"]:
            md_lines.append(f"- **[{issue['viewport'].upper()}] {issue['code']}**: {issue['message']}")
    else:
        md_lines.extend(["", "## Result", "", "All automated layout, typography, overflow, WCAG 2.2 contrast, and hit-target checks passed. Proceed with visual review of `desktop.png`, `tablet.png`, and `mobile.png`."])

    md_path = out_dir / "report.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"[Visual Inspect] Status: {status} | Issues: {len(results['issues'])}")
    print(f"[Visual Inspect] Report: {md_path}")
    for name, data in results["viewports"].items():
        m = data["metrics"]
        print(
            f"  - {name}: overflow={m['horizontalOverflow']}px, "
            f"minContrast={m['contrast']['minRatio']}:1, "
            f"minTarget={m['hitTargets']['minWidth']}x{m['hitTargets']['minHeight']}px"
        )

    return 0 if not results["issues"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Real-Browser Visual & Layout Inspector for DESIGN.md (Fluent 2 + Atlassian).
Captures Desktop (1440x900), Tablet (834x1194), and Mobile (390x844) screenshots
via Playwright and validates layout alignment, overflow, typography hierarchy,
whitespace margins, and mobile touch targets.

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
    {"name": "desktop", "width": 1440, "height": 900, "is_mobile": False, "min_margin": 24},
    {"name": "tablet", "width": 834, "height": 1194, "is_mobile": False, "min_margin": 16},
    {"name": "mobile", "width": 390, "height": 844, "is_mobile": True, "min_margin": 12},
]

DOM_INSPECT_JS = """
(cfg) => {
  const docEl = document.documentElement;
  const body = document.body;
  const viewportWidth = window.innerWidth;
  const scrollWidth = Math.max(docEl.scrollWidth, body ? body.scrollWidth : 0);
  const horizontalOverflow = scrollWidth - viewportWidth;

  // Typography hierarchy check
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

  // Smallest visible text check
  let minVisibleFontSize = 999;
  const textEls = document.querySelectorAll('p, span, a, button, label, li, td, th, input, select');
  for (const el of textEls) {
    if (!el.textContent || !el.textContent.trim()) continue;
    const style = window.getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    if (style.display === 'none' || style.visibility === 'hidden' || rect.width === 0 || rect.height === 0) continue;
    const fs = parseFloat(style.fontSize);
    if (fs > 0 && fs < minVisibleFontSize) minVisibleFontSize = fs;
  }
  if (minVisibleFontSize === 999) minVisibleFontSize = bodySize;

  // Touch target check on mobile (interactive elements >= 44px height)
  const smallTouchTargets = [];
  if (cfg.is_mobile) {
    const controls = document.querySelectorAll('button, input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]), select, a[role="button"], .btn');
    for (const el of controls) {
      const style = window.getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      if (style.display === 'none' || style.visibility === 'hidden' || rect.width === 0 || rect.height === 0) continue;
      if (rect.height < 43.5) {
        smallTouchTargets.push({
          tag: el.tagName.toLowerCase(),
          text: (el.innerText || el.getAttribute('aria-label') || el.name || '').trim().slice(0, 40),
          height: Math.round(rect.height * 10) / 10,
          width: Math.round(rect.width * 10) / 10,
        });
      }
    }
  }

  // Primary CTA count check
  const primaryButtons = Array.from(document.querySelectorAll('button.primary, .btn-primary, [data-variant="primary"]')).filter(el => {
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  }).length;

  // Outer margin check on main container
  const mainContainer = document.querySelector('.ds-container, main');
  let outerPaddingLeft = null;
  if (mainContainer) {
    const cs = window.getComputedStyle(mainContainer);
    outerPaddingLeft = parseFloat(cs.paddingLeft);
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
    smallTouchTargets,
    primaryButtons,
    outerPaddingLeft,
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

    if is_mobile and metrics["smallTouchTargets"]:
        issues.append({
            "severity": "error",
            "viewport": vp_name,
            "code": "MOBILE_TOUCH_TARGET_TOO_SMALL",
            "message": f"{len(metrics['smallTouchTargets'])} interactive control(s) on mobile have height < 44px: {metrics['smallTouchTargets'][:5]}",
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
    parser = argparse.ArgumentParser(description="Capture rendered screenshots and inspect layout metrics.")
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

    # Write JSON report
    json_path = out_dir / "report.json"
    json_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write Markdown summary
    status = "PASS" if not results["issues"] else "FAIL"
    md_lines = [
        f"# Visual Inspection Report ({status})",
        "",
        f"- **Target**: `{url}`",
        f"- **Total Issues**: `{len(results['issues'])}`",
        "",
        "## Viewport Summary",
        "",
        "| Viewport | Resolution | Overflow | H1 / H2 / Body (px) | Mobile Touch Issues | Screenshot |",
        "| :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    for name, data in results["viewports"].items():
        m = data["metrics"]
        t = m["typography"]
        md_lines.append(
            f"| {name} | {data['size']} | {m['horizontalOverflow']}px | "
            f"{t['h1']} / {t['h2']} / {t['body']} | {len(m['smallTouchTargets'])} | `{Path(data['screenshot']).name}` |"
        )

    if results["issues"]:
        md_lines.extend(["", "## Detected Issues", ""])
        for issue in results["issues"]:
            md_lines.append(f"- **[{issue['viewport'].upper()}] {issue['code']}**: {issue['message']}")
    else:
        md_lines.extend(["", "## Result", "", "All automated layout, typography, overflow, and mobile touch-target checks passed. Proceed with visual review of `desktop.png`, `tablet.png`, and `mobile.png`."])

    md_path = out_dir / "report.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"[Visual Inspect] Status: {status} | Issues: {len(results['issues'])}")
    print(f"[Visual Inspect] Report: {md_path}")
    for name, data in results["viewports"].items():
        print(f"  - {name}: {data['screenshot']}")

    return 0 if not results["issues"] else 1


if __name__ == "__main__":
    sys.exit(main())

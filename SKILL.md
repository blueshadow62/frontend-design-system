---
name: frontend-design-system
description: >-
  Enforce a unified, non-conflicting Design System across three official profiles:
  (1) Personal Website & Mobile App (Apple HIG + Material Design 3),
  (2) SaaS Product & Data Dashboard (IBM Carbon + Ant Design), and
  (3) Productivity & Team Collaboration Software (Microsoft Fluent 2 + Atlassian).
  Includes unified Design Tokens, static token auditing, and real-browser
  screenshot inspection across Desktop, Tablet, and Mobile. Use whenever creating,
  editing, or reviewing any frontend page, HTML/CSS/JS tool, React/Vite/Next.js
  view, or web UI.
---

# Frontend Design System & Visual Verification Skill

Use this skill **before and after** creating or modifying any frontend page or web UI. Never mix conflicting design systems within a single project, and never skip real-browser visual verification.

## Step 1 — Select One Design Profile & Read Standards First

If the current project already has a root `DESIGN.md`, read it first and follow the project's declared profile. Otherwise, select **exactly one** profile matching the project's positioning and read its reference file:

| Project Type | Official Design Systems | Reference File |
| :--- | :--- | :--- |
| **Personal Website / Mobile App / PWA** | Apple HIG + Material Design 3 | [profile-personal-mobile.md](./references/profile-personal-mobile.md) |
| **SaaS Product / Admin / Data Dashboard** | IBM Carbon + Ant Design | [profile-saas-dashboard.md](./references/profile-saas-dashboard.md) |
| **Productivity Tool / Team Collaboration** *(Default)* | Microsoft Fluent 2 + Atlassian Design | [profile-productivity-collab.md](./references/profile-productivity-collab.md) |

Then read:
- Unified base tokens: [resources/tokens.css](./resources/tokens.css) (or [resources/tokens.json](./resources/tokens.json))
- Accessibility, hit targets & WCAG 2.2 contrast rules: [references/accessibility-contrast.md](./references/accessibility-contrast.md)

### Hard Token & Accessibility Constraints (MUST — All Profiles)
- **No arbitrary pixel literals**: Never hardcode raw `px`/`rem` values for `padding`, `margin`, `gap`, `border-radius`, `font-size`, or `box-shadow`. Use `var(--space-*)`, `var(--radius-*)`, `var(--font-size-*)`, `var(--control-height-*)`, `var(--shadow-*)`, and `var(--color-*)` exclusively.
- **Single-system consistency**: Apply only the selected profile's semantic preset (`--grid-columns`, `--radius-card`, `--radius-control`, `--section-gap`, `--card-padding`, `--control-height-default`).
- **Hit targets & icons (Apple HIG + WCAG 2.2)**: Separate visual icon size (`16–24px`) from clickable hit area; guarantee `>= 44×44px` on mobile (`< 600px`), `>= 24×24px` (`32×32px` recommended) on desktop, and `>= 8px` gap between adjacent controls.
- **WCAG 2.2 Contrast Minimum (1.4.3 / 1.4.11)**: Enforce `>= 4.5:1` for normal text, `>= 3.0:1` for large text (`>= 24px` or `>= 18.66px` bold) and UI borders, and never use color alone to convey meaning.
- **Mobile safety (`< 600px`)**: Guarantee zero horizontal overflow (`scrollWidth <= clientWidth`), wrap wide tables in `.ds-table-scroll`, and use `min-height` (never fixed `height` + `overflow: hidden`) so text scales up to 200%.

## Step 2 — Run Static Design Token Audit

Run the bundled token auditor against the created or modified HTML/CSS files (using the path to this skill directory):

```powershell
python <skill-dir>/scripts/audit_tokens.py <path-to-file-or-dir>
```

- Replace every reported violation with the suggested `var(--...)` token and re-run until `0 violations` (exit code `0`).

## Step 3 — Capture Real Rendered Screenshots & DOM Metrics

Run the bundled Playwright visual inspector against the local HTML file or dev server URL:

```powershell
python <skill-dir>/scripts/visual_inspect.py --target <path-or-url> --out <output-dir>
```

This generates:
- `<output-dir>/desktop.png` (`1440×900`)
- `<output-dir>/tablet.png` (`834×1194`)
- `<output-dir>/mobile.png` (`390×844`)
- `<output-dir>/report.json` and `<output-dir>/report.md`

## Step 4 — Visual Inspection & Auto-Fix Loop

1. Read `<output-dir>/report.md` and visually inspect all three screenshots (`desktop.png`, `tablet.png`, `mobile.png`).
2. Verify every item in [references/checklist.md](./references/checklist.md):
   - Alignment (grid alignment, left leading edge, baseline centering, `tabular-nums` right-aligned numbers)
   - Whitespace & spacing rhythm (inner padding ≤ outer gap, breathing room, no crowding)
   - Visual hierarchy (`Display > H1 > H2 > H3 >= Body >= Caption`, max 1 Primary CTA per section)
   - Mobile adaptation (`0px` horizontal overflow, `>= 44px` touch targets, readable text wrapping, scrollable tables)
3. **Auto-Fix**: If any automated check fails or any visual issue appears in the screenshots, fix the code immediately and repeat Steps 2–4 until all checks pass cleanly.

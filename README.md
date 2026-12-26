# Frontend Design System Skill

[English](./README.md) | [한국어](./README.ko.md)

A reusable **Agent Skill** (compatible with **Claude Code**, **Codex**, **Antigravity**, and universal `.agents/skills`) that enforces a unified, non-conflicting frontend design system—complete with **3 official design profiles**, **strict Design Tokens**, a **static CSS/HTML token auditor**, and a **Playwright real-browser screenshot inspector** across Desktop, Tablet, and Mobile.

---

## Why This Skill?

When AI agents build or modify frontend pages without a strict design contract, they tend to mix arbitrary pixel values (`13px`, `18px`, `34px`, `58px`) and conflicting layout conventions across pages.

This skill solves that by enforcing a mandatory 4-step workflow:
1. **Read Standards First** — Pick exactly **one** design profile for the project and load unified Design Tokens (`resources/tokens.css` / `tokens.json`).
2. **Design Tokens Only** — Forbid arbitrary `px`/`rem` literals for spacing, border radius, font sizes, shadows, and control heights.
3. **Static Token Audit (`audit_tokens.py`)** — Catch hardcoded values automatically and suggest the closest semantic token.
4. **Real-Browser Visual Inspection (`visual_inspect.py`)** — Render the page in headless Chromium/Chrome/Edge at Desktop (`1440×900`), Tablet (`834×1194`), and Mobile (`390×844`), measure real **W3C WCAG 2.2 contrast ratios** (`≥ 4.5:1` normal / `≥ 3.0:1` large), **Apple HIG hit-target dimensions** (`≥ 44×44px` mobile / `≥ 24×24px` desktop), overflow, and typography hierarchy, inspect screenshots, and auto-fix any defects.

---

## 3 Official Design Profiles (Built from 6 Official Guides)

Synthesized from **Apple HIG**, **Google Material Design 3**, **Microsoft Fluent 2**, **IBM Carbon**, **Atlassian Design System**, and **Ant Design**:

| Profile | Best For | Official Guides | Grid & Spacing | Reference |
| :--- | :--- | :--- | :--- | :--- |
| **Profile A** | Personal Website, Mobile App, PWA | Apple HIG + Material Design 3 | 4/8/12-col, M3 Canonical Layouts (Feed, List-Detail, Supporting Pane), Safe Area & `44px` touch | [`profile-personal-mobile.md`](./references/profile-personal-mobile.md) |
| **Profile B** | SaaS Product, Admin, Data Dashboard | IBM Carbon + Ant Design | 16/24-col dense grid, `2px–64px` Carbon spacing, `tabular-nums` right-aligned tables | [`profile-saas-dashboard.md`](./references/profile-saas-dashboard.md) |
| **Profile C** *(Default)* | Productivity Tool, Team Collaboration | Microsoft Fluent 2 + Atlassian | 12-col macro grid + 4px/8px micro token separation (`--space-0` to `--space-800`) | [`profile-productivity-collab.md`](./references/profile-productivity-collab.md) |

> **Rule of Consistency**: Choose **one** profile per project so spacing, corner radii, and density never clash across pages.

---

## Unified Design Tokens

All profiles share a mathematically harmonized `4px` base / `8px` major rhythm defined in [`resources/tokens.css`](./resources/tokens.css) and [`resources/tokens.json`](./resources/tokens.json):

- **Spacing**: `0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64px` (`--space-0` … `--space-800`)
- **Border Radius**: `0, 4, 8, 12, 9999px` (`--radius-none`, `sm`, `md`, `lg`, `pill`)
- **Typography Scale**: `12, 13, 14, 16, 20, 24, 32px` (`caption` → `display`, enforcing `H1 > H2 > H3 >= Body >= Caption`)
- **Control Heights**: `32px` (`sm`), `36px` (`md`), `44px` (`lg`, mandatory mobile touch minimum)
- **Breakpoints**: `< 600px` (Compact / 4-col), `600–839px` (Medium / 8-col), `840–1199px` (Expanded / 12-col), `1200–1599px` (Large / 12-col), `≥ 1600px` (X-Large)

---

## Installation

### Option 1: Universal Skills CLI (`npx skills`)
```bash
npx skills add blueshadow62/frontend-design-system
```

### Option 2: Manual Global Install (Claude Code / Codex / Antigravity)

**macOS / Linux:**
```bash
git clone https://github.com/blueshadow62/frontend-design-system.git ~/.agents/skills/frontend-design-system
ln -s ~/.agents/skills/frontend-design-system ~/.claude/skills/frontend-design-system
ln -s ~/.agents/skills/frontend-design-system ~/.codex/skills/frontend-design-system
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/blueshadow62/frontend-design-system.git "$HOME\.agents\skills\frontend-design-system"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\frontend-design-system" -Target "$HOME\.agents\skills\frontend-design-system"
New-Item -ItemType Junction -Path "$HOME\.codex\skills\frontend-design-system" -Target "$HOME\.agents\skills\frontend-design-system"
New-Item -ItemType Junction -Path "$HOME\.gemini\config\skills\frontend-design-system" -Target "$HOME\.agents\skills\frontend-design-system"
```

### Prerequisites for Visual Inspection
- Python 3.10+
- Playwright (`pip install playwright`) — `visual_inspect.py` automatically falls back to system-installed Google Chrome or Microsoft Edge if Playwright's bundled Chromium is not installed.

---

## Verification CLI Usage

### 1. Static Design Token Audit
Checks HTML/CSS files for hardcoded spacing, radius, font-size, or box-shadow literals:
```bash
python scripts/audit_tokens.py examples/preview.html
```

### 2. Real-Browser Screenshot & DOM Layout Inspection
Captures `desktop.png` (`1440×900`), `tablet.png` (`834×1194`), `mobile.png` (`390×844`) plus `report.md` and `report.json`:
```bash
python scripts/visual_inspect.py --target examples/preview.html --out .visual-check
```

---

## Repository Structure

```text
frontend-design-system/
├── SKILL.md                                  # Main agent skill instructions
├── README.md                                 # English documentation
├── README.ko.md                              # Korean documentation
├── LICENSE                                   # MIT License
├── references/
│   ├── profile-personal-mobile.md            # Apple HIG + Material Design 3
│   ├── profile-saas-dashboard.md             # IBM Carbon + Ant Design
│   ├── profile-productivity-collab.md        # Microsoft Fluent 2 + Atlassian
│   └── checklist.md                          # Visual inspection rubric
├── resources/
│   ├── tokens.css                            # Unified CSS Custom Properties
│   └── tokens.json                           # Unified JSON Design Tokens
├── scripts/
│   ├── audit_tokens.py                       # Static token compliance linter
│   └── visual_inspect.py                     # Playwright 3-viewport inspector
└── examples/
    └── preview.html                          # Verified specimen dashboard
```

---

## License

[MIT](./LICENSE)

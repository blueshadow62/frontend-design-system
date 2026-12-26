# Accessibility, Hit Targets & Contrast Reference (Apple HIG + W3C WCAG 2.2)

This reference supplements all three design profiles with non-negotiable interaction and readability standards.

## 1. Button & Hit Target Sizing (Apple HIG Accessibility + WCAG 2.2 SC 2.5.8)

- **Visual Size vs. Hit Target Separation**:
  - Icons may render visually at `16px`, `20px`, or `24px` (`--icon-size-sm|md|lg`), but their interactive hit area **must** be expanded via padding or `.ds-icon-btn` so users can click/tap reliably.
  - **Mobile / Touch (`< 600px`)**: Minimum **`44×44px`** (`--control-height-lg`) hit target width and height.
  - **Desktop / Pointer (`≥ 600px`)**: Recommended **`32×32px`–`36×36px`** (`--control-height-sm|md`), and never smaller than WCAG 2.2 minimum **`24×24px`**.
- **Spacing Between Adjacent Controls**: Keep at least **`8px`** (`--space-100`) between neighboring interactive targets to prevent accidental mis-taps.
- **200% Text Enlargement (Dynamic Type)**: Never constrain text-bearing buttons or cards with fixed `height` + `overflow: hidden`; use `min-height` so text can scale up to 200% without clipping.
- **Focus & Motion**: Keep `:focus-visible` outlines visible (`2px solid var(--color-brand-primary)`, `outline-offset: 2px`) and honor `@media (prefers-reduced-motion: reduce)`.

## 2. Text & UI Contrast (W3C WCAG 2.2 SC 1.4.3 & 1.4.11)

| Element Type | Minimum Contrast Ratio | Threshold Definition |
| :--- | :---: | :--- |
| **Normal Text** | **4.5 : 1** | `< 24px` regular, or `< 18.66px` bold (`font-weight >= 700`) |
| **Large Text** | **3.0 : 1** | `≥ 24px` regular, or `≥ 18.66px` bold (`font-weight >= 700`) |
| **UI Controls & Icons** | **3.0 : 1** | Input borders (`--color-border-control: #768396`), checkboxes, focus rings, meaningful icons |
| **Exceptions** | Exempt | Inactive/disabled controls, purely decorative elements, logotypes |

- **Gray Text Brightness Ceiling**:
  - On `#FFFFFF`, the lightest permissible normal-text gray (`4.5:1`) is `#767676`.
  - To guarantee `≥ 4.5:1` across `#FFFFFF`, `#F5F7FA` (`--color-bg-canvas`), and `#EEF2F6` (`--color-bg-subtle`), `--color-text-muted` is locked to **`#596370`** (`5.3:1`–`6.0:1`).
- **No Color-Only Signifiers**: Always pair semantic colors (error, warning, success, links) with text labels, icons, or underlines.

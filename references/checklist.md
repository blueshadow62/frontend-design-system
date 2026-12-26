# Visual Inspection Checklist

Evaluate every rendered page across **Desktop (`1440×900`)**, **Tablet (`834×1194`)**, and **Mobile (`390×844`)** screenshots.

## 1. Alignment & Grid
- [ ] Macro containers (header, main sections, card grids, forms, table wrappers) align cleanly to the 12/8/4-column grid.
- [ ] All headings, labels, and body paragraphs share a clean left leading edge.
- [ ] Controls on the same horizontal row (labels, inputs, buttons) are vertically centered.
- [ ] Numeric table columns and KPI values use `tabular-nums` and right alignment.

## 2. Whitespace & Spacing Rhythm
- [ ] Inner padding is always less than or equal to outer gap/margin between sibling cards or sections.
- [ ] Page outer margins match breakpoint rules (`32px` desktop, `24px` tablet, `16px` mobile).
- [ ] Content is grouped primarily by whitespace and surface contrast rather than excessive divider lines.
- [ ] No cramped text touching borders or neighboring elements.

## 3. Visual Hierarchy, Contrast & Typography (WCAG 2.2)
- [ ] Clear size & weight step-down: `Display (32px) > H1 (24px) > H2 (20px) > H3 (16px) >= Body (14px) >= Caption (12px)`.
- [ ] Body text is at least `14px`; no unreadable micro-text (`< 12px`).
- [ ] At most one Primary CTA button per viewport/section; secondary and destructive actions are visually distinct.
- [ ] WCAG 2.2 AA contrast verified in rendered DOM: `>= 4.5:1` normal text, `>= 3.0:1` large text & UI control borders (`--color-border-control`).
- [ ] Status/error/link meaning is never conveyed by color alone (paired with text/icon/underline).

## 4. Hit Targets, Accessibility & Mobile Adaptation (`390×844` & `834×1194`)
- [ ] Zero horizontal page overflow (`scrollWidth <= clientWidth`).
- [ ] Wide tables are wrapped in `.ds-table-scroll` and do not break page width.
- [ ] Interactive controls (including icon buttons) have hit area `>= 44×44px` on mobile and `>= 24×24px` (`32×32px` recommended) on desktop, with `>= 8px` spacing between adjacent controls.
- [ ] Buttons/cards use `min-height` (no fixed `height` clipping at 200% text enlargement) and preserve `:focus-visible` outlines.
- [ ] Multi-column grids gracefully collapse to 2 columns on tablet and 1 column on mobile.
- [ ] Long Korean/English text wraps cleanly without overlapping or clipping.

# Profile C: 생산성 도구 & 팀 협업 소프트웨어 (Microsoft Fluent 2 + Atlassian Design System) — Default

> **적용 대상**: 업무용 웹 앱, 문서/표 편집기, 시간표·일정 관리, 프로젝트/이슈 트래커, 다중 페이지 협업 도구.
> **핵심 원칙**: 4px 미세 제어(Fluent 2) + 8px 시맨틱 토큰과 매크로/마이크로 정렬 분리(Atlassian).

---

## 1. 그리드 및 브레이크포인트 규칙
- **12열 웹 표준 그리드** (Tablet `8열`, Mobile `4열`)
- **매크로 정렬**: 헤더, 메인 섹션, 카드 그리드, 폼 블록은 12열 그리드 컬럼에 정렬.
- **마이크로 정렬**: 버튼, 인풋, 태그, 카드 내부 요소는 그리드가 아닌 `--space-*` 토큰으로만 제어.
- **브레이크포인트**: `< 600px` (Compact 4열, 거터 12px, 마진 16px) / `600–839px` (Medium 8열, 거터 16px, 마진 24px) / `840–1199px` (Expanded 12열, 거터 20px, 마진 24px) / `≥ 1200px` (Large 12열, 거터 24px, 마진 32px, `max-width: 1280px`).

## 2. 간격·정렬·위계 핵심 규칙
- **허용 간격**: `0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64px` (4px 기본 / 8px 주 리듬, 아이콘 보정 2/6px 허용).
- **내부 여백 ≤ 외부 여백**: 카드 내부(`16px~24px`) ≤ 카드 간 간격(`16px~24px`) ≤ 섹션 간 간격(`32px~48px`).
- **컴포넌트 높이**: 데스크톱 기본 `36px`(`--control-height-md`), 툴바 `32px`(`--control-height-sm`), 모바일 `< 600px`에서는 `44px`(`--control-height-lg`) 필수 보장.
- **시각적 위계**: `Display(32) > H1(24) > H2(20) > H3(16) ≥ Body(14) ≥ Caption(12)`, 화면·섹션당 Primary CTA 최대 1개.

## 3. 기본 토큰 프리셋
```css
/* Profile C: Productivity & Collaboration (Default) */
:root {
  --grid-columns: 12;
  --radius-card: var(--radius-lg);      /* 12px */
  --radius-control: var(--radius-md);   /* 8px */
  --section-gap: var(--space-400);      /* 32px */
  --card-padding: var(--space-250);     /* 20px~24px */
  --control-height-default: var(--control-height-md); /* 36px (모바일은 44px) */
}
```

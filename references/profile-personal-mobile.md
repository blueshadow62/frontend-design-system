# Profile A: 개인 웹사이트 & 모바일 앱 (Apple HIG + Material Design 3)

> **적용 대상**: 포트폴리오, 개인 블로그, 랜딩 페이지, 모바일 웹 앱, PWA, 소비자용(B2C) 앱.
> **핵심 원칙**: 넓은 여백과 명확한 시각적 위계(Apple HIG) + 화면 크기에 따라 구조가 전환되는 적응형 레이아웃(Material Design 3).

---

## 1. 그리드 및 Canonical 레이아웃 패턴 (Material Design 3)

### 1.1 Window Size Classes 브레이크포인트

| 클래스 | 뷰포트 너비 | 컬럼 수 | 거터 (`gap`) | 외곽 마진 (`margin`) | 내비게이션 형태 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Compact** (모바일 세로) | `< 600px` | 4열 | `12px` (`--space-150`) | `16px` (`--space-200`) | 하단 내비게이션 바 (Bottom Bar) |
| **Medium** (태블릿 세로·폴더블) | `600–839px` | 8열 | `16px` (`--space-200`) | `24px` (`--space-300`) | 좌측 내비게이션 레일 (Navigation Rail) |
| **Expanded** (태블릿 가로·소형 데스크톱) | `840–1199px` | 12열 | `20px` (`--space-250`) | `24px` (`--space-300`) | 2-Pane 또는 고정 사이드바 |
| **Large** (데스크톱) | `1200–1599px` | 12열 | `24px` (`--space-300`) | `32px` (`--space-400`) | 상단 바 또는 확장 사이드바 (`max-width: 1200px`) |
| **Extra-Large** (와이드 모니터) | `≥ 1600px` | 12열 | `24px` (`--space-300`) | `32px` (`--space-400`) | 중앙 정렬 컨테이너 (`max-width: 1280px`) |

### 1.2 M3 Canonical Layout 3종
1. **Feed (피드형)**: 콘텐츠 탐색·갤러리·블로그 목록. Compact 1열 → Medium 2열 → Expanded+ 3~4열 카드 그리드로 확장.
2. **List-Detail (목록-상세형)**: Compact에서는 1개 Pane만 표시(목록→상세 화면 전환), Medium/Expanded 이상에서는 좌측 목록(약 `320–360px`) + 우측 상세 2-Pane 동시 표시.
3. **Supporting Pane (보조 패널형)**: 주 콘텐츠 영역(약 65~70%) + 우측 보조 정보 패널(`320–360px`). Compact/Medium에서는 하단 시트(Bottom Sheet) 또는 본문 하단으로 이동.

---

## 2. 안전 영역, 여백 및 터치 규칙 (Apple HIG)

1. **Safe Area 준수**: 모바일 노치/홈 인디케이터 영역 침범을 막기 위해 고정 헤더·하단 바에 `env(safe-area-inset-top)`, `env(safe-area-inset-bottom)`를 반드시 반영한다.
2. **여백 우선 그룹화**: 경계선(`border`)이나 구분선(`hr`) 대신 충분한 네거티브 스페이스(`--space-300`~`--space-600`)와 부드러운 표면 대비로 섹션을 구분한다.
3. **최소 터치 영역**: 모든 탭·버튼·링크는 모바일에서 최소 **`44×44px`** (`--control-height-lg`)을 보장하며, 인접 터치 요소 간 최소 `8px`(`--space-100`) 간격을 둔다.
4. **가독성 줄 길이**: 에세이·블로그·소개 본문은 `max-width: 65ch`~`68ch` 이하로 제한해 눈의 피로를 줄인다.

---

## 3. 권장 토큰 오버라이드 (Personal / Mobile Preset)

기본 `tokens.css`의 4px/8px 간격 스케일을 유지하되, 부드러운 소비자 앱 감성을 위해 아래 의미 토큰 조합을 권장한다. (프로필 내부에서 통일 사용, 타 프로필 토큰과 혼용 금지)

```css
/* Profile A: Personal Website & Mobile App */
:root {
  --radius-card: var(--radius-lg);      /* 12px (히어로/카드 중심 부드러운 곡률) */
  --radius-control: var(--radius-md);   /* 8px 또는 --radius-pill(CTA) */
  --section-gap: var(--space-600);      /* 48px (넉넉한 호흡감) */
  --hero-padding-y: var(--space-800);   /* 64px */
  --card-padding: var(--space-300);     /* 24px (모바일은 --space-200) */
  --control-height-default: var(--control-height-lg); /* 44px 기본 터치 우선 */
}
```

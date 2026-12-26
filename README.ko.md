# Frontend Design System Skill (프론트엔드 디자인 시스템 스킬)

[English](./README.md) | [한국어](./README.ko.md)

**Claude Code**, **Codex**, **Antigravity** 및 범용 `.agents/skills` 환경에서 바로 사용할 수 있는 재사용형 **프론트엔드 디자인 시스템 Agent Skill**입니다.
6대 공식 디자인 가이드에서 추출한 **3가지 디자인 프로필**, **통일된 Design Tokens**, **정적 토큰 감사 스크립트**, 그리고 **Playwright 기반 실제 렌더링 스크린샷 자동 검사**를 하나의 패키지로 제공합니다.

---

## 왜 이 스킬이 필요한가요?

AI 에이전트가 명확한 디자인 기준 없이 프론트엔드 페이지를 작성하거나 수정하면, 페이지마다 임의의 픽셀 값(`13px`, `18px`, `34px`, `58px`)과 서로 충돌하는 그리드·여백 규칙이 섞이기 쉽습니다.

이 스킬은 모든 프론트엔드 작업에 다음 4단계 절차를 강제합니다:
1. **디자인 기준 선독** — 프로젝트 성격에 맞는 **단 하나의 프로필**을 선택하고 통일된 Design Tokens(`resources/tokens.css` / `tokens.json`)를 적용합니다.
2. **임의 픽셀 값 금지** — 간격(`padding`, `margin`, `gap`), 모서리 둥글기(`border-radius`), 글자 크기(`font-size`), 그림자(`box-shadow`), 컨트롤 높이에 반드시 `var(--...)` 토큰만 사용합니다.
3. **정적 토큰 감사 (`audit_tokens.py`)** — 하드코딩된 픽셀 값을 자동 탐지하고 가장 가까운 표준 토큰을 제안합니다.
4. **실제 브라우저 스크린샷 검사 (`visual_inspect.py`)** — Desktop(`1440×900`), Tablet(`834×1194`), Mobile(`390×844`) 3개 뷰포트를 실제로 렌더링해 스크린샷을 촬영하고, 가로 오버플로·타이포그래피 위계·**W3C WCAG 2.2 텍스트 대비비(`≥ 4.5:1` 일반 / `≥ 3.0:1` 대형)**·**Apple HIG 클릭 영역(`≥ 44×44px` 모바일 / `≥ 24×24px` 데스크톱)** 을 실측 검증한 뒤 결함을 자동 수정합니다.

---

## 3대 공식 디자인 프로필 (6대 공식 가이드 기반)

**Apple HIG**, **Google Material Design 3**, **Microsoft Fluent 2**, **IBM Carbon**, **Atlassian Design System**, **Ant Design** 6개 공식 가이드를 프로젝트 유형별로 조합했습니다:

| 프로필 | 적합한 프로젝트 | 기반 공식 가이드 | 그리드 & 핵심 규칙 | 참조 문서 |
| :--- | :--- | :--- | :--- | :--- |
| **Profile A** | 개인 웹사이트, 모바일 앱, PWA | Apple HIG + Material Design 3 | 4/8/12열, M3 Canonical Layouts(Feed, List-Detail, Supporting Pane), Safe Area & `44px` 터치 영역 | [`profile-personal-mobile.md`](./references/profile-personal-mobile.md) |
| **Profile B** | SaaS 제품, 관리자 페이지, 데이터 대시보드 | IBM Carbon + Ant Design | 16/24열 고밀도 그리드, Carbon `2px–64px` 간격, `tabular-nums` 우측 정렬 데이터 테이블 | [`profile-saas-dashboard.md`](./references/profile-saas-dashboard.md) |
| **Profile C** *(기본값)* | 생산성 도구, 팀 협업 소프트웨어 | Microsoft Fluent 2 + Atlassian | 12열 매크로 그리드 + 4px/8px 마이크로 토큰 분리 (`--space-0` ~ `--space-800`) | [`profile-productivity-collab.md`](./references/profile-productivity-collab.md) |

> **일관성 원칙**: 한 프로젝트에서는 반드시 **하나의 프로필만** 선택해 적용함으로써 서로 다른 디자인 체계 간의 시각적 충돌을 방지합니다.

---

## 통일된 Design Tokens

모든 프로필은 [`resources/tokens.css`](./resources/tokens.css)와 [`resources/tokens.json`](./resources/tokens.json)에 정의된 `4px` 기본 단위 / `8px` 주 리듬을 공유합니다:

- **간격 (Spacing)**: `0, 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64px` (`--space-0` ~ `--space-800`)
- **모서리 둥글기 (Radius)**: `0, 4, 8, 12, 9999px` (`--radius-none`, `sm`, `md`, `lg`, `pill`)
- **타이포그래피 (Typography)**: `12, 13, 14, 16, 20, 24, 32px` (`caption` → `display`, `H1 > H2 > H3 ≥ Body ≥ Caption` 위계 보장)
- **컴포넌트 높이**: `32px` (`sm`), `36px` (`md`), `44px` (`lg`, 모바일 터치 최소 기준)
- **반응형 브레이크포인트**: `< 600px` (Compact / 4열), `600–839px` (Medium / 8열), `840–1199px` (Expanded / 12열), `1200–1599px` (Large / 12열), `≥ 1600px` (X-Large)

---

## 설치 방법

### 방법 1: Universal Skills CLI (`npx skills`)
```bash
npx skills add blueshadow62/frontend-design-system
```

### 방법 2: 수동 전역 설치 (Claude Code / Codex / Antigravity)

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

### 시각 검증 스크립트 사전 요구사항
- Python 3.10 이상
- Playwright (`pip install playwright`) — Playwright 내장 Chromium이 없더라도 `visual_inspect.py`가 시스템에 설치된 Google Chrome 또는 Microsoft Edge를 자동으로 탐지해 실행합니다.

---

## 검증 스크립트 사용법

### 1. 정적 디자인 토큰 감사
HTML/CSS 파일에서 토큰을 쓰지 않은 임의의 간격·반경·글자 크기·그림자를 탐지합니다:
```bash
python scripts/audit_tokens.py examples/preview.html
```

### 2. 실제 렌더링 스크린샷 및 레이아웃 검사
`desktop.png` (`1440×900`), `tablet.png` (`834×1194`), `mobile.png` (`390×844`) 스크린샷과 `report.md`, `report.json`을 생성합니다:
```bash
python scripts/visual_inspect.py --target examples/preview.html --out .visual-check
```

---

## 저장소 구조

```text
frontend-design-system/
├── SKILL.md                                  # 메인 Agent Skill 지침
├── README.md                                 # 영문 공식 문서
├── README.ko.md                              # 한국어 상세 설명서
├── LICENSE                                   # MIT 라이선스
├── references/
│   ├── profile-personal-mobile.md            # Apple HIG + Material Design 3
│   ├── profile-saas-dashboard.md             # IBM Carbon + Ant Design
│   ├── profile-productivity-collab.md        # Microsoft Fluent 2 + Atlassian
│   └── checklist.md                          # 시각 검사 체크리스트
├── resources/
│   ├── tokens.css                            # 통일된 CSS Custom Properties
│   └── tokens.json                           # 통일된 JSON Design Tokens
├── scripts/
│   ├── audit_tokens.py                       # 정적 토큰 준수 감사 스크립트
│   └── visual_inspect.py                     # Playwright 3-뷰포트 시각 검사기
└── examples/
    └── preview.html                          # 토큰·그리드 검증용 시편 대시보드
```

---

## 라이선스

[MIT](./LICENSE)

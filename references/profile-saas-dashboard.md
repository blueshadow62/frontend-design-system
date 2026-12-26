# Profile B: SaaS 제품 & 데이터 대시보드 (IBM Carbon + Ant Design)

> **적용 대상**: 관리자 콘솔(Admin), BI·분석 대시보드, 다열 데이터 테이블, B2B SaaS 워크스페이스, 모니터링 화면.
> **핵심 원칙**: 2px~64px 정밀 밀도 제어(IBM Carbon 2x Grid) + 24열 분할 기반 다중 위젯 배치(Ant Design).

---

## 1. 그리드 및 브레이크포인트 규칙 (Carbon + Ant Design)

### 1.1 24열(또는 16열) 대시보드 그리드
- **Ant Design 24열 그리드**: 1/2(`span 12`), 1/3(`span 8`), 1/4(`span 6`), 1/6(`span 4`), 5:7 비대칭(`span 10 / 14`) 등 복합 위젯 분할에 최적화.
- **한 행 최대 위젯 수**: 시각적 피로 방지를 위해 주요 KPI/차트 카드는 한 행에 **최대 4개(Desktop), 최대 2개(Tablet), 1개(Mobile)** 를 권장한다.
- **고정 사이드바 + 유동 메인**: 데스크톱 좌측 내비게이션 사이드바(`240px` 또는 축소 시 `64px`)를 고정하고, 우측 메인 캔버스 내부에 24열 그리드를 배치한다.

### 1.2 반응형 브레이크포인트 (Ant Design + Carbon 정합)

| 구간 | 뷰포트 너비 | 그리드 컬럼 | 거터 (`gap`) | 외곽 마진 | 사이드바 동작 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`xs` (Compact)** | `< 576px` | 4열 (또는 24→1열 스택) | `12px` (`--space-150`) | `16px` (`--space-200`) | 드로어(Drawer)로 숨김 |
| **`sm` (Small)** | `576–767px` | 8열 (2열 카드) | `16px` (`--space-200`) | `16px` (`--space-200`) | 드로어(Drawer) |
| **`md` (Medium)** | `768–991px` | 8열 / 12열 | `16px` (`--space-200`) | `24px` (`--space-300`) | 축소 아이콘 레일 (`64px`) |
| **`lg` (Large)** | `992–1199px` | 16열 / 24열 | `16px` (`--space-200`) | `24px` (`--space-300`) | 확장 사이드바 (`240px`) |
| **`xl` (X-Large)** | `1200–1599px` | 16열 / 24열 | `24px` (`--space-300`) | `24px` (`--space-300`) | 확장 사이드바 + 다중 패널 |
| **`xxl` (Max)** | `≥ 1600px` | 16열 / 24열 | `24px` (`--space-300`) | `32px` (`--space-400`) | 와이드 대시보드 (`max-width: 1600px`) |

---

## 2. 고밀도 간격 및 데이터 테이블 원칙 (IBM Carbon)

1. **Carbon 2px~64px 간격 스케일**:
   - `$spacing-01 (2px)` / `$spacing-02 (4px)`: 배지·상태 점·테이블 셀 내부 미세 간격
   - `$spacing-03 (8px)` / `$spacing-04 (12px)`: 컴팩트 툴바·필터 바·표 셀 수직 패딩
   - `$spacing-05 (16px)` / `$spacing-06 (24px)`: 위젯 카드 패딩 및 카드 간 거터
   - `$spacing-07 (32px)` ~ `$spacing-10 (64px)`: 대시보드 섹션 분리
2. **정보 밀도(Density) 및 표 가독성**:
   - 모든 수치(금액, 비율, 건수, 날짜)는 `font-variant-numeric: tabular-nums` + **우측 정렬**을 필수 적용한다.
   - 헤더 고정(`position: sticky; top: 0`) 및 행 호버(`--color-bg-hover`)로 가로 스캔 정확도를 높인다.
   - 넓은 데이터 테이블은 반드시 `.ds-table-scroll`로 감싸 모바일/태블릿에서 페이지 전체 가로 오버플로를 방지한다.
3. **절제된 곡률과 고도(Flat + Crisp Borders)**:
   - 데이터 밀도가 높은 화면에서는 과도한 그림자 대신 `1px solid var(--color-border-subtle)`와 작은 모서리 반경(`4px`~`8px`)으로 시선을 데이터에 집중시킨다.

---

## 3. 권장 토큰 오버라이드 (SaaS / Dashboard Preset)

```css
/* Profile B: SaaS Product & Data Dashboard */
:root {
  --grid-columns: 24;
  --radius-card: var(--radius-md);      /* 8px (선명한 엔터프라이즈 톤) */
  --radius-control: var(--radius-sm);   /* 4px (컴팩트 버튼/인풋/배지) */
  --section-gap: var(--space-300);      /* 24px (고밀도 정보 배치) */
  --card-padding: var(--space-200);     /* 16px */
  --control-height-default: var(--control-height-sm); /* 32px 데스크톱 컴팩트 (모바일은 44px 유지) */
}
```

# master_plan.md — 유저 프로필 · 화면 설정 (다크모드 · 커스텀 배경 · DB 저장)

> 템플릿: `.plan/template/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/user-profile/` · JSON 산출물: `.plan/user-profile/plan/update/20260823-1/*.json`

## 0. 개요

- 요구: 웹 표준 계정 환경설정(다크모드, 커스텀 배경색)을 제공하고, 설정은 **DB에 저장**(어느 브라우저에서도 동일) + **localStorage 캐시**(로그인 전 즉시 적용). 회원가입 시 생성되는 사용자 레코드와 연동.
- 확정된 결정(2026-08-23):
  1. 커스텀 배경 범위 = **테마 프리셋(light/dark) + 배경색 프리셋 선택**. 이미지 업로드는 제외.
  2. 저장 = **DB 저장이 기본**, localStorage는 로그인 전/네트워크 지연 시 즉시 적용용 캐시. 로그인 시 DB 값과 병합.
  3. UI = **web-lite 계정 화면(`#view-account`) 확장**. 별도 모달 없음.
  4. 프로필 필드 확장(avatar/locale/timezone)은 **별도 항목으로 분리** — 이번 사이클은 preferences에 집중. (`identity.users`에 해당 컬럼 존재는 확인됨)
  5. preferences 행은 **지연 생성(upsert)**: 회원가입 경로 무변경, 최초 GET/PATCH 시 생성.

### globalRules
- API 위치 = **account 서비스(:4003)**. translation-gateway(:4001)는 파일 파이프라인 전용 — 관여하지 않음. edge Caddy의 `/api/auth/*` 매핑 패턴과 동일하게 BFF(web-lite) 경유만 허용.
- 인증 = 기존 `x-session-id` 계약 그대로: BFF가 서명 쿠키(`vte_session`)에서 sessionId를 읽어 주입, account가 `resolveSession()`으로 검증. 원시 userId 신뢰 금지.
- 영속 = `DATABASE_URL` 있으면 Postgres(`@vte/platform/database/pool` query), 없으면 in-memory — 기존 identity/session store 듀얼 패스 패턴 준수(dev/test 결정적).
- CSS = 기존 `:root` 변수(--bg/--panel/--text/--muted/--line/--accent...)만 소비. 다크모드·배경 프리셋은 `[data-theme]`/`[data-bg]` 속성 오버라이드로 구현하고 하드코딩 색상 추가 금지.
- 스키마 변경은 `db/user/migrations/`(canonical)와 `app/localization.md-platform/db/migrations/`(mirror) 양쪽에 반영.
- 기존 파일을 덮어쓰지 않고 확장한다(account.mjs 라우트 등록, server.mjs BFF 핸들러 추가).

### 현재 상태 (Discovery)
- 회원가입/로그인/로그아웃/프로필 조회·수정/탈퇴 **이미 구현됨**: `services/account/src/inbound/http/{signup,social,account}.mjs`, 세션=`createSessionStore`(app_session.sessions). 재구현 금지 — 이번 델타는 preferences뿐.
- preferences 저장소 **전무**: `db/user/migrations/001_identity.sql`의 `identity.users`에 display_name/avatar_url/locale/timezone은 있으나 theme/배경 설정 테이블·컬럼 없음. tenant 권한 시드 외 `preference|theme|background` 매치 0건.
- web-lite: vanilla JS ES modules + plain CSS. CSS 변수 시스템은 `public/styles/base.css` `:root`에 존재하나 `theme|dark-mode|data-theme` 코드 전무. localStorage 사용처 없음. 계정 뷰 `#view-account`(+`#accountProfileForm`)와 `accountFlow.js` 존재.
- migration 번호: canonical `db/user/migrations/` 최대 = `005_mart_export.sql`(단 `004_*` 2건 중복 존재) → 신규는 **006**. mirror `app/localization.md-platform/db/migrations/` 최대 = `007_billing_ready.sql` → 신규는 **008**.

---

## 1. 항목 1 — user_preferences 스키마 + store
### 1.1 목표
사용자별 화면 설정(theme, bg preset, 확장 jsonb)을 저장하는 테이블과 듀얼 패스 store를 만든다.
### 1.2 상세 구현
1. canonical 마이그레이션 `db/user/migrations/006_user_preferences.sql`:
   - `CREATE SCHEMA IF NOT EXISTS identity;`
   - `identity.user_preferences (user_id uuid PRIMARY KEY REFERENCES identity.users(id) ON DELETE CASCADE, theme text NOT NULL DEFAULT 'light' CHECK (theme IN ('light','dark')), bg_preset text NOT NULL DEFAULT 'default' CHECK (bg_preset IN ('default','navy','sepia','slate')), prefs_json jsonb NOT NULL DEFAULT '{}'::jsonb, created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now())`
   - `set_updated_at` 트리거(기존 함수 재사용).
2. mirror 복사본 `app/localization.md-platform/db/migrations/008_user_preferences.sql`(내용 동일, 번호만 다름).
3. 신규 `services/account/src/application/preferences.mjs`: `createPreferencesStore({ env })` →
   - Postgres path: `getForUser(userId)`(없으면 null), `upsertForUser(userId, { theme, bgPreset })` — `INSERT ... ON CONFLICT (user_id) DO UPDATE`.
   - memory path: Map 기반 동일 계약. `kind: 'postgres'|'memory'`.
4. `server.mjs`에서 `const preferencesStore = createPreferencesStore({ env })` 생성 후 deps에 추가.
### 1.3 doneWhen
- 두 migration 파일 존재 + `bash -n`/SQL 구문 점검 통과. store가 DB 미설정 환경에서 memory로 get→upsert→get 왕복 성공.

## 2. 항목 2 — account preferences API + BFF 프록시
### 2.1 목표
로그인 사용자의 화면설정을 읽고 수정하는 API를 account 서비스에 추가하고 web-lite BFF가 프록시한다.
### 2.2 상세 구현
1. `inbound/http/account.mjs`의 `registerAccountRoutes`에 추가(deps에 `preferencesStore` 받도록 시그니처 확장):
   - `GET /api/account/preferences` — 세션 검증 → `preferencesStore.getForUser`; 행 없으면 기본값 `{ theme:'light', bgPreset:'default' }` 반환(지연 생성 결정 5).
   - `PATCH /api/account/preferences` — `{ theme?, bgPreset? }` 부분 업데이트. 화이트리스트 검증(CHECK와 동일 집합), 유효하지 않으면 400. upsert 후 전체 값 반환.
   - 비로그인 401(`UNAUTHENTICATED`), 스토어 미주입 시 501 — 기존 account.mjs 에러 코드 패턴 준수.
2. web-lite BFF `server.mjs` handleApi에 추가(`/api/account/profile` PATCH 핸들러 바로 뒤):
   - `GET /api/account/preferences` → `accountFetch('/api/account/preferences', { sessionId: auth.sessionId })`
   - `PATCH /api/account/preferences` → readJson 후 동일 프록시(body 화이트리스트 필터링).
### 2.3 doneWhen
- 로그인 세션으로 PATCH→GET 왕복 값 일치. 잘못된 enum 값 400. 비로그인 401. `node --check` 통과.

## 3. 항목 3 — CSS 테마·배경 프리셋 (web-lite)
### 3.1 목표
`[data-theme="dark"]`와 `[data-bg="..."]` 속성만으로 전체 UI 색상이 바뀌는 변수 오버라이드를 추가한다.
### 3.2 상세 구현
1. `styles/base.css`: 기존 `:root` 변수 블록 아래에
   - `[data-theme="dark"] { --bg: ...; --panel: ...; --text: ...; --muted: ...; --line: ...; }`(accent 계열은 유지)
   - `[data-bg="navy"|"sepia"|"slate"] { --bg: ...; }` 배경색만 오버라이드(테마와 독립 조합).
2. 전환 트랜지션: `body { transition: background-color .15s ease, color .15s ease }` 정도의 최소 추가.
3. 새 색상 하드코딩 금지 — 컴포넌트 CSS 수정 없이 변수만 교체되는지 확인.
### 3.3 doneWhen
- `<html data-theme="dark">` 수동 부여 시 전 페이지 다크 렌더링(개발자 도구 확인). `data-bg` 조합 시 배경색만 변경. 기존 화면 회귀 없음.

## 4. 항목 4 — 계정 화면 설정 UI + preferencesFlow.js
### 4.1 목표
계정 화면에 '화면 설정' 섹션을 추가하고, localStorage 즉시 적용 → 로그인 시 DB 동기화 흐름을 완성한다.
### 4.2 상세 구현
1. `index.html` `#view-account` 안: 테마 토글 버튼(라이트/다크) + 배경색 스와치 4종(default/navy/sepia/slate) 라디오 그룹. 기존 프로필 폼 아래 배치.
2. 신규 `scripts/preferencesFlow.js`:
   - `applyPreferences({theme,bgPreset})` — `document.documentElement.dataset.theme/bg` 설정 + localStorage(`localization.preferences` 키) 기록.
   - `initPreferences()` — 페이지 로드 시 localStorage 우선 적용(FOUC 방지 위해 index.html head에 인라인 미니 스니펫도 추가), 로그인 세션이면 `GET /api/account/preferences`로 병합(DB 우선) 후 미적분 차이를 PATCH로 밀어 올림(last-write-wins 단순 규칙).
   - 컨트롤 바인딩: 클릭 시 낙관적 적용 → 실패 시 롤백+오류 표시(기존 flow 패턴 준수).
3. `api.js`에 `getAccountPreferences()` / `updateAccountPreferences(partial)` 추가.
4. `index.html` script 태그 cache-bust `?v=N` 갱신, `app.js` 초기화 시퀀스에 `initPreferences()` 연결.
5. 로그아웃 시 DB값은 유지, localStorage는 유지(다음 로그인 전 즉시 적용용) — 삭제하지 않는다.
### 4.3 doneWhen
- 다크모드 토글·스와치 클릭 즉시 반영, 새로고침 후 유지(localStorage), **다른 브라우저 로그인 시에도 동일 설정**(DB). 네트워크 차단 시 로컬 적용은 유지되고 오류 배지 표시.

---

## 실행 순서 · 의존성
- 순서: 1(스키마/store) → 2(API/BFF) → 3(CSS, 2와 병행 가능) → 4(UI, 2의 API 계약만 선행 합의되면 병행 가능).
- 파이프라인: 본 master_plan 확정 → 2_json(`plan/update/20260823-1/0N-*.json`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- PMF-FREEZE(참고): repo TODO.md 기준 신규 제품 기능 — 사용자 지시로 진행(로그인 master_plan 선례와 동일 처리). 범위는 preferences로 한정.
- migration 번호 충돌: canonical `004_*` 중복 선례 있음 — 006/mirror 008 번호는 작성 시점 최대값 재확인.
- FOUC: 테마 인라인 스니펫이 index.html head에 들어가므로 CSP 정책 확인 필요.
- CHECK 제약(enum) 확장(navy 외 추가 프리셋) 시 migration 재작성 필요 — 프리셋 집합은 UI/CSS/API/store 4곳 상수 공유.

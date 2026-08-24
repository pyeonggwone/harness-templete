# 20260823-1 구현 검증 체크리스트

이 체크리스트는 `plan/update/20260823-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.

## [00-index.json] 전체 기준 확인

- [x] 확정된 결정 확인: 배경=프리셋만(이미지 업로드 제외), DB 저장 기본 + localStorage 캐시, UI=web-lite 계정 화면, 프로필 필드 확장 별도 분리, 지연 생성 upsert
- [x] globalRules 준수 확인: x-session-id 인증 계약, 듀얼 패스 영속, CSS 변수 전용, canonical+mirror 이중 migration, 기존 파일 확장 방식, enum 4곳 일치
- [x] migration 번호 충돌 재확인: canonical 최대 005 → **006**, mirror 최대 007 → **008** (004 중복 선례와 충돌 없음)

## [01-preferences-schema-store.json]

- [x] `db/user/migrations/006_user_preferences.sql` 생성 — identity.user_preferences(user_id PK→users CASCADE, theme CHECK, bg_preset CHECK, prefs_json, updated_at 트리거)
- [x] `app/localization.md-platform/db/migrations/008_user_preferences.sql` 미러 생성(canonical 동일 내용)
- [x] `services/account/src/application/preferences.mjs` 신규 — createPreferencesStore(postgres/memory), validPreferencesPatch, PREFERENCE_THEMES/BG_PRESETS export
- [x] `services/account/src/server.mjs` — preferencesStore 생성 후 deps 주입
- [x] memory store 스모크: get(null)→upsert(dark)→get 왕복 / 부분 패치 보존 / 빈 패치 기본값 → 전부 통과
- [x] node --check preferences.mjs, server.mjs 통과

## [02-account-api-bff.json]

- [x] `inbound/http/account.mjs` — GET /api/account/preferences(비로그인 401, 행 없으면 기본값), PATCH(부분 패치, 화이트리스트 검증 400, upsert 후 전체 값)
- [x] deps 시그니처에 preferencesStore 추가, 스토어 미주입 시 501
- [x] web-lite `server.mjs` — GET/PATCH /api/account/preferences 프록시(requireUser→accountFetch x-session-id, PATCH 화이트리스트 필터)
- [x] Fastify inject 스모크: unauth 401 / default GET / PATCH dark+navy 200 / invalid theme 400 / roundtrip OK → 통과
- [x] node --check account.mjs, web-lite/server.mjs 통과

## [03-css-theme-presets.json]

- [x] base.css `[data-theme="dark"]` 변수 오버라이드(--bg/--panel/--text/--muted/--line)
- [x] `[data-bg="navy|sepia|slate"]` 배경색 프리셋 + dark 조합 오버라이드
- [x] body 색상 트랜지션(.15s ease) 추가
- [x] 컴포넌트 CSS 수정 없이 변수 교체만으로 동작(하드코딩 색상 신규 추가 없음)

## [04-weblite-settings-ui.json]

- [x] index.html #view-account에 '화면 설정' 섹션(#themeToggleButton aria-pressed, input[name=bgPreset] 라디오, #preferencesMessage)
- [x] head FOUC 인라인 스니펫(localStorage→dataset) + color-scheme light dark + cache-bust(base v5/app.js v77)
- [x] 신규 `scripts/preferencesFlow.js` — applyPreferences/initPreferences/persist(낙관적 적용·롤백)/mergeFromServer(DB 우선, 로컬 non-default push 규칙)
- [x] api.js에 getAccountPreferences/updateAccountPreferences 추가
- [x] app.js에 initPreferences() 연결(import + bootstrap)
- [x] components.css에 .pref-row/.pref-bg-group/#themeToggleButton.active/.account-hint 추가
- [x] node --check preferencesFlow.js/api.js/app.js 통과
- [x] 회귀: npm run typecheck(platform 전체) exit 0, account-signup-contract.test.mjs 6/6 통과

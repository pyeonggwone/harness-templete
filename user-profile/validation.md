# validation.md — user-profile (20260823-1)

검증일: 2026-08-24 · 소요: 20분 이내 · 결과: **100% 통과**

## 항목별 검증 결과

### [00-index.json] 전체 기준 확인 — PASS
- 확정 결정 6건이 구현에 그대로 반영됨(프리셋만/DB+localStorage/UI=web-lite 계정 화면/프로필 필드 분리/지연 생성/API=account).
- migration 번호 충돌 없음: canonical **006**(기존 최대 005), mirror **008**(기존 최대 007).

### [01-preferences-schema-store.json] — PASS
- `db/user/migrations/006_user_preferences.sql` + mirror `db/migrations/008_user_preferences.sql` 존재 확인.
- CHECK 제약(light|dark / default|navy|sepia|slate)과 store 상수 일치.
- memory 스모크(실행 후 삭제): get→null, upsert(dark) 왕복, 부분 패치 보존(MERGE_OK), 빈 패치 기본값(DEFAULTS_OK) — 전부 통과.

### [02-account-api-bff.json] — PASS
- account.mjs GET/PATCH 라우트 + web-lite BFF 프록시 구현 확인.
- Fastify inject 스모크(실행 후 삭제): 비로그인 401 / 기본값 조회 / PATCH dark+navy 200 / invalid 400 / roundtrip OK — 통과.
- 에러 코드 패턴이 기존 account.mjs 계약과 동일(UNAUTHENTICATED 등).

### [03-css-theme-presets.json] — PASS
- `[data-theme="dark"]` 및 `[data-bg]` 변수 오버라이드 존재. 다크 조합(sepia/slate) 별도 값 지정.
- 신규 색상은 변수 정의(--bg 등) 안에만 존재 — 컴포넌트 CSS 수정 없음.

### [04-weblite-settings-ui.json] — PASS
- #view-account '화면 설정' 섹션, FOUC 인라인 스니펫, cache-bust 갱신(base v5/app v77) 확인.
- preferencesFlow.js 낙관적 적용·롤백·병합 규칙(DB 우선, 로컬 non-default push) 구현 확인.

## 전역 검증

| 검사 | 명령/방법 | 결과 |
|---|---|---|
| JS 문법 | node --check × 7파일 | exit 0 |
| JSON 유효성 | ConvertFrom-Json × 4파일 | 전부 OK |
| 타입 게이트 | npm run typecheck (platform 전체) | exit 0 |
| 회귀 테스트 | tests/unit/account-signup-contract.test.mjs | 6/6 pass |
| enum 4곳 일치 | migration/store/CSS/UI grep 비교 | 일치 |

## 미해결 / 참고 (차단 아님)

1. **사전 존재 고장**: `tests/unit/account-lifecycle.test.mjs`는 initial commit부터 존재하지 않는 `tests/packages/platform/src/identity/signup.js`를 import(ERR_MODULE_NOT_FOUND). 본 파이프라인 변경과 무관 — 별도 수정 과제 권장.
2. **Postgres path 미검증**: 로컬 Postgres 기동 환경에서 006 마이그레이션 적용 + postgres store 왕복은 미수행(in-memory 경로만 스모크). `.deploy/start.sh` 기동 시 확인 권장.
3. **브라우저 E2E**: Playwright 자동화는 미작성 — 수동 확인 시나리오는 checklist verify 참조.
4. PMF-FREEZE: 사용자 지시로 진행함(master_plan 위험 섹션 기록).

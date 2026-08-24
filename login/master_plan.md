# master_plan.md — 로그인 기능 수정 (Google · Microsoft · Microsoft 조직 + Entra 조직 연결)

> 템플릿: `.plan/template/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/login/` · JSON 산출물: `.plan/login/plan/update/20260820-1/*.json`

## 0. 개요

- 요구: 메인 로그인 UX를 **오버레이(모달)** 로 바꾸고, 화면 중앙에 **Google / Microsoft(개인) / Microsoft 조직(관리자)** 3버튼 제공. Entra ID 기존 조직이 **최초 로그인 시 연결**되어 웹에 표시.
- 확정된 결정(2026-08-20):
  1. 프론트: **로그인 오버레이 = web-lite**, **조직 대시보드 = web(Next.js)**
  2. 가운데 'Microsoft' = **개인 계정(consumers)**, 3번째 = **organizations + 관리자 동의**
  3. 백엔드: **app/auth(Entra) 중심 재배선** — 단, `bridge/login`은 **폴백으로 유지 후 단계적 폐기(안전 경로)**
  4. 세션: **account service `createSessionStore`(app_session.sessions, `x-session-id`)로 통일**
  5. 조직 v1 = **표시 중심**(조직 프로필 + 멤버 목록 읽기전용). 초대/역할관리는 다음 단계.
  6. 앱 등록 **2종**: External ID(CIAM, 개인/소셜) + Workforce(조직). Graph 조직 권한은 **테넌트별 admin consent**.

### globalRules
- 3버튼 매핑: Google→External ID(CIAM)+`domain_hint=google.com` / Microsoft개인→External ID native(consumers) / Microsoft조직→Workforce(Entra `organizations`)+adminConsent.
- 보안: PKCE+state+nonce(구현됨) + id_token JWKS 검증(`tokenValidator`, 구현됨) 필수. 시크릿은 Key Vault. 관리자 동의 게이트.
- 안전 경로(결정 3): 신규 app/auth 경로를 **추가**하고 기존 `bridge/login`은 살려둔 채 기능 플래그(`LOGIN_BACKEND=app-auth|bridge`)로 전환. 회귀 확인 후 bridge/login 폐기.
- 세션 단일화(결정 4): 콜백 성공 → `createSessionStore.create({userId,tenantId,loginMethod})` → `x-session-id` 쿠키. 기존 `bridge_login_sid`/`vte_sid`는 폐기 단계에서 제거.
- 기존 DB 스키마 재사용(신규 테이블 최소화): `tenant.tenants(entra_tenant_id, tenant_kind=enterprise_federated)`, `tenant.tenant_memberships`, `tenant.org_profiles`, `enterprise.federated_connections`, `enterprise.entra_enrollments`.
- ai-organization(사내 도구)과 customer 조직(tenant)을 혼동하지 않는다.
- 기존 사용자 파일을 덮어쓰지 않는다(구현 전 현재 내용 확인).

### 현재 상태 (Discovery)
- web-lite 로그인 UI: `app/localization.md-platform/apps/web-lite/public/index.html` `#identityPanel`(인라인) — Google 활성, MS Work/Personal 숨김. 플레인 CSS(base/layout/components.css), scripts(app.js/authFlow.js/googleLogin.js/views.js/api.js). BFF=`web-lite/server.mjs`.
- 연결된 로그인 백엔드: `bridge/login/service/`(`/login/:provider`·`/callback/:provider`, 쿠키 `bridge_login_sid`, providers.mjs). uni-json `identity/google.js`·`microsoft.js`(classifyMicrosoftAccount, tenant 라우팅, admin consent 파싱), `postgresIdentityStore.js`.
- app/auth(신규, 미mount): `externalId.mjs`·`workforce.mjs`(+createAccessGuard/extractAccess)·`adminConsent.mjs`·`onboarding.mjs`·`authRoutes.mjs`(validator 옵션)·`tokenValidator.mjs`.
- 조직 DB/서비스: `db/user/migrations/001_identity/002_tenant/004_enterprise.sql`; `services/account`(members/invites API, `createSessionStore`, `tenants.mjs`, `graphImport.mjs`=acquireGraphToken/importDirectory/provisionEntraUser). 슈퍼관리자 콘솔=`apps/admin-home`(고객용 아님).

---

## 1. 항목 1 — 로그인 오버레이 UI (web-lite)
### 1.1 목표
메인의 '로그인' 클릭 시 인라인 패널 대신 화면 중앙 모달 오버레이를 띄우고, 중앙에 3버튼(Google/Microsoft 개인/Microsoft 조직)을 배치.
### 1.2 상세 구현
1. `apps/web-lite/public/index.html`: `#identityPanel`를 `#loginModal`(backdrop + 중앙 dialog)로 재구성. 버튼 3개 `#googleLoginButton`·`#microsoftPersonalLoginButton`·`#microsoftOrgLoginButton` + 라벨/아이콘/설명. 로그인 상태 요약(`#identitySummary`)·로그아웃은 유지.
2. `styles/components.css`(+`layout.css`): `.login-modal-overlay`(fixed, 반투명 backdrop), `.login-modal`(중앙, `--panel`/`--line`/`--accent` 변수 재사용), `.login-modal .provider-button`. 모바일 풀스크린 반응형.
3. `scripts/authFlow.js`: 모달 open('로그인' 클릭)/close(backdrop·ESC·닫기 버튼), 포커스 트랩, `role="dialog"`·`aria-modal="true"`, 최초 포커스/복귀. 기존 Work/Personal 숨김 로직 제거.
4. 버튼 onclick → 항목 2 start URL(`/api/auth/oauth/{google|microsoft|microsoft-org}/start?redirect=…`). `googleLogin.js`는 공용 `loginFlow.js`로 통합(3 provider).
### 1.3 doneWhen
- '로그인' 클릭 시 중앙 오버레이 + 3버튼, ESC/backdrop 닫힘, 키보드 접근성(포커스 트랩) 동작. 각 버튼이 해당 start URL로 이동. `node --check` JS 통과, 기존 CSS 변수만 사용(시각 회귀 없음).

## 2. 항목 2 — app/auth 로그인 오케스트레이터 + BFF 배선 + 세션 단일화
### 2.1 목표
3버튼을 app/auth Entra 흐름에 연결하는 다중 provider 경로를 만들고 web-lite BFF에 mount. 세션을 account service로 통일. bridge/login은 플래그 폴백.
### 2.2 상세 구현
1. `app/auth` 신규 `loginOrchestrator.mjs`: provider→클라이언트 선택 — google/microsoft개인→`createExternalIdClient`(google은 `domain_hint`), microsoft-org→`createWorkforceClient`. `start(provider,{redirect})`(PKCE+state+nonce)·`callback(provider,{code,state})`(exchangeCode→validateIdToken).
2. `authConfig`: `loadExternalIdConfig`/`loadWorkforceConfig` 사용. External ID 단일 앱에서 google/microsoft를 도메인 힌트로 라우팅.
3. `web-lite/server.mjs` BFF: `GET /api/auth/oauth/:provider/start`·`/callback`. 콜백 성공 시 uni-json `linkGoogleIdentity`/`linkMicrosoftIdentity`로 identity 업서트 → `createSessionStore.create(...)` → `x-session-id` 쿠키. 개인 tenant는 `ensurePersonalTenant`.
4. 기능 플래그 `LOGIN_BACKEND`(app-auth|bridge): 기본 app-auth, bridge 선택 시 기존 `bridge/login` 유지(안전 경로). 두 경로 공존 문서화.
### 2.3 doneWhen
- Google·Microsoft(개인) 로그인 왕복 성공, `x-session-id` 발급, `/api/account/me`가 user+tenantId 반환. id_token 서명/nonce 검증 통과. `LOGIN_BACKEND=bridge`로 기존 경로도 동작(회귀 없음).

## 3. 항목 3 — Microsoft 조직(관리자) 로그인 + admin consent
### 3.1 목표
organizations 테넌트 로그인 + 최초 조직 관리자 동의(admin consent) 처리.
### 3.2 상세 구현
1. microsoft-org → `createWorkforceClient`(authority organizations) 로그인. 콜백 validateIdToken → `extractAccess`(roles/wids/groups/mfa).
2. admin consent: `admin_consent_required`(AADSTS65001) 감지 → `adminConsent.buildAdminConsentUrl`(tenant=tid) → `parseConsentCallback` → `createTenantConsentStore.markConsented`. `onboarding.completeConsent`로 라벨 기본값 심기.
3. 관리자 판별: `extractAccess.directoryRoles`(wids Global Admin `62e90394-69f5-4237-9190-012177145e10`) 또는 앱 롤 → 최초 동의자=조직 소유자. 비관리자는 `requireConsent` 안내.
4. consent 영속: consentStore backend를 Postgres(`enterprise.federated_connections` + consent 컬럼)로.
### 3.3 doneWhen
- 조직 계정 로그인 시 organizations 라우팅, 미동의 테넌트는 admin consent 흐름, 동의 완료가 DB 기록. 관리자만 조직 연결 개시.

## 4. 항목 4 — Entra 조직 최초 로그인 → 테넌트 연결/프로비저닝
### 4.1 목표
검증된 조직 로그인에서 `tid`로 tenant를 자동 생성·연결(멱등).
### 4.2 상세 구현
1. 신규 `services/account/src/application/orgConnect.mjs`: `connectEntraTenant({ tid, adminUser, claims })`.
2. `entra_tenant_id=tid` 조회 없으면 `tenants.createTenant({tenant_kind:'enterprise_federated', entra_tenant_id:tid, provisioning_status:'provisioning', identity_model})` + `ensureRoles` + owner membership(admin) + `org_profiles`(company_name/primary_domain 초기값) + `enterprise.federated_connections`(external_entra_tenant_id=tid, domain, status='active').
3. 재로그인: 사용자→기존 tenant membership 링크(unique 인덱스), `users.primary_tenant_id`·`user_kind='enterprise'` 갱신.
4. 최초 로그인 훅: 항목 2 콜백(조직 경로)에서 `connectEntraTenant` 호출. 세션 tenantId 포함.
### 4.3 doneWhen
- 조직 최초 로그인 1회로 tenant/org_profiles/federated_connections/owner membership 생성, 재로그인 중복 없음, provisioning_status 진행.

## 5. 항목 5 — Graph 조직 프로필·멤버 동기화 (orgSync)
### 5.1 목표
연결된 조직의 프로필·멤버를 Microsoft Graph에서 동기화(대량 작업).
### 5.2 상세 구현
1. `graphImport.mjs` 확장: `fetchOrganizationProfile(token)` = GET `/organization`(id, displayName, verifiedDomains).
2. 신규 `services/account/src/application/orgSync.mjs`: `acquireGraphToken`(해당 entra_tenant_id, client credentials, 앱 권한 `Organization.Read.All`·`User.Read.All`) → `org_profiles` 갱신(company_name/primary_domain/synced_at) → `importDirectory`(기존, 페이지네이션)로 멤버 업서트 + `entra_enrollments`.
3. 실행 모델: worker 큐(대량·재시도) 또는 최초 연결 후 온디맨드 1회 + 주기 재동기. provisioning_status='active' 마감.
4. 앱 권한/동의는 항목 3의 admin consent와 연동(앱 등록 application permission 추가).
### 5.3 doneWhen
- 조직 이름/도메인/멤버가 DB 반영, `synced_at` 기록, >100 페이지네이션 동작, 실패 항목 리포트.

## 6. 항목 6 — 조직 웹 대시보드 (Next.js web, 표시 중심)
### 6.1 목표
연결 조직을 웹에서 읽기전용으로 표시(조직 프로필 + 멤버 목록).
### 6.2 상세 구현
1. `services/account` 신규 `GET /api/tenants/:id/profile`(org_profiles+tenants 요약: 이름/도메인/plan/member count/joined/synced_at). 멤버는 기존 `GET /api/tenants/:id/members`.
2. `apps/web/src/app/org/`: 조직 개요(프로필 카드) + `org/members` 읽기전용 테이블(email/name/role/joined). 인증=항목 2 세션(`x-session-id`), tenantId=`/api/account/me`.
3. 상태 표시: provisioning_status·synced_at·연결 배지. 관리(초대/역할)는 자리만 두고 비활성(다음 단계).
### 6.3 doneWhen
- 조직 사용자가 web에서 조직 프로필+멤버 목록 확인. 미연결/동기화중 상태 표시. 관리 기능 노출만/비활성.

---

## 실행 순서 · 의존성
- 순서: 2(오케스트레이터/BFF·세션) → 1(UI, 2와 병행 가능) → 3(org 로그인+consent) → 4(tenant 프로비저닝) → 5(Graph 동기화) → 6(웹 대시보드).
- 병렬: 1↔2 일부 병행. 4·5·6은 3 이후. 조직 3~6 = "많은 작업량".
- 파이프라인: 본 master_plan 확정 → 2_json(항목별 `plan/update/20260820-1/0N-*.json`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- 로그인 이원화 정리: app/auth 재배선 시 콜백 URL·앱 등록 redirect URI 변경. 안전 경로(결정 3)로 `LOGIN_BACKEND` 플래그 공존 후 폐기.
- 세션 통합: authRoutes in-memory(vte_sid) → account service(x-session-id) 통일 필수(조직 엔드포인트 전제).
- Graph 앱 권한: /organization·/users application permission + 테넌트별 admin consent(항목 3↔5 결합). 앱 등록 2종(CIAM·Workforce).
- PMF-FREEZE(참고): repo TODO.md 기준 멀티테넌트/소셜/조직 확장은 제품 코어(PPTX 번역) 밖 — 사용자 지시로 진행하나 범위 큼(특히 3~6).

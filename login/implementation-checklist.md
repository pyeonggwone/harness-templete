# 20260820-1 구현 검증 체크리스트

이 체크리스트는 `.plan/login/plan/update/20260820-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.

## 전체 기준

- [ ] `00-index.json`의 `globalRules`·`decisions`를 확인한다.
- [ ] 기존 사용자 변경 파일을 덮어쓰지 않도록 현재 파일 내용을 먼저 확인한다.
- [ ] 항목별 JSON 계획 파일(01~06)이 모두 존재하는지 확인한다.
- [ ] 구현 순서(02→01→03→04→05→06)와 의존성을 확인한다.

## 01 로그인 오버레이 UI (web-lite)

계획 파일: `01-login-overlay-ui.json`

- [x] `index.html` 현재 `#identityPanel` 내용을 확인한다.
- [x] 중앙 모달 `#loginModal`(backdrop + dialog)과 버튼 3개(Google/Microsoft 개인/Microsoft 조직)를 추가한다. (안전상 기존 `#identityPanel`은 레거시로 유지)
- [x] 로그아웃·현재 사용자 표시는 topbar에 유지(기존 `#logoutButton`/`#currentUser`).
- [x] 모달 스타일을 추가한다. (대형 `components.css` 대신 전용 `styles/login-modal.css` 신설 — 회귀 위험 최소화)
- [x] 모달 open/close·ESC·backdrop·포커스 트랩·aria-modal을 구현한다. (`authFlow.js` 대신 신규 `scripts/loginFlow.js`)
- [x] 3버튼을 provider start URL로 연결한다. Google=기존 `/api/auth/oauth/google/start`(동작 유지), Microsoft 개인/조직=계획 endpoint(항목 2·3 연동 전까지 staged).
- [x] `node --check` JS 통과(loginFlow/app/authFlow). 브라우저 상호작용(모달 open/close·포커스) 수동 확인은 validation 단계에서.


## 02 app/auth 로그인 오케스트레이터 + BFF + 세션 단일화

계획 파일: `02-auth-orchestrator-bff.json`

- [ ] `app/auth/loginOrchestrator.mjs`(provider 분기: externalId/workforce)를 작성한다.
- [ ] `authConfig`로 External ID/Workforce 설정을 로드하고 google은 domain_hint로 라우팅한다.
- [ ] `web-lite/server.mjs`에 `/api/auth/oauth/:provider/start`·`/callback`을 mount한다.
- [ ] 콜백 성공 시 identity 업서트 → `createSessionStore.create` → `x-session-id` 쿠키를 발급한다.
- [ ] `LOGIN_BACKEND`(app-auth|bridge) 플래그로 bridge/login 폴백을 공존시킨다.
- [ ] Google·MS(개인) 왕복 + `/api/account/me` + id_token 검증(doneWhen) 확인.

## 03 Microsoft 조직(관리자) 로그인 + admin consent

계획 파일: `03-ms-org-login-consent.json`

- [ ] microsoft-org를 workforce(organizations) 로그인으로 라우팅한다.
- [ ] `admin_consent_required`(AADSTS65001) 감지 → adminConsent 흐름을 연결한다.
- [ ] `extractAccess`로 관리자(wids Global Admin)를 판별하고 비관리자는 안내한다.
- [ ] consent 상태를 Postgres(federated_connections)에 영속한다.
- [ ] organizations 라우팅 + 동의 DB 기록(doneWhen) 확인.

## 04 Entra 조직 최초 로그인 → 테넌트 프로비저닝

계획 파일: `04-entra-org-provisioning.json`

- [ ] `orgConnect.mjs`의 `connectEntraTenant`를 작성한다.
- [ ] tid 미존재 시 tenant/org_profiles/federated_connections/owner membership을 생성한다.
- [ ] 재로그인 시 기존 tenant에 멱등 링크하고 users를 갱신한다.
- [ ] 항목 2 콜백(조직 경로)에서 훅을 호출하고 세션에 tenantId를 넣는다.
- [ ] 동일 tid 2회 로그인 멱등(doneWhen) 확인.

## 05 Graph 조직 프로필·멤버 동기화 (orgSync)

계획 파일: `05-graph-org-sync.json`

- [ ] `graphImport.mjs`에 `fetchOrganizationProfile`(/organization)을 추가한다.
- [ ] `orgSync.mjs`로 org_profiles 갱신 + `importDirectory` 멤버 동기화를 구현한다.
- [ ] worker 큐/온디맨드 실행 모델과 provisioning_status='active' 마감을 구현한다.
- [ ] 앱 권한(Organization.Read.All/User.Read.All)·admin consent 연동을 확인한다.
- [ ] >100 페이지네이션·synced_at 기록(doneWhen) 확인.

## 06 조직 웹 대시보드 (Next.js web)

계획 파일: `06-org-web-dashboard.json`

- [ ] `GET /api/tenants/:id/profile` 엔드포인트를 추가한다.
- [ ] `apps/web/src/app/org/`에 프로필 카드 + 멤버 읽기전용 테이블을 만든다.
- [ ] provisioning_status·synced_at·연결 배지를 표시하고 관리 기능은 비활성으로 둔다.
- [ ] 세션(x-session-id)·tenantId(/api/account/me) 연동과 401 처리를 구현한다.
- [ ] web 렌더 + `npm run build`(doneWhen) 통과 확인.

## 최종 완료 기준

- [ ] 모든 JSON 계획 파일(01~06)의 구현 항목을 처리한다.
- [ ] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [ ] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [ ] 실패 또는 미실행 검증 항목은 `validation.md`에 사유를 작성한다.

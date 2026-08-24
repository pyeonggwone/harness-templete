# master_plan.md — db mart 구현 (user·app·admin·billing 원본 → 익명·집계 뷰, ai-organization read-only)

> 템플릿: `.plan/db/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/db/` · JSON 산출물: `.plan/db/plan/update/20260821-1/*.json`
> 시드: `.plan/_pipeline-index.md` #2 — `mart` 스키마 placeholder 미구현 → user·app·admin·billing 원본에서 익명·집계 뷰 파생(ai-org read-only 대상)

## 0. 개요

- 요구(명시된 갭): `db/mart`(현재 `분석DB / 아직구현금지` placeholder)를 구현한다. 도메인 원본(user·app·admin·billing)에서 **익명화·집계**한 분석 뷰를 파생하고, `compose.db.yml`에 **mart 컨테이너**를 배선한다. 소비자는 **ai-organization read-only**.
- doneWhen: ① 기동 시 mart 컨테이너 healthy · ② 집계 뷰 조회 가능 · ③ 원본 PII/PCI 비노출(익명화 확인).
- PMF-FREEZE: 지정 갭만 보수. 신규 제품 기능 금지. 변경은 `db/`로 한정(+ 참조된 `db/{user,app,admin,billing}/migrations` 크로스레퍼런스).

### 확정된 결정(2026-08-21)
1. **mart-db 는 `net-db` 단독 홈**(single-homed). billing(`net-billing`, PCI)로의 네트워크 엣지를 만들지 않아 `db/plan.md §7`의 **net-db↔net-billing 무교차 불변식을 보존**한다.
2. **소비 계약 = ai-organization `packages/core/src/db-read.mjs` (DB_MODE=sql)**: `mart_ro` 역할로 `SELECT * FROM "<schema>"."<table>"`. `domain/name.json` → `"domain"."name"`(kebab→snake). mart-db 는 `mart`·`user`·`app`·`admin` **4개 스키마**로 이 계약을 만족한다.
3. **양단 익명화**: 원본 DB 는 `mart_export` 큐레이션 스키마(익명·집계 전용, PII/PCI 컬럼 없음)만 `mart_reader` 역할에 노출. mart-db 는 그 위에서 다시 집계한다 — 원본 raw 테이블은 mart 에서도 보이지 않는다.
4. **billing 매출 우회(PCI)**: 매출은 `mart` 집계로만 노출되고 어떤 부서도 billing-db 를 직접 읽지 않는다(`ai-organization/plan.md §2`). mart 는 billing 을 FDW 하지 않으며, billing-db 는 PCI-safe `mart_export.v_revenue_monthly`(식별자 없는 월별 합계)만 미리 준비한다. PoC 단계에서 `mart.revenue_monthly` 는 계약 형태로 조회 가능(초기 비어있음), 실제 적재는 후속 PCI-safe export 로 채운다.
5. **PoC 전제**: 먼저 동작(healthy·조회 가능·비노출)에 집중. 고가용·자동 리프레시·billing 실적재는 후속. 소스 테이블이 없는 계약 뷰(`app.infra_cost`, `app.deploys`)는 문서화된 갭으로 형태만 보장한다.

### globalRules
- **PMF-FREEZE 존중** — 지정 갭(mart) 외 신규 기능 금지(근거 `../TODO.md`, `../_pipeline-index.md` #2).
- **양단 익명화 필수** — 원본은 `mart_export`(PII/PCI 제외)만 노출, mart 는 그 위 집계만 소유. email·display_name·avatar·token/hash·ip/ua·customer_id·psp_reference 등 식별자 절대 비노출.
- **PCI 격리 보존** — mart-db 는 `net-db` 단독. `net-billing` 무교차. billing raw(payments/refunds/ledger)는 net-billing 밖으로 나가지 않는다.
- **소비 계약 준수** — 뷰 이름/스키마/단일행(SINGLE) 규약은 `ai-organization/packages/core/src/db-read.mjs`·`db/admin/migrations/002_organization.sql`의 `ai_agent_data_sources` 시드와 1:1.
- **읽기 전용 소비자** — ai-organization 은 `mart_ro`(SELECT only). mart 에 쓰지 못한다.
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인. `compose.db.yml`·소스 migrations 는 **additive** 로만 변경.
- **시크릿 비노출** — dev 비밀번호는 기존 컨벤션 유지, 운영은 secret 주입.

### 현재 상태 (Discovery)
- `db/mart/` = `README.md`("분석DB / 아직구현금지") 뿐. Dockerfile·migrations 없음 → **placeholder**.
- `db/compose.db.yml` = user-db·app-db·admin-db(`net-db`) + billing-db(`net-billing`, :5433) 4개만 기동. mart 서비스 없음. `net-db`·`net-billing` 모두 `external: true`(network 계층이 `--internal` 선생성).
- 원본 스키마(검증):
  - `user-db`: `identity.users`(status·signup_source·created_at·last_login_at, email/name=PII), `tenant.tenants`(plan_code·status·tenant_kind·country_code·trial_ends_at·created_at), `tenant.tenant_memberships`. 마이그레이션 000_roles→…004→004_provider_extension→099_grants.
  - `app-db`: `localization_md.jobs`(status·job_type·시각), `documents`, `incidents`(severity·status), `support_tickets`(category·severity·status), `content_reviews`, `notifications`. 000→…004→099.
  - `admin-db`: `admin.capital_runway`·`budgets`(by_dept jsonb)·`compliance_changelog`·`agents_registry` + `ai_departments`·`ai_agents`·`ai_agent_runs`. 거버넌스(비PII). 000→…004→099.
  - `billing-db`(PCI, net-billing): `payments`(amount·currency·status·created_at, customer_id=PCI)·`refunds`·`ledger_entries`·credits. 001→…005_refunds.
- 소비자: `ai-organization` finance·product-commercial 부서가 `mart/revenue-monthly`·`mart/subscriptions-summary` 등을 `db-read`로 요구. 현재 mart 미구현이라 "특이사항 없음" 폴백만 동작(`ai-organization/plan.md`).
- 소비 계약(`db-read.mjs`): DB_MODE=sql 시 `mart_ro`로 `SELECT * FROM "schema"."table"`. SINGLE(1행 객체) = `mart/subscriptions-summary`·`app/infra-cost`·`admin/capital-runway`. 나머지는 배열.

### 계약 뷰 인벤토리 (11개 — 소비자 요구 1:1)
| relPath (db-read) | mart 스키마.뷰 | 집합 | 원본 → 집계 근거 |
|---|---|---|---|
| `mart/revenue-monthly` | `mart.revenue_monthly` | 배열 | billing 월별 매출(합계·건수) — PoC 계약형(비어있음), 후속 PCI-safe 적재 |
| `mart/subscriptions-summary` | `mart.subscriptions_summary` | **1행** | user `tenant.tenants` 플랜/상태/종류 분포·trial |
| `user/usage-summary` | `user.usage_summary` | 배열 | app `jobs`·`documents` 일자·상태별 집계(익명) |
| `user/voc-summary` | `user.voc_summary` | 배열 | app `support_tickets`·`content_reviews` 카테고리/심각도 집계(익명) |
| `app/infra-cost` | `app.infra_cost` | **1행** | 소스 테이블 없음 → 프록시/seed(문서화 갭) |
| `app/incidents` | `app.incidents` | 배열 | app `localization_md.incidents` 심각도/상태 집계 |
| `app/deploys` | `app.deploys` | 배열 | 소스 테이블 없음 → seed/빈 계약형(문서화 갭) |
| `admin/budgets` | `admin.budgets` | 배열 | admin `budgets`(비PII 거버넌스) |
| `admin/capital-runway` | `admin.capital_runway` | **1행** | admin `capital_runway` 최신 |
| `admin/compliance-changelog` | `admin.compliance_changelog` | 배열 | admin `compliance_changelog` |
| `admin/agents-registry` | `admin.agents_registry` | 배열 | admin `agents_registry` / `ai_agents` |

---

## 1. 항목 1 — mart 컨테이너 · 격리 role 골격
### 1.1 목표
`db/mart/`에 postgres:16 컨테이너 정의(Dockerfile + migrations 골격)를 만들고 `compose.db.yml`에 `mart-db`(net-db) 서비스를 additive 로 배선한다. 소비자 역할 `mart_ro`(read-only)와 FDW 확장 골격을 세운다.
### 1.2 상세 구현
1. `db/mart/Dockerfile`: `FROM postgres:16` + `COPY migrations/ /docker-entrypoint-initdb.d/`(admin/Dockerfile 패턴 미러).
2. `db/mart/migrations/000_roles.sql`: `CREATE EXTENSION postgres_fdw`; `mart_ro` LOGIN 역할(dev 비번, read-only) 생성; `REVOKE CREATE ON SCHEMA public FROM PUBLIC`.
3. `db/compose.db.yml`: `mart-db` 서비스 추가 — `build ./mart`, `image db-mart:16`, `net-db`, `expose 5432`, `healthcheck pg_isready`, `depends_on user-db/app-db/admin-db: condition service_healthy`, `restart unless-stopped`, `command postgres -c max_connections=100`. named volume `mart_db_data`(`db-domain-mart-data`).
4. mart 기동에 필요한 FDW 대상 접속 정보는 dev 기본값(호스트 `user-db`/`app-db`/`admin-db`, 포트 5432, 역할 `mart_reader`)로 migration 에 인라인, 운영은 secret 주입.
### 1.3 doneWhen
- `compose config`(또는 정적 검토)로 `mart-db`가 `net-db`에 붙고 user/app/admin healthy 이후 기동하도록 배선. `db/mart/Dockerfile`·`000_roles.sql` 존재. `mart_ro` 정의. billing/net-billing 참조 없음.

## 2. 항목 2 — 소스 익명화 export 계층 (user·app·admin·billing)
### 2.1 목표
각 원본 DB 에 **`mart_reader`(read-only) 역할** + **`mart_export` 큐레이션 스키마**(익명·집계 전용, PII/PCI 컬럼 없음)를 additive migration 으로 추가한다. mart 는 이 계층만 읽는다.
### 2.2 상세 구현
1. `db/user/migrations/005_mart_export.sql`: `mart_reader` 역할; `mart_export` 스키마; 뷰 —
   - `mart_export.tenants_plan_dist`(tenants: plan_code·status·tenant_kind·country_code·trial 여부 count, **식별자·소유자 제외**),
   - `mart_export.signups_daily`(users: `date_trunc('day',created_at)`·signup_source·status count, email/name 제외),
   - `mart_export.active_users_daily`(users: last_login_at 기준 일자 활성 count).
   `mart_reader`에 `USAGE`+`SELECT ON ALL TABLES IN SCHEMA mart_export` 만 grant(원본 스키마 grant 금지).
2. `db/app/migrations/005_mart_export.sql`: `mart_reader` + `mart_export` —
   - `jobs_daily`(jobs: 일자·status·job_type count), `documents_daily`(documents: 일자·status count),
   - `incidents_summary`(incidents: severity·status count), `voc_tickets`(support_tickets: category·severity·status count), `content_reviews_summary`(policy_action·review_status count). tenant_id/user_id/제목/본문 등 제외.
3. `db/admin/migrations/005_mart_export.sql`: `mart_reader` + `mart_export` — 거버넌스는 비PII 이므로 큐레이션 뷰로 그대로 노출: `capital_runway`, `budgets`, `compliance_changelog`, `agents_registry`(agents_registry + ai_agents 상태). grant SELECT.
4. `db/billing/migrations/006_mart_export.sql`(PCI): `mart_reader` + `mart_export.v_revenue_monthly`(payments: `date_trunc('month',created_at)`·currency·status 별 `sum(captured_amount)`·`count(*)` — **customer_id·psp_reference·description·metadata 제외**). grant SELECT. **billing 은 net-billing 단독 유지 — mart 는 이 뷰를 네트워크로 당기지 않는다(후속 export 대상).**
### 2.3 doneWhen
- 각 원본에 `mart_reader` + `mart_export` 뷰가 additive 로 존재하고, `mart_reader`는 `mart_export` 외 스키마에 grant 없음. export 뷰 컬럼에 PII/PCI(email·name·hash·ip·ua·customer_id·psp_reference) 없음(정적 확인). 마이그레이션 파일명 정렬이 기존 099_grants 앞(빌링은 005_refunds 뒤).

## 3. 항목 3 — mart FDW 수집 + 집계 뷰
### 3.1 목표
mart-db 가 `postgres_fdw`로 user/app/admin 의 `mart_export`를 가져와, 소비 계약(스키마 `mart`·`user`·`app`·`admin`)에 맞는 **집계 뷰/구체화 뷰**를 만든다.
### 3.2 상세 구현
1. `db/mart/migrations/001_fdw.sql`: `CREATE SERVER srv_user/srv_app/srv_admin FOREIGN DATA WRAPPER postgres_fdw`(host=user-db/app-db/admin-db, port=5432, dbname=user/app/admin); `CREATE USER MAPPING FOR mart_owner SERVER … (user=mart_reader, password=…)`; `IMPORT FOREIGN SCHEMA mart_export FROM SERVER … INTO stg_user/stg_app/stg_admin`.
2. `db/mart/migrations/002_mart_views.sql`: 스키마 `mart`·`user`·`app`·`admin` 생성 후 계약 뷰 —
   - `mart.subscriptions_summary`(1행: `stg_user.tenants_plan_dist`에서 총 tenant·plan별·trial·active 요약을 **단일 행 집계**),
   - `user.usage_summary`(배열: `stg_app.jobs_daily`+`documents_daily` 일자별 조인 집계), `user.voc_summary`(배열: `stg_app.voc_tickets`+`content_reviews_summary`),
   - `app.incidents`(배열: `stg_app.incidents_summary`), `app.infra_cost`(**1행**: 소스 없음 → 상수/seed 프록시), `app.deploys`(배열: seed/빈 뷰),
   - `admin.budgets`·`admin.capital_runway`(**1행**: 최신 as_of)·`admin.compliance_changelog`·`admin.agents_registry`(`stg_admin`에서).
   집계가 무거운 것은 `MATERIALIZED VIEW` + `mart.refresh_all()` 함수. 초기 init 에서 1회 refresh.
3. SINGLE 계약(`mart/subscriptions-summary`·`app/infra-cost`·`admin/capital-runway`)은 반드시 **정확히 1행** 반환하도록 작성(집계/`LIMIT 1`).
### 3.3 doneWhen
- mart-db 에서 `SELECT * FROM "mart"."subscriptions_summary"` 등 계약 뷰 11개가 조회 가능(에러 없음). SINGLE 3종은 1행. matview refresh 함수 존재. 뷰는 `stg_*`(foreign) 위에서만 파생, 원본 raw 접근 없음.

## 4. 항목 4 — billing 매출 마트 (PCI-safe 우회)
### 4.1 목표
매출을 mart 집계로만 노출(부서는 billing 직접 접근 없음)한다. `net-billing` 무교차를 지키며 `mart.revenue_monthly`를 계약형으로 제공하고, billing 측 PCI-safe export 를 미리 준비한다.
### 4.2 상세 구현
1. `db/mart/migrations/003_billing_contract.sql`: `mart._billing_import`(month date, currency text, status text, gross_amount bigint, txn_count bigint) 스테이징 테이블; `mart.revenue_monthly` 뷰 = 스테이징 SELECT(초기 0행). 형태·컬럼은 finance 부서 소비(`rev` 배열)와 정합.
2. 항목 2-4 의 `billing.mart_export.v_revenue_monthly`(식별자 없는 월별 합계)를 **적재 원천**으로 명시. PoC 는 네트워크 교차 없이 비어있는 계약형 유지, 후속: net-billing 안에서 export → `mart._billing_import` 적재(파일/일방 push, 무교차).
3. `mart.subscriptions_summary`는 billing 없이 user 원본으로 완결(항목 3). 매출 금액만 항목 4 스테이징에 의존.
### 4.3 doneWhen
- `SELECT * FROM "mart"."revenue_monthly"` 조회 가능(초기 0행, 스키마/컬럼 계약 충족). mart 에 billing 서버/유저매핑 없음(정적 확인) → net-billing 무교차. billing `mart_export.v_revenue_monthly`가 PCI-safe(식별자 없음)로 준비됨.

## 5. 항목 5 — 소비자 배선 + 검증
### 5.1 목표
`mart_ro` 권한을 계약 뷰에 부여하고, compose 배선(healthy·의존)·소비자(ai-org read-only)·doneWhen(healthy·조회·비노출)을 정적/가능 범위 런타임으로 검증한다.
### 5.2 상세 구현
1. `db/mart/migrations/099_grants.sql`: `mart_ro`에 `USAGE ON SCHEMA mart,user,app,admin` + `SELECT`(계약 뷰). `stg_*`(foreign)·`_billing_import`·`public`엔 grant 금지. `ALTER DEFAULT PRIVILEGES`는 두지 않음(계약 뷰만 명시 grant).
2. `db/mart/README.md`: placeholder("아직구현금지") → 구현 개요(스키마·계약·격리·리프레시·소비 role)로 교체.
3. 검증:
   - **정적**: compose 에서 mart-db `net-db` 단독·billing 무참조; export 뷰 PII/PCI 컬럼 부재 grep; migration 정렬; `mart_ro` grant 범위.
   - **런타임(Docker 가용 시)**: `compose up user/app/admin/mart` → mart healthy → `mart_ro`로 11개 뷰 SELECT(에러 없음, SINGLE 1행) → `mart_reader`/`mart_ro`가 원본 raw·PII 컬럼 접근 거부 확인.
   - Docker 불가 시 정적 검증 + SQL 문법 검토로 대체하고 validation.md 에 런타임 절차·미실행 사유(%)를 남긴다.
### 5.3 doneWhen
- mart-db healthy(healthcheck 통과) · 계약 뷰 11개 조회 가능(SINGLE 3종 1행) · 원본 PII/PCI 비노출(양단 익명화·net-billing 무교차 정적 확인). Docker 미가용 시 런타임 항목은 validation.md 에 %와 절차로 기록.

---

## 실행 순서 · 의존성
- 순서: **1(컨테이너/role·compose) → 2(소스 export) → 3(FDW·집계 뷰, ←1·2) → 4(billing 매출, ←1·2) → 5(grant·검증, ←전부)**.
- 병렬: 1↔2 병행 가능(컨테이너 골격 ↔ 소스 export 는 독립). 3·4 는 1·2 이후. 5 는 마지막.
- 파이프라인: 본 master_plan 확정 → 2_json(`plan/update/20260821-1/0N-*.json`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- **PCI 격리 vs 매출 적재**: 무교차 보존을 위해 PoC 에서 `mart.revenue_monthly`는 계약형(비어있음). 실적재는 net-billing 안 export → 무교차 일방 적재(후속). finance 부서는 그동안 빈 매출/폴백으로 동작(회귀 없음).
- **소스 없는 계약 뷰**: `app.infra_cost`·`app.deploys`는 원본 테이블 부재 → seed/프록시 계약형. 실데이터는 후속(관측성/배포 파이프라인 연결 시).
- **FDW 접속/네트워크**: mart↔user/app/admin 는 `net-db` 안에서만. dev 비번 인라인, 운영 secret. FDW user mapping 은 `mart_reader`(최소 권한)만.
- **덮어쓰기 주의**: `compose.db.yml`·소스 migrations 는 additive. 기존 099_grants/writer role 불변. mart/README.md 만 교체(placeholder 해제 = 갭 보수 목적).
- **PMF-FREEZE(참고)**: mart 는 분석 계층 — 제품 코어(PPTX 번역) 밖. 지시(#2 갭)로 진행하며 소비자(ai-org)도 기존 폴백과 호환.

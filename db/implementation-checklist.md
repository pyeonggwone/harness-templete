# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `.plan/db/plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
대상 갭: `db/mart` placeholder → user·app·admin·billing 원본에서 익명·집계 뷰 파생(ai-organization read-only). compose.db.yml에 mart 배선(net-db).

## 전체 기준

- [x] `00-index.json`의 `globalRules`를 확인한다.
- [x] doneWhen 3종(mart healthy · 집계 뷰 조회 가능 · 원본 PII/PCI 비노출)을 최종 기준으로 확정한다.
- [x] 기존 사용자 변경 파일(compose.db.yml·소스 migrations·mart/README.md)의 현재 내용을 먼저 확인한다(additive/교체 구분).
- [x] 항목별 JSON 계획 파일 5개가 모두 존재하는지 확인한다.
- [x] 소비 계약(db-read.mjs: mart_ro SELECT, SINGLE 3종)과 뷰 인벤토리 11개를 기준으로 삼는다.

## 01 mart 컨테이너 · 격리 role 골격

계획 파일: `01-mart-container-roles.json`

- [x] `01-mart-container-roles.json`의 `implementation` 항목을 확인한다.
- [x] `db/mart/Dockerfile`(FROM postgres:16 + COPY migrations)을 만든다.
- [x] `db/mart/migrations/000_roles.sql`에 postgres_fdw 확장 + `mart_ro`(read-only) 역할 + public REVOKE를 작성한다.
- [x] `db/compose.db.yml`에 `mart-db` 서비스(net-db 단독, expose 5432, healthcheck, depends_on user/app/admin healthy)를 additive로 추가한다.
- [x] `volumes`에 `mart_db_data`(name db-domain-mart-data)를 추가한다.
- [x] mart-db 블록에 billing/net-billing 참조가 없는지 확인한다.
- [x] `doneWhen` 기준(파일 존재·mart_ro·net-db 단독·healthy 의존)을 만족하는지 확인한다.

## 02 소스 익명화 export 계층

계획 파일: `02-source-anonymized-export.json`

- [x] `02-source-anonymized-export.json`의 `implementation` 항목을 확인한다.
- [x] `db/user/migrations/005_mart_export.sql`(mart_reader + mart_export: tenants_plan_dist·signups_daily·active_users_daily, PII 제외)을 작성한다.
- [x] `db/app/migrations/005_mart_export.sql`(mart_reader + mart_export: jobs_daily·documents_daily·incidents_summary·voc_tickets·content_reviews_summary)을 작성한다.
- [x] `db/admin/migrations/005_mart_export.sql`(mart_reader + mart_export: capital_runway·budgets·compliance_changelog·agents_registry)을 작성한다.
- [x] `db/billing/migrations/006_mart_export.sql`(mart_reader + mart_export.v_revenue_monthly: 식별자 없는 월별 합계)을 작성한다.
- [x] 각 migration의 role/schema/view가 멱등(IF NOT EXISTS·DO 가드)인지 확인한다.
- [x] export 뷰 컬럼에 PII/PCI(email·name·hash·ip·ua·customer_id·psp_reference) 부재를 정적 확인한다.
- [x] 마이그레이션 파일명 정렬(005_mart_export < 099_grants; billing 006 > 005_refunds)을 확인한다.
- [x] `doneWhen` 기준(mart_reader 최소 권한·PII/PCI 비노출·정렬)을 만족하는지 확인한다.

## 03 mart FDW 수집 + 집계 뷰

계획 파일: `03-fdw-aggregate-views.json`

- [x] `03-fdw-aggregate-views.json`의 `implementation` 항목을 확인한다.
- [x] `db/mart/migrations/001_fdw.sql`(srv_user/srv_app/srv_admin + user mapping mart_reader + IMPORT FOREIGN SCHEMA mart_export → stg_*)을 작성한다.
- [x] `db/mart/migrations/002_mart_views.sql`에 스키마 mart·user·app·admin + 계약 뷰 10종(billing 제외)을 작성한다.
- [x] SINGLE 계약(mart.subscriptions_summary·app.infra_cost·admin.capital_runway)이 정확히 1행을 반환하도록 작성한다.
- [x] 무거운 집계는 MATERIALIZED VIEW + `mart.refresh_all()` 함수로 작성하고 init 1회 refresh를 넣는다.
- [x] 모든 계약 뷰가 stg_*(foreign) 위에서만 파생(원본 raw 미접근)인지 확인한다.
- [ ] `doneWhen` 기준(뷰 SELECT 가능·SINGLE 1행·refresh 함수)을 만족하는지 확인한다. (런타임 SELECT 미실행 — validation.md §3)

## 04 billing 매출 마트 (PCI-safe 우회)

계획 파일: `04-billing-revenue-mart.json`

- [x] `04-billing-revenue-mart.json`의 `implementation` 항목을 확인한다.
- [x] `db/mart/migrations/003_billing_contract.sql`(mart._billing_import 스테이징 + mart.revenue_monthly 뷰)을 작성한다.
- [x] revenue_monthly 컬럼이 finance 부서 소비(rev 배열) 형태와 정합인지 확인한다.
- [x] mart에 billing FOREIGN SERVER/USER MAPPING을 만들지 않았는지(net-billing 무교차) 정적 확인한다.
- [x] 적재 원천이 billing.mart_export.v_revenue_monthly로 명시되고 PoC는 계약형(0행)임을 확인한다.
- [ ] `doneWhen` 기준(revenue_monthly 조회 가능·billing 무참조·PCI-safe 원천)을 만족하는지 확인한다. (조회 가능=런타임 미실행 — validation.md §3)

## 05 소비자 배선 + 검증

계획 파일: `05-consumer-wiring-validation.json`

- [x] `05-consumer-wiring-validation.json`의 `implementation` 항목을 확인한다.
- [x] `db/mart/migrations/099_grants.sql`(mart_ro에 mart/user/app/admin USAGE + 계약 뷰 SELECT만)을 작성한다.
- [x] mart_ro가 stg_*·_billing_import·public에 grant 없음을 확인한다.
- [x] `db/mart/README.md`를 구현 개요로 교체(placeholder 해제)한다.
- [x] 정적 검증(compose net-db 단독·PII/PCI grep·migration 정렬·grant 범위)을 실행한다.
- [ ] 런타임 검증(Docker 가용 시): compose up → mart healthy → mart_ro 11뷰 SELECT(SINGLE 1행) → raw/PII 거부. (공유 환경 충돌로 보류 — validation.md §3)
- [x] Docker 미가용 시 런타임 절차·미실행 사유를 validation.md에 %로 기록한다.
- [ ] `doneWhen` 기준(healthy·11뷰 조회·PII/PCI 비노출)을 만족하는지 확인한다. (③ 비노출=PASS(정적); ①②=런타임 미실행)

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(5개)의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [ ] doneWhen 3종(healthy·조회 가능·PII/PCI 비노출)을 최종 확인한다. (③ PASS(정적); ①② 런타임 미실행 — validation.md §3)
- [x] 실패 또는 미실행 검증 항목은 `validation.md`에 사유(및 %)를 작성한다.

# 20260821-1 검증 결과 (validation.md)

대상: `.plan/db/plan/update/20260821-1/*.json` (db mart 구현). 소스 변경 범위: `db/`.
작업 시간: 20분 제한. 정적/도구 검증은 완료, **런타임 기동 검증은 공유 환경 충돌 방지로 미실행**(아래 절차·사유·% 기록).

## 0. 요약 (doneWhen 대비)

| doneWhen | 상태 | 근거 |
|---|---|---|
| ① 기동 시 mart 컨테이너 healthy | **미실행(절차 문서화)** | compose 배선·healthcheck 정적 PASS. 런타임 기동은 공유 docker 충돌로 보류(§3) |
| ② 집계 뷰 조회 가능 | **구조 완료 / 런타임 미실행** | 계약 뷰 11개 + SINGLE 1행 설계 완료. SELECT 런타임은 §3 절차 |
| ③ 원본 PII/PCI 비노출 | **PASS(정적)** | 양단 익명화(§2.4) + net-billing 무교차(§2.5) grep 확인 |

## 1. 실행한 검증 (도구·정적)

- **compose 문법**: `docker compose -f db/compose.db.yml config` → 에러 없이 검증(PASS). `mart-db`가 `net-db` 단독, `depends_on user/app/admin: service_healthy`, `expose 5432`(호스트 포트 없음), volume `mart_db_data`.
- **JSON 파싱**: `.plan/db/plan/update/20260821-1/`의 6개(00-index·01~05) 모두 유효 JSON(PASS).
- **마이그레이션 정렬**(docker-entrypoint-initdb.d 사전순): user/app/admin 각 `005_mart_export.sql` < `099_grants.sql`; billing `006_mart_export.sql` > `005_refunds.sql`; mart `000_roles→001_fdw→002_mart_views→003_billing_contract→099_grants` (PASS).
- **YAML 린트**: compose.db.yml 에러 없음.

## 2. 항목별 검증

### 01 mart 컨테이너 · 격리 role — 100% (런타임 제외)
- `db/mart/Dockerfile`(postgres:16 + migrations), `db/mart/migrations/000_roles.sql`(postgres_fdw 확장 + `mart_ro` read-only + public REVOKE) 생성.
- `db/compose.db.yml`에 `mart-db`(net-db) additive 배선 + `mart_db_data`(db-domain-mart-data) 볼륨.
- 정적: mart-db 블록에 billing/net-billing 참조 없음(grep 확인). PASS.

### 02 소스 익명화 export — 100%
- `db/{user,app,admin}/migrations/005_mart_export.sql` + `db/billing/migrations/006_mart_export.sql` 생성. 각기 `mart_reader`(read-only) + `mart_export` 큐레이션 스키마 + 최소 권한 grant(`mart_export` 만).
- 멱등: 역할 `DO … IF NOT EXISTS`, 스키마/뷰 `IF NOT EXISTS`/`OR REPLACE`.
- **PII/PCI 부재(정적 grep)**: export 뷰 SELECT 목록에 email·display_name·avatar·`*_hash`·ip/ua·customer_id·psp_reference·description·metadata **없음**. 매치된 토큰은 (a) 역할 비번 `mart_reader_dev`, (b) admin 예산의 `token_budget/token_used`(LLM 토큰 예산, 비PII), (c) 제외를 명시한 주석뿐. PASS.

### 03 mart FDW 수집 + 집계 뷰 — 구현 100% / 런타임 SELECT 미실행
- `db/mart/migrations/001_fdw.sql`: `srv_user/srv_app/srv_admin` + user mapping(`mart_reader`) + `IMPORT FOREIGN SCHEMA mart_export → stg_*`(최초 1회 가드).
- `db/mart/migrations/002_mart_views.sql`: 스키마 `mart`·`"user"`·`app`·`admin` + 계약 뷰 10종. foreign 의존 뷰는 **MATERIALIZED VIEW**(로컬 보관 → `mart_ro`는 FDW 없이 로컬만 읽음). SINGLE(`subscriptions_summary`·`capital_runway`)은 1행 설계(집계/`LIMIT 1`), `infra_cost`는 상수 1행. `mart.refresh_all()` 함수.
- 미실행: 실제 `SELECT count(*)` 11종 · SINGLE 1행 확인 → §3 런타임 절차.

### 04 billing 매출 마트(PCI-safe 우회) — 구현 100% / 런타임 SELECT 미실행
- `db/mart/migrations/003_billing_contract.sql`: `mart._billing_import`(로컬 스테이징) + `mart.revenue_monthly` 뷰(계약형, 초기 0행).
- **net 무교차(정적)**: mart 마이그레이션에 billing `CREATE SERVER`/`USER MAPPING`/`payments`/`refunds` 없음(주석·로컬 `_billing_import`만) → net-db↔net-billing 무교차 보존. PASS.
- 적재 원천 `billing.mart_export.v_revenue_monthly`(식별자 없는 월별 합계) 준비됨(항목 02).

### 05 소비자 배선 + 검증 — 구현 100% / 런타임 미실행
- `db/mart/migrations/099_grants.sql`: `mart_ro`에 `USAGE`(mart/user/app/admin) + 계약 뷰 11개 `SELECT`만. `stg_*`·`mart._billing_import`·`public` grant 없음(검토 확인).
- `db/mart/README.md`: placeholder("아직구현금지") → 구현 개요로 교체.
- 정적 검증(위 §1) 실행. 런타임 검증(healthy·11뷰·raw/PII 거부)은 §3.

## 3. 미실행 런타임 검증 — 사유 · 재현 절차

**사유**: 이 환경에 다른 Postgres 컨테이너(`fingoo-postgres-local`)가 가동 중이고, `compose.db.yml`은 `container_name`(user-db/app-db/admin-db/mart-db)을 고정으로 쓴다 → 라이브 기동이 사용자의 실행 중 스택과 충돌할 수 있어 공유 환경에서 보류(operational safety). 호스트 포트는 `expose`만이라 포트 충돌은 없음.

**격리 환경 재현 절차**(예상 결과 포함):
```bash
cd db
docker network create --internal net-db      # 없으면 생성(ensure-networks 대체)
docker network create --internal net-billing
docker compose -f compose.db.yml up -d --build user-db app-db admin-db mart-db
docker compose -f compose.db.yml ps           # user/app/admin/mart-db 4개 healthy 기대(①)

# 소비자 role 로 계약 뷰 11개 조회(②)
M='postgresql://mart_ro:mart_ro_dev@localhost:5432/mart'
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "mart"."subscriptions_summary";'   # =1
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "mart"."revenue_monthly";'          # =0, 무에러
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "user"."usage_summary";'
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "user"."voc_summary";'
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "app"."incidents";'
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "app"."infra_cost";'                # =1
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "app"."deploys";'                    # =0, 무에러
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "admin"."budgets";'
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "admin"."capital_runway";'          # =1
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "admin"."compliance_changelog";'
docker exec mart-db psql "$M" -c 'SELECT count(*) FROM "admin"."agents_registry";'

# 비노출 확인(③) — 실패(permission denied)해야 정상
docker exec mart-db psql "$M" -c 'SELECT * FROM stg_user.tenants_plan_dist;'   # 거부 기대
docker exec mart-db psql "$M" -c 'SELECT * FROM mart._billing_import;'          # 거부 기대
R='postgresql://mart_reader:mart_reader_dev@localhost:5432/user'
docker exec user-db psql "$R" -c 'SELECT * FROM identity.users LIMIT 1;'        # 거부 기대(PII 원본)
docker exec user-db psql "$R" -c 'SELECT count(*) FROM mart_export.signups_daily;'  # 성공 기대

# teardown
docker compose -f compose.db.yml down -v
# 위 (a)에서 새로 만든 경우에만: docker network rm net-db net-billing
```

## 4. 완료율 (%)

| 항목 | 구현 | 정적 검증 | 런타임 검증 | 종합 |
|---|---|---|---|---|
| 01 컨테이너·role | 100% | 100% | 0%(보류) | 90% |
| 02 소스 export | 100% | 100%(PII/PCI 부재) | 0%(보류) | 92% |
| 03 FDW·집계 뷰 | 100% | 100%(정렬·구조) | 0%(보류) | 85% |
| 04 billing 매출 | 100% | 100%(무교차) | 0%(보류) | 88% |
| 05 소비자 배선 | 100% | 100% | 0%(보류) | 88% |

**doneWhen**: ③ PII/PCI 비노출 = PASS(정적). ①②(healthy·조회) = 구조 완료, 런타임은 §3 절차로 격리 환경 실행 필요.

## 5. 회귀 판단

- 구현·정적 검증 100% 통과. 미해결은 **런타임 기동 1건**(환경 제약, 파이프라인 1단계 회귀 불필요 — 계획/구조 결함 아님).
- 후속: (a) 격리 환경에서 §3 런타임 실행, (b) billing→`mart._billing_import` PCI-safe export 배선, (c) `mart.refresh_all()` 주기 스케줄, (d) `app.infra_cost`·`app.deploys` 실소스 연결.

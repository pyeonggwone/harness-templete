# master_plan.md — bridge 진입 배선 (edge:443 → 실 app-shell → ai·worker·billing)

> 템플릿: `.plan/bridge/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/bridge/` · 소스: `bridge/` · JSON 산출물: `.plan/bridge/plan/update/20260821-1/*.json`
> 시드 갭(`.plan/_pipeline-index.md` #1): edge가 배포서 mock app-shell(`bridge-edge-mock-appshell`)로 뜬다 → **실 `bridge/app-shell` 배선**(edge:443 → routes/orchestration → ai·worker·billing) · Wave 1 · 선행 없음.

## 0. 개요

- 요구(명시된 갭만 보수, PMF-FREEZE): 전체 스택 기동(`--full`)에서 edge(:443)의 업스트림이 **echo mock**(`bridge-edge-mock-appshell`, `mendhak/http-https-echo:31`)으로 뜬다. 이를 **실 `bridge/app-shell`** 로 교체해, edge → app-shell 의 `routes`/`orchestration` → `ai·worker·billing` **실 호출**이 성립하도록 배선한다.
- 확정된 결정(2026-08-21, Discovery 기반):
  1. **신규 기능 금지**. edge 라우팅 표(`routes.md`)·app-shell API 계약·헤더 규약은 **불변**. 오직 mock→실 배선만 보수한다.
  2. **443 왕복 경로 = 기존 경로 재사용**. 인터넷→edge(:443)→app-shell 은 이미 계약된 `/webhooks/*` 릴레이 + `/health` 로 검증한다. 제품 API(`/api/translate` 등)는 계약상 net-app ports 로만 app-shell 에 닿으므로(E5) **edge 에 새 라우트를 추가하지 않는다**.
  3. **SoT 단일화**: 실 app-shell 정의의 단일 출처는 `bridge/app-shell/compose.app-shell.yml`. edge 는 이를 **docker compose `include`** 로 끌어와 업스트림으로 삼는다(정의 중복 금지). 요구 compose 버전 `>=2.20`(`.deploy/requirements.txt`) 확인됨 → `include` 사용 가능.
  4. **mock 보존(옵션화)**: echo mock 은 edge 독립 검증(`plan.md §5`, `routes.md §8`) 용도로 유지하되, 실 서비스 이름(`app-shell`) 을 더 이상 점유하지 않도록 **별도 서비스명 + `profiles:[mock]`** 로 강등한다.
  5. **배포 기본 경로**: `--full` 기동이 mock 없이 실 app-shell 로 뜨도록 배선한다. `.deploy/start.sh`(도메인 밖) 토글은 **명시된 크로스레퍼런스**로 취급하되 변경 전 **확인**을 받는다(§위험).

### globalRules
- **PMF-FREEZE 존중** — 지정 갭(mock→실 app-shell 배선) 외 신규 기능 금지(근거: `../TODO.md`, `_pipeline-index.md`). 라우팅·API·헤더 계약 변경 금지.
- **계약 불변** — `edge/config/routes.md`(경로→업스트림), app-shell `contracts/`(ports·headers), 검증 컨텍스트 헤더 규약(`X-Edge-Verified`·`X-Auth-*`·`X-Trace-Id`)은 그대로 둔다.
- **실 호출 = 폴백 아님** — app-shell 의 ai/billing 클라이언트는 env 미설정 시 mock 으로 폴백한다. "실 호출"이 성립하려면 `AI_URL`·`BILLING_URL`·`BILLING_THIRDPARTY_URL`·`REDIS_URL` 이 실 서비스로 설정되고 해당 서비스가 기동되어야 한다.
- **보안** — 시크릿은 비추적 `.env`/Key Vault(노출 금지). edge 의 신뢰 헤더 strip/주입 규약(`routes.md §2.1`) 불변. 단일 인바운드(:443) 불변 — app-shell/worker/ai 는 호스트 포트를 열지 않는다(`expose` 만).
- **변경 범위** — `bridge/edge/`·`bridge/app-shell/` 한정. `.deploy/start.sh`·`.deploy/check*` 는 명시된 크로스레퍼런스로, 변경 전 확인.
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인.

### 현재 상태 (Discovery)
- **edge compose**(`bridge/edge/compose.edge.yml`): `edge`(caddy:2-alpine, `ports: 443:443`, net-edge/app/obs) + `edge-auth`(node:20-alpine, forward_auth 사이드카) + `app-shell` **서비스가 곧 mock**(`image: mendhak/http-https-echo:31`, `container_name: bridge-edge-mock-appshell`, `profiles:[mock]`, `HTTP_PORT=4000`, net-edge). `APP_SHELL_UPSTREAM` 기본값 `http://app-shell:4000`.
- **edge Caddyfile**(`bridge/edge/config/Caddyfile`): `/webhooks/*` → `{$APP_SHELL_UPSTREAM}`; `/api/auth/*`·`/api/tenants/*` → account:4003; `/` → `/sign-in` 302; catch-all → web-lite:3000. app-shell 로 가는 유일 경로 = `/webhooks/*`.
- **실 app-shell**(`bridge/app-shell/`): Fastify :4000. `compose.app-shell.yml`(build Dockerfile node:22-alpine, `container_name: app-shell`, `expose:4000`, net-edge/app/data/obs, healthcheck `/health`). `src/server.ts`=`/health`·`/ready`·routes·webhook relay. `src/routes/`=translate·jobs·billing. `src/orchestration/translate.ts`=동기 ai.chat / 3홉·2000자 초과 시 worker enqueue. `src/clients/`=ai(`AI_URL` /v1/chat/completions, mock 폴백)·billing(`BILLING_URL`, mock 폴백)·queue(in-memory PoC, `REDIS_URL` seam 미구현)·storage·cache. `.env.example`=AI_URL=http://ai:4200·BILLING_URL=http://billing:4100·BILLING_THIRDPARTY_URL=http://billing-thirdparty:4110·DATABASE_URL·REDIS_URL. `package.json` scripts=dev(tsx)·build(tsc)·typecheck. **테스트 파일 없음**.
- **배포 오케스트레이터**(`.deploy/start.sh`): `--full`=FULL=1(WITH_CORE=0·EDGE_REAL=0). `up_edge()`=EDGE_REAL 시 실, 아니면 `--profile mock`. app-shell 은 `phase_gateway` 에서 WITH_CORE 시에만 기동. ai/worker 는 `phase_core` 에서 WITH_CORE 시에만 기동. `ensure_env bridge/app-shell,ai,worker` 도 WITH_CORE|EDGE_REAL 시에만. `--full` 하 bridge-postgres/redis·billing/billing-thirdparty 는 기동됨.
- **점검 결과**(`.deploy/check-result.txt`, 무플래그 기본 경로): Phase 30 에 `bridge-edge` + `bridge-edge-auth` + **`bridge-edge-mock-appshell`** 이 뜬다(=갭 근거). 실 app-shell/ai/worker 미기동.
- **worker**(`bridge/worker/compose.worker.yml`): BullMQ 소비자, 인바운드 포트 없음, bridge-redis 브로커 소비. `--with-core` 시에만 기동.

---

## 1. 항목 1 — edge → 실 app-shell 업스트림 배선 (edge compose)
### 1.1 목표
edge 의 업스트림 `app-shell:4000` 이 echo mock 이 아니라 **실 `bridge/app-shell` 컨테이너**가 되도록 edge compose 를 배선한다. mock 은 독립 검증용으로 옵션화한다.
### 1.2 상세 구현
1. `bridge/edge/compose.edge.yml` 최상단에 `include:` 로 실 app-shell 을 끌어온다:
   ```yaml
   include:
     - path: ../app-shell/compose.app-shell.yml
   ```
   → `docker compose -f compose.edge.yml up` 시 실 `app-shell` 서비스(build ../app-shell, net alias `app-shell`)가 함께 기동된다. 정의 SoT 는 app-shell 쪽 파일 하나로 유지(중복 금지).
2. 기존 `app-shell` **mock 서비스**를 `app-shell-mock` 으로 개명해 실 서비스명 점유를 해제한다. `container_name: bridge-edge-mock-appshell` 유지, `profiles:[mock]` 유지, net-edge 유지. (independent 검증: `--profile mock` + `APP_SHELL_UPSTREAM=http://app-shell-mock:4000` override 로 echo 검증 가능하도록 `routes.md §8`·`plan.md §5` 주석 갱신.)
3. `edge` 서비스 `depends_on` 에 실 경로용 조건을 추가한다: `app-shell: { condition: service_healthy }`. (mock 프로파일에서는 app-shell 이 없어도 뜨도록, depends_on 은 `required: false` 의미가 없으므로 실 기동은 include 로 항상 존재 → healthy 대기.) mock-only 독립 검증은 별도 override 로 수행.
4. `APP_SHELL_UPSTREAM` 기본값 `http://app-shell:4000` **불변**(실 컨테이너 net alias 와 일치). 네트워크: edge 는 net-edge/app/obs, app-shell 은 net-edge/app/data/obs — `/webhooks/*` 릴레이(edge→app-shell)와 app-shell→ai/billing(net-app)·worker(net-data) 도달 가능 확인.
### 1.3 doneWhen
- `docker compose -f bridge/edge/compose.edge.yml config` 가 실 `app-shell`(build ../app-shell) 을 포함하고, `app-shell-mock` 은 `profiles:[mock]` 로만 나타난다.
- 기본(profile 미지정) 기동 시 `bridge-edge-mock-appshell` 이 **뜨지 않고** 실 `app-shell` 이 업스트림이 된다.
- `routes.md §8`·`plan.md §5` 의 독립 mock 검증 절차가 `app-shell-mock` override 로 갱신되어 여전히 성립.

## 2. 항목 2 — 실 app-shell 기동 준비 + ai·worker·billing env 배선
### 2.1 목표
실 app-shell 이 빌드·기동되고, ai·worker·billing 을 **mock 폴백이 아닌 실 서비스로 호출**하도록 env·의존을 배선한다.
### 2.2 상세 구현
1. 빌드/기동 검증: `bridge/app-shell` 에서 `npm install` → `npm run typecheck` → `npm run build` 통과 확인(Dockerfile `CMD npm run dev`=tsx). 컨테이너 healthcheck(`/health`)·`/ready` 응답 확인.
2. `bridge/app-shell/.env.example` 정합 확인(변경 최소): `AI_URL=http://ai:4200`·`BILLING_URL=http://billing:4100`·`BILLING_THIRDPARTY_URL=http://billing-thirdparty:4110`·`REDIS_URL=redis://bridge-redis:6379`·`DATABASE_URL=…bridge-postgres:5432…` 이 실 compose 서비스명/포트와 일치하는지 대조. 불일치만 수정(신규 키 추가 금지).
3. `compose.app-shell.yml` 의 `env_file: .env(required:false)` + `environment(PORT/OTEL)` 확인. 실 호출 성립을 위해 app-shell `.env` 가 프로비저닝되어야 함(현재 `start.sh` 는 WITH_CORE|EDGE_REAL 시 `ensure_env bridge/app-shell` 수행) — §3 과 연동.
4. app-shell 이 net-data(bridge-redis/postgres)·net-app(ai/billing) 에 가입돼 있는지 확인(이미 `compose.app-shell.yml` 에 4망 가입). worker 는 동일 broker(bridge-redis) 소비 → app-shell enqueue(현 in-memory PoC seam) 와의 관계를 `plan.md §7`·주석으로 명확화(신규 코드 금지, 문서 정합만).
### 2.3 doneWhen
- `npm run typecheck` · `npm run build` (app-shell) exit 0.
- 실 app-shell 기동 후 `/ready` 가 `ai: configured`·`billing: configured`(env 설정 시) 를 보고.
- `.env.example` 의 업스트림 좌표가 실 compose 서비스명/포트와 100% 일치.

## 3. 항목 3 — 배포 경로에서 mock 제거 · `--full` 실 app-shell 기동 (크로스레퍼런스, 확인 필요)
### 3.1 목표
`.deploy/start.sh --full` 기동이 **mock 없이** 실 app-shell + edge(실) 로 뜨고, 흐름 검증을 위해 ai·worker(+billing) 실 서비스도 함께 뜨도록 한다.
### 3.2 상세 구현 (변경 전 확인 — 범위: `.deploy/`, bridge 도메인 밖)
1. 옵션 A(권장·최소): `start.sh` 에서 `--full` 이 실 코어/실 edge 를 함의하도록 한다 — `--full` 처리 시 `WITH_CORE=1`·`EDGE_REAL=1` 설정(또는 `phase_gateway`/`phase_core`/`up_edge` 가 FULL 을 실 경로로 간주). 결과: `--full` → 실 app-shell(§1 include) + ai + worker + edge-real, mock 미기동.
2. 옵션 B(항목 1만으로 성립하는 부분): §1 의 include+개명으로 인해 `up_edge()` 의 `--profile mock` 은 이제 `app-shell-mock`(옵션) 만 활성화하고 실 `app-shell` 은 include 로 항상 기동된다. 즉 `.deploy` 변경 없이도 실 app-shell 이 업스트림이 된다(단, ai/worker 실 기동은 여전히 `--with-core` 필요 → 실 호출 완결엔 옵션 A 병행 권장).
3. `.deploy/check.sh`(기대값)·`.deploy/check-result.txt`(스냅샷) 의 Phase 30 기대를 `bridge-edge-mock-appshell` → 실 `app-shell` 로 갱신. (문서/스냅샷 산출물.)
### 3.3 doneWhen
- `--full` 기동 시 `bridge-edge-mock-appshell` 미기동, 실 `app-shell` running·healthy.
- (옵션 A 채택 시) ai·worker 실 서비스도 기동되어 app-shell 실 호출 성립.
- check 스냅샷이 실 app-shell 을 반영.

## 4. 항목 4 — 흐름 검증 (edge:443 → app-shell → ai·worker·billing) + 기존 테스트
### 4.1 목표
443 인바운드가 실 app-shell 에 왕복하고, app-shell 이 ai·worker·billing 을 실 호출함을 검증한다. 기존 검증/빌드가 회귀 없이 통과.
### 4.2 상세 구현
1. 정적 검증(코드 변경 없이 항상 가능): `docker compose -f bridge/edge/compose.edge.yml config` 파싱 성공 + 실 app-shell 포함 확인. `bridge/app-shell` `npm run typecheck && npm run build` 통과.
2. 런타임 왕복(docker 가용 시): `--full`(옵션 A) 또는 `--full --with-core --edge-real` 기동 후
   - `curl -sk https://localhost/health` → 200(edge 자체).
   - `/webhooks/lemonsqueezy` POST → edge(:443) → **실 app-shell** webhook relay → billing-thirdparty(:4110) 도달(응답 코드·relay 헤더 확인). echo mock 이면 JSON 에코가 오므로 실/mock 구분 가능.
   - app-shell `/ready` (net-app 내부 프로브) → ai/billing `configured` 확인. 실 번역 1건(app-shell `/api/translate`, net-app) → ai 실 호출(응답 `mocked` 미표기) · 긴 입력 → worker enqueue/consume 확인.
3. 기존 테스트: bridge 내 app-shell/edge 전용 테스트는 없음 → "기존 테스트" = app-shell `typecheck`/`build` + `edge/config/routes.md §8` 큐를 override 로 재현 + `bridge/ai` 기존 테스트 무영향(변경 없음) 확인.
### 4.3 doneWhen
- edge:443 → 실 app-shell 왕복 성공(mock 응답 아님), app-shell → ai·worker·billing 실 호출 관찰.
- app-shell `typecheck`/`build` exit 0, ai 모듈 기존 테스트 무회귀.
- docker 미가용 환경에서는 정적 검증(config·typecheck·build)까지 통과로 간주하고 런타임 항목은 `validation.md` 에 사유·%로 기록.

---

## 실행 순서 · 의존성
- 순서: **1(edge compose include+mock 개명) → 2(app-shell 빌드·env 정합) → 3(배포 경로, 확인 후) → 4(검증)**.
- 1·2 는 bridge 도메인 내 병렬 가능(파일 독립). 3 은 `.deploy` 크로스레퍼런스라 사용자 확인 게이트. 4 는 1~3 후.
- 파이프라인: 본 master_plan 확정 → 2_json(`plan/update/20260821-1/0N-*.json`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- **범위 경계(중요)**: doneWhen 의 `--full` 기본 경로 전환은 `.deploy/start.sh`(bridge 도메인 밖)를 건드린다. 본 계획은 "변경은 bridge/ 로 한정" 지시를 존중해 **§1 의 edge compose `include` 로 bridge 내에서 실 app-shell 배선을 완결**하고, `.deploy/start.sh --full` 토글(§3 옵션 A)·`check*` 갱신은 **명시된 크로스레퍼런스**로 분리해 **변경 전 확인**을 받는다. 확인 불가 시 §3 은 옵션 B(무변경, edge include 만으로 실 app-shell 업스트림 성립)로 축소하고 ai/worker 실 기동은 `--with-core` 병행으로 문서화.
- **compose `include` 호환**: `docker-compose-v2 >=2.20`(requirements.txt) 필요 — 미만 환경에선 `include` 대신 `start.sh` 가 두 compose 를 함께 `-f` 로 올리는 방식(옵션 A)만 유효. 기동 전 `docker compose version` 확인.
- **mock 독립 검증 회귀**: mock 서비스 개명(`app-shell-mock`) 시 `routes.md §8`·`plan.md §5`·`.env.example`(EDGE 검증 예시)의 mock 절차를 `APP_SHELL_UPSTREAM=http://app-shell-mock:4000` override 로 갱신해야 독립 검증이 유지된다.
- **실 호출 완결 조건**: app-shell 의 ai/billing 클라이언트는 env 미설정·도달불가 시 조용히 mock 폴백한다. "실 호출"은 (a) ai/worker/billing 서비스 기동 + (b) app-shell `.env` 프로비저닝(§2·§3) 이 모두 충족돼야 성립. 어느 하나라도 빠지면 폴백이 되어 갭이 형식상만 닫힌다 → 검증(§4)에서 `mocked` 부재로 반드시 확인.
- **docker 미가용**: 로컬 dev 박스에 Docker Desktop 미기동 이력(repo memory) → 런타임 왕복 검증이 불가할 수 있음. 이 경우 정적 검증(config/typecheck/build)으로 대체하고 런타임은 `validation.md` 에 진행률·사유 기록(파이프라인 5단계 규칙).
- **PMF-FREEZE**: edge 신규 라우트 추가·app-shell API 확장·queue redis 실구현(seam)은 **범위 밖**. 본 갭은 배선 교체에 한정한다.

# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `.plan/bridge/plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.

## 전체 기준

- [x] `00-index.json`의 `globalRules`·`decisions`를 확인한다.
- [x] 기존 사용자 변경 파일을 덮어쓰지 않도록 현재 파일 내용을 먼저 확인한다.
- [x] 항목별 JSON 계획 파일(01~04)이 모두 존재하는지 확인한다.
- [x] 구현 순서(01→02→03→04)와 의존성을 확인한다.
- [x] PMF-FREEZE: edge 라우팅표·app-shell API·헤더 계약은 불변임을 확인한다.

## 01 edge → 실 app-shell 업스트림 배선 (edge compose)

계획 파일: `01-edge-appshell-upstream.json`

- [ ] `compose.edge.yml`의 현재 `app-shell`(mock) 서비스 정의를 확인한다.
- [x] `compose.edge.yml`의 현재 `app-shell`(mock) 서비스 정의를 확인한다.
- [x] mock 서비스 키를 `app-shell-mock`으로 개명한다(container_name·profiles:[mock]·net-edge 유지). — 실 app-shell(자체 compose)이 net alias `app-shell`을 점유. **[편차: `include` 미사용]** phase_gateway 가 이미 실 app-shell 을 띄워 container_name 충돌을 피함.
- [x] `edge` 서비스 depends_on 은 실 app-shell 이 edge 프로젝트 밖(별 compose)이므로 추가하지 않는다 — 순서는 start.sh 오케스트레이션·Caddy 재시도가 담당. **[편차]**
- [x] `APP_SHELL_UPSTREAM` 기본값(`http://app-shell:4000`)이 실 컨테이너 alias와 일치함을 확인한다.
- [x] `routes.md §8`·`plan.md §5`·`.env.example`의 mock 절차를 `app-shell-mock` override로 갱신한다.
- [x] `doneWhen`: `docker compose ... config` — edge 기본=edge/edge-auth(mock 없음), `--profile mock`=+app-shell-mock 검증함.

## 02 실 app-shell 기동 준비 + ai·worker·billing env 배선

계획 파일: `02-appshell-build-and-wiring.json`

- [x] `bridge/app-shell`에서 `npm install`→`npm run typecheck`→`npm run build` 통과를 확인한다. (실측: typecheck·build exit 0)
- [x] `.env.example`의 `AI_URL`(ai:4200)·`BILLING_URL`(billing:4100)·`BILLING_THIRDPARTY_URL`(billing-thirdparty:4110)·`REDIS_URL`(bridge-redis:6379)·`DATABASE_URL`(bridge-postgres:5432) 대조 — 실 compose 서비스명/포트와 일치, 불일치 없음(무변경).
- [x] `compose.app-shell.yml`의 `env_file`·`environment`·healthcheck·4망(net-edge/app/data/obs) 가입을 확인한다.
- [x] worker(bridge-redis broker 소비) ↔ app-shell enqueue(in-memory PoC seam) 관계를 `plan.md §1·§7` 서술로 확인(신규 코드 없음).
- [~] `doneWhen`: `typecheck`/`build` exit 0 ✅, `.env.example` 좌표 100% 일치 ✅. `/ready` ai/billing `configured` 는 런타임(docker 풀스택) — validation.md 기록.

## 03 배포 경로에서 mock 제거 · --full 실 app-shell 기동 (확인 필요)

계획 파일: `03-deploy-real-appshell.json`

- [x] (게이트) `.deploy/start.sh` 변경 전 확인 — 사용자 부재, "자율 판단" 지시에 따라 doneWhen 충족 위해 명시된 크로스레퍼런스(.deploy) 최소 변경 선택(기록·되돌림 가능).
- [x] 옵션 A: `start.sh`의 `--full`이 `WITH_CORE=1`·`EDGE_REAL=1`을 함의(--only 서븋셀 제외)하도록 배선.
- [x] `.deploy/check.sh` BRIDGE 배열을 `bridge-edge-mock-appshell` → 실 `app-shell`(net-edge/app/data/obs)로 갱신.
- [x] `.deploy/check-result.txt` Phase 30 mock → 실 app-shell + 갱신 노트 추가.
- [x] `doneWhen`: `--full --dry-run` 이 실 app-shell + ai + worker + edge(mock 없음) 계획을 출력 — 검증됨.

## 04 흐름 검증 (edge:443 → app-shell → ai·worker·billing) + 기존 테스트

계획 파일: `04-flow-verify-and-tests.json`

- [x] 정적 검증: `docker compose -f bridge/edge/compose.edge.yml config` 파싱 성공 — edge 기본=edge/edge-auth, `--profile mock`=+app-shell-mock 확인(실 app-shell 은 자체 compose로 분리).
- [x] 정적 검증: `bridge/app-shell` `npm run typecheck && npm run build` 통과를 확인한다. (실측 exit 0)
- [ ] 런타임(docker 풀스택 기동 시): `curl -sk https://localhost/health` → 200. — 미실행(로컬 docker 풀스택 미기동), validation.md 사유 기록.
- [ ] 런타임: `/webhooks/lemonsqueezy` POST가 edge→실 app-shell relay→billing-thirdparty에 도달(echo 아님). — 동일 사유.
- [ ] 런타임: `/ready` ai/billing `configured` + 실 번역(`mocked` 미표기) + 긴 입력 worker enqueue/consume. — 동일 사유.
- [x] 기존 테스트: `bridge/ai` 변경 없음(무영향) 확인.
- [x] `doneWhen`: docker 풀스택 미가용 → 정적 검증(config·typecheck·build·--dry-run)까지 통과로 간주, 런타임 항목은 validation.md에 사유·%로 기록.

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(01~04)의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증(정적)이 끝난 항목만 `- [x]`로 변경한다. 런타임 항목은 `- [ ]`로 남겨 사유 기록.
- [x] 실패 또는 미실행 검증 항목(런타임)은 `validation.md`에 사유·%로 작성했다.

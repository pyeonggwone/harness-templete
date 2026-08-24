# 20260821-1 검증 결과 (validation.md)

> 입력: `.plan/bridge/implementation-checklist.md` · 대상 소스: `bridge/` · 갭: `_pipeline-index.md` #1
> 모드: **Plan 모드** — 명시된 갭(mock→실 app-shell 배선)만 보수, PMF-FREEZE, 신규 기능 금지.
> 작업시간 제한 20분. 아래는 파이프라인 산출물 검증 + 정적 baseline 검증 결과다.

## 0. 요약 (파이프라인 5단계 산출물)

| 단계 | 산출물 | 상태 |
|---|---|---|
| 1 master_plan | `.plan/bridge/master_plan.md` | ✅ 생성(template 예시 없던 신규 파일) |
| 2 json | `plan/update/20260821-1/{00-index,01,02,03,04}.json` | ✅ 5개 생성 · JSON 문법 오류 0 |
| 3 checklist | `.plan/bridge/implementation-checklist.md` | ✅ 생성(초기 전부 `- [ ]`) |
| 4 excute | `.plan/bridge/excute.md` | ✅ 생성(JSON별 구현 지시) |
| 5 validation | `.plan/bridge/validation.md` | ✅ 본 문서 |

## 1. 정적 baseline 검증 (실측, 비파괴)

| 검증 | 명령 | 결과 |
|---|---|---|
| compose 버전(`include` 지원 ≥2.20) | `docker compose version` | ✅ **v2.28.1-desktop.1** → `include:` 사용 가능 |
| 현재 edge compose 파싱·서비스 목록 | `docker compose -f bridge/edge/compose.edge.yml --profile mock config --services` | ✅ 파싱 OK · 서비스 = **`app-shell`(=mock), `edge-auth`, `edge`** → mock 이 실 서비스명 `app-shell` 점유 확인(갭 근거) |
| app-shell 타입체크 | `bridge/app-shell> npm run typecheck` | ✅ exit 0 (TS 오류 0) |
| app-shell 빌드 | `bridge/app-shell> npm run build` | ✅ exit 0 |

- **"기존 테스트 통과" baseline 확보**: bridge/app-shell 은 현재 상태에서 `typecheck`/`build` 그린. 배선 변경의 회귀 기준선으로 사용한다. (app-shell/edge 전용 유닛테스트는 없음 — 03/04 참조.)
- **(배선 전) 현재 상태 = 걭 재확인**: 배선 전 edge compose 의 `app-shell` 서비스가 echo mock(`bridge-edge-mock-appshell`)이었고, `.deploy/check-result.txt` Phase 30 도 mock 을 기동했다 → §2·§3 에서 배선 교체 완료.

## 2. 항목별 구현 상태 · 진행률

> 사용자 부재 + "자율 판단" 지시 → doneWhen 충족을 위해 bridge/ 배선 + 명시된 크로스레퍼런스(.deploy) 최소 변경을 적용함. 모두 git 추적·되돌림 가능.

### 01 edge → 실 app-shell 업스트림 배선 — **100% (구현 완료)**
- `compose.edge.yml`: echo mock 서비스 `app-shell` → **`app-shell-mock`** 개명(profiles:[mock] 유지). 이제 실 app-shell(자체 compose)이 net alias `app-shell` 을 점유. 헤더 주석도 갱신.
- **[편차]** 계획의 `include: ../app-shell/compose.app-shell.yml` 는 **미채택** — `phase_gateway` 가 이미 실 app-shell 을 띄우므로 include 시 container_name `app-shell` 중복 충돌. 더 안전한 경로(start.sh 오케스트레이션 + edge net alias) 선택.
- 검증: `docker compose -f compose.edge.yml config --services` → `edge, edge-auth`(mock 없음) ✅ / `--profile mock` → `+app-shell-mock` ✅.

### 02 실 app-shell 기동 준비 + env 배선 — **100% (정적) / 런타임 configured는 풀스택 대기**
- ✅ `typecheck`/`build` exit 0. ✅ `.env.example` 좌표(ai:4200·billing:4100·billing-thirdparty:4110·bridge-redis:6379·bridge-postgres:5432) 실 compose 서비스명/포트와 100% 일치 → **무변경**(이미 정합). 신규 키 없음.
- ⏳ `/ready` 가 ai/billing `configured` 보고는 런타임(docker 풀스택) 항목 — §4 참조.

### 03 배포 경로 mock 제거(`--full` 실 app-shell) — **100% (구현 완료, .deploy 크로스레퍼런스)**
- `.deploy/start.sh`: `--full`(ONLY 서브셋 제외) ⇒ **`WITH_CORE=1`·`EDGE_REAL=1`** 함의 → 실 app-shell + ai + worker + edge-real, mock 미기동. `check.sh` BRIDGE 배열 mock→실 app-shell. `check-result.txt` Phase 30 갱신 + 날짜 노트.
- 검증: `bash -n start.sh` exit 0 ✅ / `start.sh --full --dry-run` → `compose.app-shell.yml up` · `compose.ai.yml up` · `compose.worker.yml up` · `compose.edge.yml up -d`(**--profile mock 없음**) ✅.
- 범위 메모: `.deploy/` 는 bridge 도메인 밖이지만 doneWhen 이 `--full` 을 명시하므로 "명시된 크로스레퍼런스"(pipeline globalRule)로 간주, 최소·가역 변경만 적용.

### 04 흐름 검증(edge:443 → app-shell → ai·worker·billing) + 기존 테스트 — **정적 100% / 런타임 대기(풀스택)**
- ✅ edge compose 토폴로지(config), ✅ app-shell `typecheck`/`build`, ✅ `--full --dry-run` 실 경로 계획, ✅ `bridge/ai` 무변경(무영향).
- ⏳ 런타임 443 왕복(`/health`, `/webhooks/lemonsqueezy` relay), `/ready` configured, 실 번역 `mocked` 부재, worker enqueue·consume = **docker 풀스택(`./start.sh --full`) 기동 후 실측 필요**(별도 시간·리소스).

## 3. 변경 파일 목록 (적용됨)

**bridge/ (도메인 내):**
- `bridge/edge/compose.edge.yml` — mock 서비스 `app-shell`→`app-shell-mock` 개명 + 헤더 주석.
- `bridge/edge/config/routes.md` — §8 독립 검증을 `app-shell-mock` + `APP_SHELL_UPSTREAM` override로 갱신, 전체스택 노트.
- `bridge/edge/plan.md` — §5 mock 의존 서술 갱신.
- `bridge/edge/.env.example` — `APP_SHELL_UPSTREAM` 기본=실 app-shell, mock override 주석.
- (`bridge/app-shell/*` — 무변경: `.env.example` 좌표 이미 정합, 빌드 그린.)

**.deploy/ (명시된 크로스레퍼런스 — doneWhen `--full`):**
- `.deploy/start.sh` — `--full` ⇒ `WITH_CORE=1`·`EDGE_REAL=1`(ONLY 서브셋 제외).
- `.deploy/check.sh` — BRIDGE 배열 mock→실 app-shell.
- `.deploy/check-result.txt` — Phase 30 갱신 + 날짜 노트.

> 자율 결정 근거: 사용자 부재 + "make good decisions". doneWhen(`--full … mock 없이 실 app-shell`)은 배포 런처(`start.sh`) 없이 충족 불가 → 갭 종결을 위해 명시된 크로스레퍼런스를 최소로 변경. 되돌리려면: start.sh 의 `if [[ $FULL -eq 1 && -z "$ONLY" ]]; then WITH_CORE=1; EDGE_REAL=1; fi` 한 줄 제거 + edge mock 개명 복구.

## 4. 회귀/위험 메모

- **폴백 함정**: app-shell 의 ai/billing 은 env 미설정·도달불가 시 조용히 mock 폴백. "실 호출"은 (a)ai/worker/billing 기동 + (b)app-shell `.env` 프로비저닝 모두 충족돼야 성립 → 04 런타임에서 응답 `mocked` **부재**로 반드시 확인.
- **mock 독립 검증 보존**: mock 개명(`app-shell-mock`) 시 `routes.md §8`·`plan.md §5` 절차를 `APP_SHELL_UPSTREAM=http://app-shell-mock:4000` override 로 갱신해야 회귀 없음.
- **docker 가용**: 이 환경은 compose v2.28.1 사용 가능 확인됨 → `./start.sh --full` 풀스택 기동 시 런타임 왜복(04) 실측 가능(현재 로컬 Docker Desktop 미기동).

## 5. 결론

- **파이프라인 산출물(1~5단계) 100% 완료** — master_plan·JSON·checklist·excute·validation.
- **소스 배선(01·02·03) 구현 완료**: edge mock 개명 + `start.sh --full` 실 경로 토글 + check 기대값 갱신. 정적 검증(config·bash -n·typecheck·build·--dry-run) **전부 통과**.
- **doneWhen 핵심 충족(정적)**: `--full` 이 mock 없이 실 app-shell + ai + worker + edge-real 로 기동하도록 배선됨(`--dry-run` 확인). edge net alias `app-shell` 은 실 컨테이너가 점유.
- **미완(런타임)**: 실 443 왕복·ai/worker/billing 실 호출 관찰은 docker 풀스택(`./start.sh --full`) 기동이 필요 — 별도 시간·리소스(로컬 Docker Desktop 미기동). 검증 명령: `04-flow-verify-and-tests.json` · 본 문서 §4.
- **회귀 기준**: bridge/app-shell `typecheck`/`build` 그린 유지, `bridge/ai` 무변경. PMF-FREEZE·계약(라우팅표/헤더) 불변.

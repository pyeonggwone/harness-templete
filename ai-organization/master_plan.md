# master_plan.md — ai-organization 10부서 배선 + db-read→report→platform-write 실효 검증

> 템플릿: `.plan/template/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/ai-organization/` · JSON 산출물: `.plan/ai-organization/plan/update/20260821-1/*.json`
> 인덱스 항목 #4 (`.plan/_pipeline-index.md`) · 소스 `ai-organization/` · Wave 2 · 선행 2(db mart)

## 0. 개요

- 요구(인덱스 #4 갭): 배포에 **finance·strategy 2/10 부서만** 배선되어 있던 것을 → **나머지 8부서**(technology·product-commercial·legal-compliance·cloud-ai·ai-human-resources·experiences·devices·microsoft-ai)를 `compose.ai-org.yml`에 배선하고, 각 부서의 **db-read(→ db mart 읽기전용)→report→platform-write 실효**를 검증한다(템플릿 클론 탈피).
- **doneWhen(인덱스)**: `--full` 기동 시 **10부서 리포트가 main-platform 게시** · **db mart read-only 준수**.
- 확정된 결정(2026-08-21 · Discovery 반영):
  1. **배선(compose+bicep)은 이미 소스에 충족** — HEAD 커밋에 10/10 부서가 `compose.ai-org.yml`·`deploy/container-apps/main.bicep`에 존재(아래 Discovery). 따라서 본 세션의 **미충족 갭 = "실효(effectiveness) 실행 증빙 + drift 방지 parity + read-only 증빙 + --full 전체기동 증빙"**으로 재정의한다.
  2. **부서 로직은 변경하지 않는다** — 10부서 `agent.mjs`는 이미 서로 다른 고유 도메인 로직(클론 아님). PMF-FREEZE에 따라 buildReport 내용은 손대지 않고 **실효를 "증명"**한다.
  3. **`--full` = 전체 기동** — 신규 런타임 플래그를 만들지 않고, 이미 전 부서를 띄우는 `run-all.mjs`에 npm 스크립트 별칭(`full`/`full:once`)만 additive로 부여해 doneWhen 어휘를 실체화한다.
  4. **검증은 표준 라이브러리만** — `node:test`+`node:assert`. 새 외부 의존성 0(AGENTS.md 거버넌스).
  5. **변경 범위 = `ai-organization/` 한정** — `db/`·`main-platform` 런타임 로직은 건드리지 않는다(main-platform 게시판은 이미 10보드 시드됨).

### globalRules
- **PMF-FREEZE 존중** — 지정 갭(실효 검증·parity·read-only 증빙·--full 기동)만 보수. 신규 제품 기능·신규 부서 금지(근거: `../TODO.md`, `AGENTS.md` 거버넌스).
- **부서 격리 유지**(AGENTS.md 규칙1) — 검증 하네스는 **test-only**다. 부서 간 공유 **런타임** 코드를 만들지 않는다(테스트가 여러 agent를 import하는 것은 런타임 결합이 아니다).
- **db 읽기전용 path-jail**(규칙2) — `packages/core/src/db-read.mjs`에 쓰기 함수를 추가하지 않는다. `db/` 디렉토리를 변경하지 않는다. mart는 **읽기전용 소비만** 한다.
- **게시판 쓰기**(규칙3·5) — `POST /api/boards/:id/posts` + Bearer `MAIN_PLATFORM_TOKEN`, append-only. 토큰은 로그에 남기지 않는다.
- **advisory-only**(규칙4) — 부서는 1장 리포트(출처+disclaimer)만 만든다. 자동 실행/부수효과 금지.
- **HITL 경계** — dbSources 경로 변경·시크릿·게시판 정책·새 부서 추가는 사람 승인 사항. 본 세션은 **해당 없음**(검증·배선 parity·편의 스크립트만).
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인. 기존 파일(`package.json`) 편집은 **additive(스크립트 키 추가)** 로 한정.

### 현재 상태 (Discovery)
- **compose.ai-org.yml**: `main-platform` + **10부서 전부**(finance·strategy·technology·experiences·product-commercial·ai-human-resources·cloud-ai·devices·microsoft-ai·legal-compliance) 서비스가 **이미 배선됨**. 각 부서 `args.DEPT`, `MAIN_PLATFORM_URL=http://main-platform:3003`, `DB_MODE=${DB_MODE:-file}`, `../db:/db:ro`(읽기전용 마운트), `AI_ORG_AGENT_RUN_ON_START=1`, `depends_on: main-platform`. → `git diff HEAD`상 변경 없음(= HEAD 커밋 상태).
- **deploy/container-apps/main.bicep**: `param departments array`에 **10부서 전부** 나열. 부서=아웃바운드 전용 Container App(`department.bicep` loop), main-platform=external ingress + Azure Files(`mp-data`) 영속·단일 인스턴스 고정. `dbMode` 기본 `api`.
- **departments/**(10개, 각 고유 `agent.mjs` — 클론 아님)**:
  - `finance` → board `finance`(share `all-hands`), dbSources: `mart/revenue-monthly`·`mart/subscriptions-summary`·`app/infra-cost`·`admin/budgets`·`admin/capital-runway`.
  - `technology` → `technology`, dbSources: `app/incidents`·`app/deploys`·`admin/agents-registry`.
  - `product-commercial` → `product-commercial`, dbSources: `mart/subscriptions-summary`·`user/usage-summary`.
  - `strategy` → `quarterly`, `dbSources: []`, `usesFeed:true`(게시판 feed 종합→CEO 1장).
  - `experiences`·`cloud-ai`·`devices`·`microsoft-ai`·`ai-human-resources`·`legal-compliance` → 각자 보드+고유 dbSources(plan.md 표 기준).
- **packages/core**(`@ai-org/core`, 공유): `db-read.mjs`(file/api/sql 3모드, path-jail, **쓰기함수 없음**), `report.mjs`(결정적 조립+content hash, `num/usd/pct/citationsFrom`), `platform-write.mjs`(`postPost`·`getFeed`, Bearer), `daemon.mjs`(`runCycle`·`startDaemon`, 4h 스케줄, 기동 강제게시 재시도), `run.mjs`(bin `ai-org-run`, `--once`/`--interval-hours`/`--anchor-hour`).
- **run-all.mjs**: `departments/*` 동적 스캔 → 각 부서 cwd로 `packages/core/src/run.mjs`를 child process spawn, `process.argv.slice(2)`를 그대로 전달(→ `node run-all.mjs --once` 가능). **현재 `--full` 플래그/스크립트는 없음**(`npm run dev`=run-all).
- **main-platform**: `scripts/seed-boards.mjs`가 `departments/*` 폴더명 → 10 부서 보드 + `all-hands` + `quarterly` 생성(멱등). `data/boards.json`에 이미 12보드. 작성자 화이트리스트=부서 보드 id. API: `GET /api/boards|/api/feed|/api/archive`, `POST /api/boards/:id/posts`(Bearer), `/health`.
- **db/mart**: `README.md`만("아직구현금지") — `mart/*.json` 실파일 부재. finance·product-commercial은 `db-read`가 null 반환 → 리포트가 "특이사항 없음" **graceful 폴백**으로만 동작. (선행 "db mart 완료" 가정과 현 파일상태 불일치 — mart 실데이터는 **db 세션 #2 소관**, 본 세션 밖. ai-organization은 **읽기전용 소비 계약**만 증빙.)

### 격차 요약 (as-is → 목표)
| 항목 | 현재 | 목표 | 격차 |
|---|---|---|---|
| compose/bicep 배선 | 10/10 이미 존재(HEAD) | 10/10 유지 + drift 방지 | 실행 가능한 **parity 가드** 부재 |
| 부서 실효 | 고유 로직 존재하나 **실행 증빙 없음** | 10부서 db-read→report→platform-write **증명** | 클론 탈피를 보이는 **검증 테스트** 부재 |
| mart read-only | db-read 계층상 읽기전용 | 소비가 읽기전용·graceful임을 **증명** | read-only **회귀 테스트** 부재 |
| --full 기동 | run-all은 있으나 "--full" 어휘·게시 증빙 없음 | `--full` 전체기동 → 10 리포트 게시 | npm 스크립트 별칭 + **E2E 스모크** 부재 |

---

## 1. 항목 1 — 배선 parity 가드 (departments ≡ compose ≡ bicep)
### 1.1 목표
`departments/*`(10) · `compose.ai-org.yml` 부서 서비스(10) · `deploy/container-apps/main.bicep`의 `departments` 배열(10)이 **정확히 같은 10부서 집합**임을 실행 가능하게 고정하고, 셋 중 하나가 어긋나면(drift) 실패시킨다.
### 1.2 상세 구현
1. 신규 `ai-organization/test/wiring-parity.test.mjs`(node:test) — 의존성 없이:
   - `departments/`를 스캔해 디렉토리명 집합 A를 만든다(현재 10).
   - `compose.ai-org.yml`을 텍스트로 읽어 부서 서비스의 `args: DEPT: <id>` 라인에서 집합 B를 추출한다(YAML 파서 미사용 — 정규식, 외부 의존성 0).
   - `deploy/container-apps/main.bicep`의 `param departments array = [ ... ]` 블록에서 따옴표 문자열 집합 C를 추출한다.
   - `assert.deepEqual(sorted(A), sorted(B))`, `assert.deepEqual(sorted(A), sorted(C))`, 그리고 A가 정규 10부서(canonical list)와 일치하는지 확인.
2. 정규 10부서 목록을 테스트 상단 상수로 두어(문서화), 새 부서 추가 시 HITL로만 갱신되게 한다.
### 1.3 doneWhen
- `node --test test/wiring-parity.test.mjs` 통과. departments·compose·bicep 세 소스가 동일한 10부서. 하나라도 빠지면 테스트 실패(drift 가드 실효).

## 2. 항목 2 — 10부서 db-read→report→platform-write 실효(클론 탈피) 검증
### 2.1 목표
10부서 각각이 **선언한 dbSources를 읽고(read) → 서로 구별되는 리포트를 조립(report) → 올바른 보드에 게시(write)**하는 전 체인을 결정적으로 증명한다. "템플릿 클론"이 아니라 부서별로 실제 다른 산출을 낸다는 것을 보인다.
### 2.2 상세 구현
1. 신규 `ai-organization/test/department-effectiveness.test.mjs`(node:test) — `@ai-org/core`의 `runCycle`를 **의존성 주입**으로 구동:
   - 각 `departments/<id>/agent.mjs`를 동적 import.
   - `deps.dbRead = { readMany(paths) }` = 부서 dbSources 키에 맞춘 **픽스처 데이터** 반환(finance엔 mart/app/admin, technology엔 incidents/deploys 등).
   - `deps.platform = { postPost(capture), getFeed() }` = 게시 호출을 캡처(디스크·네트워크 없음). strategy용 `getFeed`는 타 부서 글이 있는 합성 feed 반환.
   - `deps.state = {}`, `deps.force = true`로 디스크 상태·hash 스킵 없이 1회 게시 강제.
2. 단언(assert):
   - 각 부서가 자신의 `board`로 정확히 1건 게시(strategy→`quarterly`, 나머지→자기 보드, shareBoard 있으면 `all-hands` 추가 게시).
   - **제목이 10부서 전부 상이**(클론 아님) — 게시 제목 집합 크기 = 10.
   - 각 리포트 본문이 부서 고유 신호 포함(예: finance=MRR/런웨이 문구·`db/mart/...` citation, technology=인시던트/배포, strategy=feed 종합 문구/`main-platform /api/feed` citation).
   - 게시 payload가 `postPost` 계약(board/author/title/body) 준수, author=부서 id.
3. 참고: 부서 로직은 **읽기만** 하고 수정하지 않는다(PMF-FREEZE).
### 2.3 doneWhen
- `node --test test/department-effectiveness.test.mjs` 통과. 10부서가 각자 보드로 게시, 제목 10종 상이, 부서별 고유 citation/지표 확인 → db-read→report→platform-write 실효·클론 탈피 증명.

## 3. 항목 3 — mart 읽기전용 소비 · graceful 폴백 증빙
### 3.1 목표
finance·product-commercial의 `mart/*` 소비가 **읽기전용**이며, mart 부재 시 **graceful 폴백**함을 증명한다. db-read 계층에 쓰기 경로가 없고, 소비 사이클이 `db/` 를 **변경하지 않음**을 고정한다(doneWhen "db mart read-only 준수").
### 3.2 상세 구현
1. 신규 `ai-organization/test/db-readonly.test.mjs`(node:test):
   - **표면 단언**: `import * as core from '@ai-org/core'` 후 `core.dbRead`에 `readJson`/`readMany`/`getMode`/`getDbDir`/`close`만 있고 **write/delete/writeJson 류 export가 없음**을 확인.
   - **읽기전용 사이클 단언**: 임시 픽스처 `db/` 디렉토리(예: `mart/subscriptions-summary.json`) 생성 → `AI_ORG_DB_DIR`=픽스처로 file 모드 read → 디렉토리 스냅샷(파일 목록+내용 해시)이 read 전후 **불변**임을 확인(부수효과 0).
   - **path-jail 단언**: `readJson('../../etc/passwd')`·절대경로·`\0` 포함 경로가 모두 null(탈출 거부).
   - **graceful 폴백 단언**: mart 소스가 없을 때(픽스처 미제공) finance/product-commercial `buildReport({db})`가 throw 없이 "특이사항 없음"류 권고를 포함.
   - **mart 실경로 단언**: mart 픽스처를 제공하면 finance/product-commercial 리포트에 mart 파생 지표(MRR·구독 분포 등)가 반영(읽기 경로 실효).
2. `db/`(소스)는 절대 수정하지 않는다 — 픽스처는 `os.tmpdir()` 하위 임시 디렉토리를 쓴다.
### 3.3 doneWhen
- `node --test test/db-readonly.test.mjs` 통과. db-read에 쓰기 함수 없음 확인, 읽기 사이클이 db 디렉토리 불변, path-jail 탈출 거부, mart 유/무에 따라 실경로/폴백 각각 동작 → "db mart read-only 준수" 증명.

## 4. 항목 4 — `--full` 전체 기동 → 10부서 리포트 게시 증빙
### 4.1 목표
`--full`(전체 조직 기동)로 10부서가 main-platform에 리포트를 게시함을 증빙한다. 신규 런타임 플래그 없이 기존 `run-all.mjs` 전체기동에 어휘·게시 증빙을 붙인다.
### 4.2 상세 구현
1. `ai-organization/package.json` **scripts에 additive 추가**(기존 키 보존, 덮어쓰기 아님):
   - `"full": "node run-all.mjs"` — 전체 부서 데몬 기동(기동 시 강제 게시).
   - `"full:once": "node run-all.mjs --once"` — 전체 부서 1회 게시 후 종료(CI/검증용).
2. 신규 `ai-organization/test/full-run.e2e.mjs`(라이브 스모크, 선택 실행 — `npm test` 자동 발견에서 제외되게 `*.test.mjs`가 아닌 `*.e2e.mjs` 네이밍):
   - 임시 `MAIN_PLATFORM_DATA_DIR`에 `seed-boards.mjs`로 12보드 시드 → main-platform 서버를 임시 PORT로 기동(`/health` 대기).
   - 픽스처 `db/`(mart 포함) + `MAIN_PLATFORM_URL`=임시 서버로 `node run-all.mjs --once` 실행.
   - `GET /api/feed`가 **10부서 author 전부** 포함하는지 확인(strategy 포함 시 feed 순서 고려해 재실행 1회 허용).
   - 종료: 서버·자식 프로세스·임시 디렉토리 정리.
3. README(선택, additive) — "전체 기동" 사용법에 `npm run full` / `npm run full:once` 한 줄 추가(문서화, 런타임 불변).
### 4.3 doneWhen
- `npm run full:once` 실행 시 10부서가 각자 보드로 게시. main-platform `/api/feed`에 10 author. db는 읽기전용 유지(항목 3). (E2E 스모크는 환경 제약 시 항목 2의 결정적 증빙으로 대체 가능 — validation.md에 사유 기록.)

---

## 실행 순서 · 의존성
- 순서: **1(parity) → 2(effectiveness) → 3(mart read-only) → 4(--full 기동)**.
- 병렬: 1·2·3은 서로 독립(각기 다른 test 파일) — 병렬 구현 가능. 4의 E2E 스모크는 2 확인 후 실행 권장.
- 선행: 인덱스상 2(db mart). 단 mart 실데이터는 db 세션 소관이며, 본 세션은 **읽기전용 소비 계약**만 증빙(mart 부재 시 폴백 경로도 함께 검증).
- 파이프라인: 본 master_plan 확정 → 2_json(`plan/update/20260821-1/00~04-*.json`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- **선행 불일치(mart)**: `db/mart`가 "아직구현금지"라 mart 실데이터가 없다. 본 세션은 읽기전용 소비·graceful 폴백을 증빙하고, mart 게이트 해제(실데이터 제공)는 **db 세션(#2)의 HITL 소관**으로 남긴다.
- **`--full` 해석**: 신규 플래그 대신 `run-all.mjs` 전체기동에 npm 스크립트 별칭만 additive로 부여(런타임 동작 불변, 되돌리기 쉬움). `package.json`은 기존 키를 보존한 채 스크립트만 추가한다 — 편집 전 현재 내용 확인.
- **E2E 스모크 안정성**: 서버+10 child process 기동은 Windows/20분 검증창에서 불안정할 수 있어, **결정적 주입 테스트(항목 2)**를 1차 실효 증빙으로 삼고 라이브 스모크는 보조로 둔다.
- **부서 격리**: 검증 테스트가 10 agent를 import하지만 이는 test-only이며 부서 간 **런타임** 공유 코드를 만들지 않는다(AGENTS.md 규칙1 유지).

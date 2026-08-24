# validation.md — ai-organization 20260821-1 검증 결과

> 입력: `implementation-checklist.md` · 계획: `plan/update/20260821-1/*.json`
> 케이스: ai-organization(#4) — 10부서 배선 + db-read→report→platform-write 실효 검증
> 검증 시각: 2026-08-21 · 소요: 20분 제한 내 완료(테스트 실행 총 ~5초). **전 항목 100% 통과.**

## 요약

| 항목 | 계획 파일 | 결과 | 진행률 |
|---|---|---|---|
| 01 배선 parity 가드 | `01-wiring-parity.json` | ✅ PASS | 100% |
| 02 부서 실효(클론 탈피) | `02-department-effectiveness.json` | ✅ PASS | 100% |
| 03 mart 읽기전용·폴백 | `03-mart-readonly.json` | ✅ PASS | 100% |
| 04 `--full` 전체기동 게시 | `04-full-run.json` | ✅ PASS | 100% |

- 결정적 검증: `node --test test/wiring-parity.test.mjs test/department-effectiveness.test.mjs test/db-readonly.test.mjs` → **# tests 10 · # pass 10 · # fail 0**.
- 라이브 스모크: `AI_ORG_E2E=1 node --test test/full-run.e2e.mjs` → **PASS(1/1, ~2.4s)**, 종료 후 잔여 node 프로세스 0.
- 워크스페이스: `npm install --omit=optional` → `node_modules/@ai-org/core`·`.bin/ai-org-run` 심링크 생성. `package.json`·`package-lock.json` git 변경 없음(설치는 심링크만).

## doneWhen 매핑(인덱스 #4)

- **`--full` 기동 시 10부서 리포트가 main-platform 게시** → ✅ 라이브 스모크에서 `run-all.mjs --once`가 실서버 `/api/feed`에 10 author(ai-human-resources·cloud-ai·devices·experiences·finance·legal-compliance·microsoft-ai·product-commercial·strategy·technology) 전부 게시. 결정적 테스트(02)에서도 10부서 각자 보드 게시·제목 10종 상이 확인.
- **db mart read-only 준수** → ✅ `db-read` 표면에 쓰기 함수 없음, 읽기 사이클 후 db 디렉토리 스냅샷 불변, path-jail 탈출 거부(03). `../db:/db:ro` 마운트·소스 `db/` 미변경.

## 항목별 상세

### 01 배선 parity 가드 — 100%
- `test/wiring-parity.test.mjs` 4 test 통과.
- `departments/`(10) ≡ `compose.ai-org.yml`의 `DEPT:`(10) ≡ `main.bicep`의 `departments` 배열(10) = 정규 10부서(CANONICAL). 셋 중 하나라도 누락 시 실패하는 drift 가드 실효.
- 검증: `node --test test/wiring-parity.test.mjs` (pass).

### 02 부서 실효(클론 탈피) — 100%
- `test/department-effectiveness.test.mjs` 통과. `@ai-org/core` `runCycle`을 dbRead/platform 주입으로 10부서 구동.
- 각 부서가 자기 board로 게시(strategy→`quarterly`, 나머지→자기 보드 + `all-hands` 공유), **게시 보드 10종·제목 10종 상이** → 템플릿 클론 아님.
- 고유 신호 확인: finance=`MRR`·`db/mart/` citation, technology=`인시던트`, strategy=`/api/feed` 종합, product-commercial=`플랜 분포`.
- 검증: `node --test test/department-effectiveness.test.mjs` (pass).

### 03 mart 읽기전용·graceful 폴백 — 100%
- `test/db-readonly.test.mjs` 5 test 통과.
- `core.dbRead` export = readJson/readMany/getMode/getDbDir/close만(쓰기성 export 0).
- 임시 `db/` 픽스처 file-mode 읽기 후 디렉토리 스냅샷(파일 목록+SHA-256) **불변**(부수효과 0).
- path-jail: `../../../../etc/passwd`·`\0` 포함·없는 파일 모두 null.
- mart 부재 시 finance/product-commercial graceful 폴백('특이사항 없음'류), mart 픽스처 제공 시 MRR·구독 분포 등 실경로 반영.
- 소스 `db/`는 미변경(임시 `os.tmpdir()` 픽스처만 사용).
- 검증: `node --test test/db-readonly.test.mjs` (pass).

### 04 `--full` 전체기동 게시 — 100%
- `package.json` scripts additive 추가: `full`=`node run-all.mjs`, `full:once`=`node run-all.mjs --once`(기존 `dev`/`test`/`seed` 보존).
- `test/full-run.e2e.mjs`(skip-gated): 임시 데이터 디렉토리에 `boards.json` 시드 → main-platform 서버 임시 PORT 기동 → 픽스처 `db/`(mart 포함) + `MAIN_PLATFORM_URL`로 `run-all.mjs --once` → `/api/feed` 폴링.
- 검증: `AI_ORG_E2E=1 node --test test/full-run.e2e.mjs` → PASS(10 author 전부 게시, ~2.4s), teardown 후 잔여 프로세스 0.

## 미실행/보류 항목(사유)

- **(선택) README `npm run full` 1줄 추가** — 미적용. 런타임·검증에 무관한 문서 편의 항목이며, 실효/게시 증빙은 npm 스크립트+E2E로 이미 충족. 필요 시 후속 additive 편집으로 반영 가능(HITL 아님).
- **mart 실데이터(전날 익명·집계 마트)** — 본 세션 범위 밖. `db/mart`는 "아직구현금지"(placeholder)이며, ai-organization은 **읽기전용 소비 계약**만 증빙했다(부재 시 graceful 폴백, 존재 시 실경로 반영). mart 게이트 해제(실데이터 제공)는 **db 세션(#2)의 HITL 소관**.

## PMF-FREEZE / 거버넌스 준수

- 부서 `buildReport` 로직·`dbSources`·게시판 정책·시크릿 **미변경**. 신규 부서·신규 제품 기능 **없음**.
- 신규 산출물 = 검증 test 3종 + 라이브 스모크 1종(test-only) + `package.json` 스크립트 별칭(additive). 새 외부 의존성 0(`node:test`/`node:assert`만).
- 변경 범위 = `ai-organization/`(자체 nested git repo) 한정. `db/`·`main-platform` 런타임 로직 미변경.

## 회귀 여부

- 전 항목 통과 — **1단계 회귀 불필요.** 파이프라인 완료(master_plan → json → checklist → excute → validation).

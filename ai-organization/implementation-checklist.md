# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
케이스: ai-organization(#4) — 10부서 배선 + db-read→report→platform-write 실효 검증.

## 전체 기준

- [x] `00-index.json`의 `globalRules`(PMF-FREEZE·부서 격리·db 읽기전용·append-only·advisory-only·HITL·additive 편집)를 확인한다.
- [x] 기존 사용자 변경 파일을 덮어쓰지 않도록 현재 파일 내용을 먼저 확인한다(특히 `ai-organization/package.json` — additive 편집만).
- [x] 항목별 JSON 계획 파일(01~04)이 모두 존재하는지 확인한다.
- [x] 변경 범위가 `ai-organization/`로 한정되는지 확인한다(`db/`·`main-platform` 런타임 로직 미변경).
- [x] Discovery 사실 확인: compose·bicep에 10부서가 이미 배선(HEAD)되어 있음을 재확인한다.

## 01 배선 parity 가드

계획 파일: `01-wiring-parity.json`

- [x] `01-wiring-parity.json`의 `implementation` 항목을 확인한다.
- [x] `ai-organization/departments/` 디렉토리명 10개를 확인한다(집합 A).
- [x] `compose.ai-org.yml`에서 `DEPT: <id>` 10개를 확인한다(집합 B).
- [x] `deploy/container-apps/main.bicep`의 `param departments array`에서 10개를 확인한다(집합 C).
- [x] 신규 `test/wiring-parity.test.mjs`를 작성한다(외부 의존성 0, 정규식 파싱).
- [x] 정규 10부서 CANONICAL 상수를 테스트 상단에 문서화한다.
- [x] A=B=C=CANONICAL 단언을 구현한다.
- [x] `doneWhen`: `node --test test/wiring-parity.test.mjs` 통과를 확인한다.

## 02 부서 실효(클론 탈피) 검증

계획 파일: `02-department-effectiveness.json`

- [x] `02-department-effectiveness.json`의 `implementation` 항목을 확인한다.
- [x] 신규 `test/department-effectiveness.test.mjs`를 작성한다.
- [x] 10부서 `agent.mjs`를 동적 import하는 로직을 구현한다.
- [x] `deps.dbRead.readMany`가 부서 dbSources 키에 맞춘 픽스처를 반환하도록 구현한다.
- [x] `deps.platform.postPost`(캡처)·`getFeed`(strategy용 합성 feed)를 구현한다.
- [x] `deps.state={}`, `deps.force=true`로 `runCycle`를 구동한다.
- [x] 각 부서가 자기 `board`로 게시(strategy→quarterly, shareBoard→all-hands)함을 단언한다.
- [x] 게시 제목 10종이 전부 상이함(클론 아님)을 단언한다.
- [x] 부서 고유 신호(finance MRR/citation, technology 인시던트, strategy feed 종합)를 단언한다.
- [x] payload 계약(board/author/title/body, author=부서 id)을 단언한다.
- [x] `doneWhen`: `node --test test/department-effectiveness.test.mjs` 통과를 확인한다.

## 03 mart 읽기전용 · graceful 폴백

계획 파일: `03-mart-readonly.json`

- [x] `03-mart-readonly.json`의 `implementation` 항목을 확인한다.
- [x] 신규 `test/db-readonly.test.mjs`를 작성한다.
- [x] `core.dbRead` export에 write/delete/writeJson 류가 없음을 단언한다(표면 단언).
- [x] 임시 db/ 픽스처 생성→file 모드 read→디렉토리 스냅샷 불변을 단언한다(읽기전용 사이클).
- [x] path-jail 탈출(`../`·절대경로·`\0`)이 모두 null을 단언한다.
- [x] mart 부재 시 finance/product-commercial 폴백('특이사항 없음')을 단언한다.
- [x] mart 픽스처 제공 시 mart 파생 지표 반영을 단언한다.
- [x] `db/`(소스)를 수정하지 않고 임시 디렉토리만 사용함을 확인한다.
- [x] `doneWhen`: `node --test test/db-readonly.test.mjs` 통과를 확인한다.

## 04 --full 전체 기동 → 10 리포트 게시

계획 파일: `04-full-run.json`

- [x] `04-full-run.json`의 `implementation` 항목을 확인한다.
- [x] `ai-organization/package.json` 현재 내용을 확인한다(덮어쓰기 방지).
- [x] scripts에 `full`/`full:once`를 additive로 추가한다(기존 키 보존).
- [x] 신규 `test/full-run.e2e.mjs`(라이브 스모크, `*.e2e.mjs` 네이밍)를 작성한다.
- [x] 임시 데이터 디렉토리 boards.json 복사→서버 기동(/health 대기)을 구현한다.
- [x] 픽스처 db + `run-all.mjs --once` 실행→`/api/feed` 10 author 확인 로직을 구현한다.
- [x] 서버·자식 프로세스·임시 디렉토리 정리(teardown)를 구현한다.
- [ ] (선택) README에 `npm run full` 사용법 1줄을 additive로 추가한다.
- [x] `doneWhen`: `AI_ORG_E2E=1`로 라이브 스모크 실행 시 10부서 게시·`/api/feed` 10 author 확인(2.4s PASS). `npm run full:once`는 별칭.

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(01~04)의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [x] `cd ai-organization && node --test test/*.test.mjs`로 parity·effectiveness·read-only 3종(10 tests)이 통과함을 확인한다.
- [x] db 읽기전용 준수(쓰기 함수 없음·db 디렉토리 불변)를 확인한다.
- [x] 실패 또는 미실행 검증 항목은 `validation.md`에 사유를 작성한다(선택 README 1줄만 미적용 — 런타임 무관).

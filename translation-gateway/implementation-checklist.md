# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
처음 생성 시 모든 항목은 미완료 `- [ ]`다. `4. excute_prompt.md` 실행 단계에서 해당 JSON 항목을 실제 구현/검증한 직후에만 `- [x]`로 바꾼다.

## 전체 기준 (`00-index.json`)

- [x] `00-index.json`의 `globalRules`를 확인한다(PMF-FREEZE, 변경 범위=app/translation-gateway/, supervised 제약, Repair=문서 보정만, 원본 비손상, 0-dep, 데이터 정책).
- [x] 선행 계약(6 app-engine=ppt-translate-v3 SoT, 5 app-platform=validation 사용자 job autoCorrect 비활성)을 읽기 고정으로 전제한다.
- [x] 기존 사용자 변경 파일(server.mjs·lib/*·deploy/*)을 덮어쓰지 않도록 현재 내용을 먼저 확인한다.
- [x] 항목별 JSON 계획 파일(01~06)이 모두 존재하는지 확인한다.
- [x] 실행 순서(01→02→03→04→06→05)와 doneWhen(실 PPTX 1건 E2E·실패 시 원본 비손상 별도 결과·미설정 시 회귀 없음)을 확인한다.

## 01 Pilot worker job API

계획 파일: `01-pilot-worker-job-api.json`

- [x] `01-pilot-worker-job-api.json`의 `implementation` 항목을 확인한다.
- [x] `worker/` 신규 디렉토리 대상 파일의 현재 상태(미존재)를 확인한다.
- [x] `worker/server.mjs`(127.0.0.1:4020): `POST /jobs`·`GET /jobs/:id`·`GET /jobs/:id/artifact/:name`·`GET /health`를 vanilla node http로 구현한다.
- [x] `worker/lib/runner.mjs`: ppt-translate-v3를 validation 활성(`--validation-url`/`--validation-threshold`/`--no-move-done`)으로 spawn하고 산출물을 job `output/`으로 수집한다. COM 미가용 시 `unavailable` 반환.
- [x] `worker/lib/jobstore.mjs`: job 메타를 `job.json`으로 영속(crash recovery).
- [x] `worker/lib/config.mjs`·`worker/package.json`·`worker/.env.example`을 0-dep로 작성한다.
- [x] supervised 제약: localhost 바인드 + `x-pilot-secret` 필수 헤더(미일치 401/403)를 적용한다.
- [x] `doneWhen`: phase 전이(translate→qa→repair→done)·artifact 다운로드·COM 미가용 사유·시크릿 게이트를 만족하는지 확인한다.

## 02 Gateway worker-client executor

계획 파일: `02-gateway-worker-client.json`

- [x] `02-gateway-worker-client.json`의 `implementation` 항목을 확인한다.
- [x] `lib/adapters/worker.mjs`: `createWorkerClient({baseUrl,secret})`(submit/poll/streamLogs/fetchArtifacts)를 0-dep로 구현한다.
- [x] `lib/engines.mjs createEngineRunner`: `kind==='ppt' && config.pilotWorkerUrl` 시 worker executor 선택, 미설정 시 기존 spawn/noop 분기 불변으로 유지한다.
- [x] worker 결과를 `{status,outputs,uniJsonPath}` 계약으로 반환해 dispatch가 무변경 동작하게 한다.
- [x] 보안: `x-pilot-secret` 주입, URL·시크릿은 비추적 `.env`, 에러 시 내부정보 미노출.
- [x] `doneWhen`: 위임 수집·다운로드·미설정 회귀 없음을 확인한다.

## 03 QA→Repair 단계 모델

계획 파일: `03-qa-repair-phase-model.json`

- [x] `03-qa-repair-phase-model.json`의 `implementation` 항목을 확인한다.
- [x] `lib/dispatch.mjs`: running 하위 `phase`(translate→qa→repair) 추가, `setStatus`/`emit` 프레임에 phase 포함(터미널 status 집합 불변).
- [x] `server.mjs`: SSE `/jobs/:id/events` 프레임에 `phase` 필드 추가(logs/filename 유지).
- [x] QA/Repair 요약(`qaSummary`/`repairSummary`)을 job 메타로 patch(write-through)한다.
- [ ] viewer/download가 QA 리포트를 asset(`report`)으로 노출하도록 파일명 규칙을 정합한다. *(후속: worker QA 산출물(`validation-pptx-result.json`)이 `report` 규칙 미부합 → artifact로 분류)*
- [x] non-ppt(pdf/epub) 잡은 phase 없이 기존과 동일 동작(하위호환)함을 확인한다.
- [x] `doneWhen`: phase 순차 노출·요약 기록·non-ppt 불변을 확인한다.

## 04 실패 격리 · 원본 비손상 · 별도 결과 파일

계획 파일: `04-failure-isolation-separate-result.json`

- [x] `04-failure-isolation-separate-result.json`의 `implementation` 항목을 확인한다.
- [x] 비손상 불변식: 업로드 bytes는 `input/` read-only, 보정본은 별도명(`{stem}_KR_repaired.pptx`), 원본/번역본 in-place 수정 금지를 구현한다.
- [x] 실패 시 `output/result-<jobId>.json`(사유·미보정 슬라이드·수동검토)을 생성하고 번역본을 유지한다.
- [ ] `notifyComplete` payload에 `degraded`/`manualReview`를 반영한다. *(부분: `degraded` 반영, `manualReview` 후속)*
- [ ] `/jobs/:id/download`: QA pass=보정본, 실패=번역본+result 리포트(원본 절대 미제공)를 반환한다. *(후속: gateway download-on-failure — worker 레벨 번역본·result 보존은 완료)*
- [ ] ops 하드닝: scratch 자동 삭제, `MAX_UPLOAD_BYTES`·`engineTimeoutMs` 재사용, crash recovery(durable store+worker job.json)를 구현한다. *(부분: 상한·timeout·job.json crash recovery 완료, scratch 자동삭제 후속)*
- [x] `doneWhen`: 실패 주입 시 원본·번역본 바이트 불변·result 파일 생성을 확인한다(scratch 정리 제외).

## 06 config · env · deploy · docs

계획 파일: `06-config-deploy-docs.json`

- [x] `06-config-deploy-docs.json`의 `implementation` 항목을 확인한다.
- [x] `lib/config.mjs`: `pilotWorkerUrl`·`pilotWorkerSecret`·`qaThreshold`(0.95)·`qaValidationUrl`(http://127.0.0.1:4010/validate)을 추가하고 미설정 시 회귀 없음을 유지한다.
- [x] `.env.example`·`worker/.env.example`에 신규 키 + supervised 제약 주석을 추가한다.
- [x] `deploy/README.md`(또는 `worker/README.md`)에 supervised desktop 설치·기동 안내와 무인 서비스 금지(TODO P0 + Microsoft 비지원 링크)를 명시한다.
- [x] gateway/worker README에 "사용자 문서·번역문 모델 학습 미사용" 데이터 정책을 명문화한다(TODO P2).
- [x] `doneWhen`: config 반영·미설정 회귀 없음·문서 문구를 확인한다.

## 05 E2E 배선·검증 (업로드→상태→QA→Repair→다운로드)

계획 파일: `05-e2e-upload-qa-repair-download.json`

- [x] `05-e2e-upload-qa-repair-download.json`의 `implementation`·검증 항목을 확인한다.
- [x] `scripts/e2e-pilot.mjs`: mock worker로 업로드→phase 확인→download(크기>0·OOXML 무결성)·실패 격리(원본 불변+result 리포트)를 검증한다.
- [x] `test/pilot-e2e.test.mjs`: worker executor 주입(mock)으로 phase 전이·download·실패 격리를 `node --test`로 검증한다(0-dep).
- [x] 실 COM 게이트: `RUN_PILOT_E2E=1`+`PILOT_WORKER_URL` 시 실 worker 회귀는 Windows+PowerPoint 호스트에서만 실행(현 환경 skip)임을 표시한다.
- [x] `doneWhen`: mock E2E 성공+실패 격리 통과, 실 COM E2E는 Pilot 호스트 게이트로 분리됨을 확인한다.

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(01~06)의 구현 항목을 처리한다(04 일부·03 리포트-asset은 명시된 후속).
- [x] 구현이 끕난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끕난 항목만 `- [x]`로 변경한다(`node --check`·mock E2E·`node --test` 51/51).
- [x] 실 COM E2E 등 현 환경에서 실행 불가한 검증은 `validation.md`에 사유(Windows Pilot 호스트 게이트)와 진행률(%)을 작성한다.
- [x] `PILOT_WORKER_URL` 미설정 시 기존 spawn/noop·non-ppt 경로 회귀 없음을 최종 확인한다(51/51).

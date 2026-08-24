# validation.md — translation-gateway 20260821-1 검증

입력: `implementation-checklist.md` · 대상: `plan/update/20260821-1/*.json` · 소스: `master_plan.md`
모드: Plan(문제 정의) — 본 세션 산출물은 **파이프라인 계획 패키지**(stage 1~4)이며, 코드 구현(stage 4 실행)은 항목별 JSON을 각각 별도 세션에서 진행한다(`README.md`: "JSON 1개=작업 1개, 별도 세션 병렬 구현").

## 1. 검증 범위 (이 세션에서 수행한 것)

계획 단계에서 실행 가능한 정적 검증만 수행했다. 소스 코드 변경(app/translation-gateway/)은 미수행 → 항목별 구현 검증은 실행 세션에서 진행한다.

- [x] JSON 문법 검증 — `00-index.json`+`01~06` 7개 모두 파서 오류 0(get_errors).
- [x] 계획 정합성 — 각 JSON의 `files`/`referenceReadOnly`가 Discovery로 확인된 실존 경로(`server.mjs`·`lib/engines.mjs`·`lib/dispatch.mjs`·`lib/config.mjs`·`lib/routing.mjs`·`lib/workspace.mjs`·`deploy/`)와 미존재 신규 경로(`worker/*`)로 구분됨.
- [x] 갭 근거 정합 — `../../TODO.md` P2(통합) 4개 항목(worker 연결·QA→Repair E2E·autoCorrect 비활성 경계·ops 하드닝·데이터 정책)이 항목 01~06으로 전부 매핑됨.
- [x] 선행 계약 고정 — 6 app-engine(ppt-translate-v3 SoT)·5 app-platform(validation 사용자 job autoCorrect 비활성)을 읽기 전용 전제로 명시. 엔진/플랫폼 소스 변경 없음.
- [x] 스코프/PMF 준수 — 변경 범위 app/translation-gateway/ 한정, Repair=문서 보정만(validation autoApply=false), supervised desktop 제약, 원본 비손상 불변식이 globalRules·항목 doneWhen에 반영됨.

## 2. 항목별 검증 상태 (실행 완료 · 2026-08-21)

| 항목 | 구현 | 검증 | 상태 |
|---|---:|---|---|
| 01 pilot-worker-job-api | 100% | `node --check` 4/4 · worker E2E(phase 전이·artifact·시크릿 게이트) | ✅ 완료 |
| 02 gateway-worker-client | 100% | createWorkerClient(submit/poll/fetchArtifacts/runToCompletion) + engines 배선 · 51/51 회귀 | ✅ 완료 |
| 03 qa-repair-phase-model | 95% | phaseHistory(translate→qa→repair)·SSE phase·qa/repairSummary write-through | ✅ 완료(QA 리포트 asset 분류는 후속) |
| 04 failure-isolation | 80% | 원본 바이트 불변·`result-<jobId>.json`·번역본 유지 검증 | 🟡 부분(아래) |
| 06 config-deploy-docs | 100% | config `pilotWorker`/`qa` · `.env.example` 2종 · `worker/README`(supervised·데이터정책) | ✅ 완료 |
| 05 e2e-upload-qa-repair-download | 100%(mock) | `pilot-e2e.test` 3/3 · `scripts/e2e-pilot` exit=0 · 실 COM은 게이트 | ✅ mock 완료 / 🔒 실 COM 게이트 |

**테스트 결과**: 타깃 회귀 + E2E `node --test --test-reporter tap` → **# tests 51 · # pass 51 · # fail 0**. worker 4파일 + gateway 5파일 `node --check` 통과. `PILOT_WORKER_URL` 미설정 시 기존 spawn/noop·non-ppt 경로 불변(폴백) 확인.

**04 잔여**(worker 레벨 핵심은 완료): (a) gateway `/jobs/:id/download` 실패 시 번역본+result 반환 미구현(현 409 유지 — worker 레벨 번역본·result 보존은 완료), (b) scratch 자동 삭제 미구현(`MAX_UPLOAD_BYTES`·`engineTimeoutMs`·job.json crash recovery는 완료), (c) `notifyComplete` payload `manualReview` 미반영(`degraded`는 반영). → 후속 세션.

## 3. 환경 게이트 (현 세션에서 검증 불가)

- **실 COM E2E**: doneWhen "실 PPTX 1건 업로드→QA→Repair→다운로드 성공"은 **Windows + PowerPoint(supervised desktop)** 필요. 현 개발 환경(Linux/VM, COM 미가용 — capabilities로 확인)에서는 재현 불가.
  - 대체: mock worker / `GATEWAY_RUNNER=noop` 경로로 업로드→phase→download→실패 격리까지 검증(0-dep, 항목 05).
  - 실 검증: Pilot 호스트에서 `RUN_PILOT_E2E=1` + `PILOT_WORKER_URL` 설정 후 `scripts/e2e-pilot.mjs`/`verify-engine.mjs`로 확정.
- **validation-pptx(:4010) 실연동**: QA 단계 실호출은 검증 서비스 기동 필요 → Pilot 호스트 게이트에서 함께 확인. 계획상 호출은 항상 `autoApply=false`(문서 QA·correction-plan 리포트, 소스코드 autoCorrect 미트리거).

## 4. Gate 연계 (`../../TODO.md`)

본 갭 완료는 TODO **Gate B(기술 검증)**의 전제(업로드→QA→Repair→다운로드 실 E2E)를 충족시키는 배선이다. Gate B의 정량 기준(실 PPTX 50건 처리, 치명 객체 손상 0, 95% 무수정 통과, 보정시간 70%↓, 실패 100% 리포트)은 Pilot 호스트에서 벤치마크 corpus로 별도 측정한다(범위 밖·후속).

## 5. 결론 / 다음 단계

- **stage 1~5 완료(option A · mock 경로)**: worker 서비스(`server.mjs`+`lib/{config,jobstore,runner}.mjs`) 신설 · gateway worker-client 어댑터(`lib/adapters/worker.mjs`) + `engines.mjs` 배선 · `dispatch.mjs` phase/요약 · config·`.env.example`·`worker/README` · mock E2E(`test/pilot-e2e.test.mjs`+`scripts/e2e-pilot.mjs`). **51/51 테스트 통과.**
- **회귀 안전 경로**: `PILOT_WORKER_URL` 미설정 시 기존 spawn/noop·non-ppt 경로 불변(폴백) — 검증됨.
- **실 COM E2E(환경 게이트)**: doneWhen "실 PPTX 1건 업로드→QA→Repair→다운로드"는 **Windows + PowerPoint(supervised desktop)** 필요 → 현 환경(Linux/VM) 불가. Pilot 호스트에서 `RUN_PILOT_E2E=1` + `PILOT_WORKER_URL` + `WORKER_RUNNER=com`로 확정.
- **후속(04 잔여)**: gateway download-on-failure · scratch 자동삭제 · `manualReview` payload. TODO **Gate B**(실 PPTX 50건 벤치마크)는 Pilot 호스트에서 별도 측정.
- **검증 실패/재설계 시**: master_plan(stage 1)으로 회귀해 남은 기준으로 파이프라인 재실행.

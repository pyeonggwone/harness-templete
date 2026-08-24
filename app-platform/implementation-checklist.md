# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `.plan/app-platform/plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
케이스: app-platform (#5) — validation-pptx 사용자 job의 source-code autoCorrect 비활성 + 실 worker job API 연결. 변경 범위 = `app/localization.md-platform/`.

## 전체 기준

- [x] `00-index.json`의 `globalRules`·`decisions`를 확인한다(PMF-FREEZE · source-code 수정 금지 · 회귀 없음).
- [x] 기존 사용자 변경 파일을 덮어쓰지 않도록 현재 파일 내용을 먼저 확인한다(`server.ts`/`validator.ts`/`types.ts`/`bridge.ts`/README/테스트).
- [x] 항목별 JSON 계획 파일(01~03)이 모두 존재하는지 확인한다.
- [x] 구현 순서(01→02→03)와 의존성(02←01, 03←01·02)을 확인한다.
- [x] 선행 #6(engine SoT=ppt-translate-v3) 참조만 사용하고 존재하지 않는 `ppt-translate-v4` 참조를 도입하지 않는다.

## 01 사용자/worker job source-code autoCorrect 비활성화(게이트)

계획 파일: `01-disable-source-autocorrect.json`

- [x] `validator.ts`의 현재 autoCorrect 트리거 지점(`if (request.autoCorrect && failedSlides > 0)`)을 확인한다.
- [x] 게이트를 `shouldRunSourceAutoCorrect()` 예측자(`process.env.ALLOW_SOURCE_AUTOCORRECT === 'true'`)로 추출해 추가한다.
- [x] 트리거 조건을 `shouldRunSourceAutoCorrect(request, failedSlides)`로 좁힌다(autoCorrect + 게이트 on + failedSlides>0).
- [x] 게이트 off + autoCorrect true일 때 `runCorrectionLoop` 미호출 + 사유 progress 로그를 남기고 QA 결과만 반환한다.
- [x] `server.ts` `/validate` catch 블록의 `writeThroughBridge(correction-summary.json)`를 동일 게이트로 감싼다(off면 소스 repo 미기록).
- [x] `README.md`에 사용자 job=autoCorrect 미전송·source-code 수정 없음 / `runCorrectionLoop`=dev·bridge 전용을 명시한다.
- [x] `.env.example`에 `ALLOW_SOURCE_AUTOCORRECT=`(기본 off) 주석을 추가한다.
- [x] doneWhen 확인: 게이트 off에서 autoCorrect:true여도 `runCorrectionLoop` 미호출(계약 테스트 통과). QA 결과만 반환.

## 02 실 worker job API 연결(inbound/http): 업로드→상태→QA→Repair

계획 파일: `02-worker-job-api.json`

- [x] `src/inbound/http/.gitkeep` 위치와 빈 어댑터 계층 현황을 확인한다.
- [x] `jobStore.ts`(인메모리, 멱등)를 작성한다: 상태 전이 queued→running→done|failed, 필드(jobId/status/createdAt/input/qa/repair/error).
- [x] job 실행기(`createJobStore`의 `execute`)가 `runValidation`(autoCorrect 미포함, `toValidateRequest`로 bridge 필드 제외)로 QA를 산출하도록 구현한다.
- [x] Repair 단계(문서 수준 hand-off): 실패 slide의 visionAnalyses/differences·suggestedFixArea를 repair plan으로 요약(`sourceCodeModified:false`, requiresRestart 없음)한다.
- [x] `jobRoutes.ts`(Fastify 플러그인)를 작성한다: `POST /jobs`(upload 참조→queued, autoCorrect 미전달), `GET /jobs/:id`(status+qa+repair, GW_STATUS_MAP 정렬).
- [x] `server.ts`에 `registerJobRoutes(app)`로 mount하고 기존 `/validate` 동기 경로를 유지한다.
- [x] `src/inbound/worker/.gitkeep`의 render-worker 위임 주석을 '#6/#7 후속'으로 갱신한다(신규 큐 미구현).
- [x] `README.md`에 worker job API 계약(POST /jobs, GET /jobs/:id)과 QA/Repair(문서 수준)를 문서화한다.
- [x] doneWhen 확인: queued→done 전이 + qa/repair 포함 + 전 경로 autoCorrect/bridge 미전달(계약 테스트 통과).

## 03 계약 테스트(contract tests)

계획 파일: `03-contract-tests.json`

- [x] `tests/unit/validation-pptx-contract.test.mjs`의 기존 7 시나리오를 확인한다.
- [x] (a) 게이트 테스트: `shouldRunSourceAutoCorrect` 예측자로 off/on·autoCorrect·failedSlides 조합을 검증(결정적, sharp 비의존)한다.
- [x] (b) worker job 테스트: `createJobStore({runValidationImpl})` 주입으로 queued→done + qa.overallStatus + repair 문서 수준(`sourceCodeModified:false`, requiresRestart 없음) + autoCorrect/bridge 미전달 + 멱등(결정적, sharp 비의존)을 추가한다.
- [x] 기존 correction 경로 시나리오(runCorrectionLoop 직접 호출)는 게이트 비의존이라 회귀 없이 유지된다.
- [~] doneWhen: `node --import tsx --test` 신규 2 + 기존 6 통과(8/9). 남은 1건은 기존 sharp/libvips 환경 결함(본 변경 무관, validation.md 참조).

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(01~03)의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]`로 변경한다(sharp 환경 결함 1건은 `- [~]`로 표기).
- [x] 실패 또는 미실행 검증 항목은 `validation.md`에 사유·진행률(%)을 작성한다.

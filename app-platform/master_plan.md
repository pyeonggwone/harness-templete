# master_plan.md — app-platform (#5): validation-pptx user job의 source-code autoCorrect 비활성 + 실 worker job API 연결

> 템플릿: `.plan/template/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/app-platform/` · JSON 산출물: `.plan/app-platform/plan/update/20260821-1/*.json`
> 인덱스: `.plan/_pipeline-index.md` (#5) · 소스: `app/localization.md-platform` · 현재% 78 · Wave 2 · 선행 #6(engine SoT)

## 0. 개요

- 요구(명시된 갭, `_pipeline-index.md` #5 · `../TODO.md` P2 통합):
  1. `validation-pptx`의 **사용자 job에서 source-code `autoCorrect`를 비활성화**한다 — 사용자 문서 실패를 근거로 제품 소스 코드를 자동 수정하는 Bridge 루프는 PMF 전 **동결**(`../TODO.md` "PMF 전 동결").
  2. `validation-pptx`를 **실 worker job API**(업로드 → 작업 상태 → QA → Repair)에 **연결**한다(TODO P2 통합).
- 확정된 결정(2026-08-21):
  1. **PMF-FREEZE 존중 · 명시된 갭만 보수 · 신규 기능 금지.** 변경 범위 = `app/localization.md-platform/`로 한정.
  2. source-code autoCorrect(=`runCorrectionLoop`)는 **삭제하지 않고 게이트**한다 — 동결은 삭제가 아니다(`../TODO.md`). dev/bridge 전용 명시적 플래그(`ALLOW_SOURCE_AUTOCORRECT`, 기본 off) 뒤로만 실행. 사용자/worker job 경로는 **강제 off**.
  3. 실 worker job API = 서비스의 빈 placeholder(`src/inbound/http`, `src/inbound/worker`)를 **최소 어댑터**로 실체화. 업로드(참조)→상태→QA→Repair를 job 라이프사이클로 노출하되, QA는 기존 `runValidation` 재사용, **Repair는 문서 수준 hand-off**(source-code 수정 아님)로 한정.
  4. worker job 상태 계약은 기존 gateway 계약(`web-lite/server.mjs` `GW_STATUS_MAP`: `queued|running|done|failed`)에 정렬한다(신규 상태 어휘 만들지 않음).
  5. 선행 #6(engine SoT=`ppt-translate-v3`)에 의존 — QA export 경로는 `ppt-translate-v3`(COM/`PPTX_EXPORT_COMMAND`)만 참조. 존재하지 않는 `ppt-translate-v4` 참조는 #6에서 정리(본 세션은 신규 참조 도입 금지).
  6. gateway↔worker E2E 다운로드와 render-worker COM 격리는 #7(translation-gateway)·후속 — 본 세션은 **platform 내부 wiring + gate + QA/Repair hand-off**로 한정.

### globalRules
- **PMF-FREEZE 존중** — 지정 갭 외 신규 기능 금지(근거: `../TODO.md` "PMF 전 동결" · "사용자 문서 실패를 근거로 제품 소스 코드를 자동 수정하는 Bridge 루프" 동결).
- **source-code 수정 금지(사용자/worker job)** — 사용자 문서 QA 실패가 제품 소스 코드(`uni-json-format` repo)를 수정하게 두지 않는다. Bridge file-write / LLM 소스 재작성은 사용자 경로에서 발생 불가.
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인(`server.ts`/`validator.ts`/`types.ts`/`bridge.ts`/README/테스트).
- **회귀 없음** — 기존 `POST /validate` 동기 계약과 기존 7개 contract 시나리오는 유지.
- **보안** — 시크릿은 비추적 `.env`/Key Vault. 실패 시 토큰/시크릿 미노출. 업로드 크기/timeout 방어는 기존 상한 재사용.
- **변경 범위** — `app/localization.md-platform/` + 본 인덱스의 크로스레퍼런스(#6 engine SoT는 참조만, #7 gateway는 후속).

### 현재 상태 (Discovery)
- **엔트리**: `services/validation-pptx/src/server.ts` — Fastify, port `4010`. `GET /health`·`GET /`·`POST /validate`. `/validate`는 `runValidation(body, progress)` 호출. catch 블록에서 `body?.autoCorrect`면 `writeThroughBridge(correction-summary.json)`로 Bridge 기록(= 사용자 경로에서 소스 repo 접근 가능).
- **QA 코어**: `services/validation-pptx/src/validator.ts` `runValidation` — text/objects layer export→compare→vision. 라인 `if (request.autoCorrect && failedSlides > 0) { result.correction = await runCorrectionLoop(...) }` = **source-code autoCorrect 트리거 지점**.
- **source-code 루프**: `services/validation-pptx/src/correction.ts` `runCorrectionLoop` — `bridge.ts`의 `writeThroughBridge`(mutation.file-write)·`askBridgeLlm`(complete-file rewrite)로 `targetRepo`(기본 `C:/Users/v-kimpy/test/uni-json-format`)의 소스 파일을 수정. `requiresRestart: ['services/translation','services/validation-pptx']`.
- **호출자**: 현재 **사용자 job이 validation-pptx를 호출하지 않는다.** `autoCorrect`/`autoApply`는 README 예시와 `tests/unit/validation-pptx-contract.test.mjs`에서만 set. 실 worker path = `apps/web-lite/server.mjs`(BFF, 3001) → gateway `TRANSLATION_URL`(4001, `app/translation-gateway` #7). gateway job 상태 = `queued|running|done|failed|unavailable`(`GW_STATUS_MAP`).
- **빈 placeholder(어댑터 계층)**: `src/inbound/http/.gitkeep`("validation-pptx inbound 라우트"), `src/inbound/worker/.gitkeep`("큐/이벤트 consumer(멱등). validation-pptx → render-worker로 작업 위임"), `services/render-worker/src/.gitkeep`("IJobQueue consumer, 멱등. PowerPoint 강결합 해소") — 전부 미구현.
- **엔진**: `services/validation-pptx/src/exporter.ts` — `PPTX_EXPORT_COMMAND` 또는 win32 기본 PowerPoint COM exporter(=`ppt-translate-v3` SoT, #6). 디렉터리 입력이면 export 없이 이미지 정규화(테스트 경로).
- **테스트**: `tests/unit/validation-pptx-contract.test.mjs` — 7 시나리오(layer 실패 기록 / Bridge preflight 실패 → ERROR·manualReviewRequired / preflight auth 401 / Bridge LLM job 큐잉 / vision fallback 결정성 / correction plan 우선순위 / dynamic bridge task artifacts).

---

## 1. 항목 1 — 사용자/worker job에서 source-code autoCorrect 비활성화(게이트)
### 1.1 목표
사용자 문서 QA 경로에서 제품 소스 코드를 자동 수정하는 Bridge 루프(`runCorrectionLoop`)가 **절대 실행되지 않도록** 게이트한다. 루프는 삭제하지 않고(동결≠삭제) dev/bridge 전용 명시 플래그 뒤로만 남긴다.
### 1.2 상세 구현
1. `services/validation-pptx/src/validator.ts`: source-code autoCorrect 허용 여부를 단일 게이트로 계산 — `const sourceAutoCorrectAllowed = process.env.ALLOW_SOURCE_AUTOCORRECT === 'true'`. 트리거 조건을 `if (request.autoCorrect && sourceAutoCorrectAllowed && failedSlides > 0)`로 좁힌다. `request.autoCorrect`가 true지만 게이트 off면 `runCorrectionLoop`를 호출하지 않고, `progress`에 "source autoCorrect disabled (user job): PMF-FREEZE" 사유를 남기고 QA 결과만 반환한다.
2. `services/validation-pptx/src/server.ts`: `/validate` catch 블록의 `if (body?.autoCorrect) { writeThroughBridge(...) }`도 동일 게이트로 감싼다 — 게이트 off면 사용자 경로에서 소스 repo에 Bridge 기록을 하지 않는다(에러 응답만 반환, 토큰 미노출).
3. `services/validation-pptx/src/types.ts`: `ValidateRequest`에 사용자/worker job 구분용 선택 필드 최소 추가 없이(신규 표면 최소), 게이트는 환경 기준으로 결정. (worker 어댑터(항목 2)는 항상 `autoCorrect`를 보내지 않음 → 이중 안전.)
4. `services/validation-pptx/README.md`: "사용자 job = autoCorrect 미전송·source-code 수정 없음. `runCorrectionLoop`(source autoCorrect)는 `ALLOW_SOURCE_AUTOCORRECT=true` dev/bridge 컨텍스트 전용" 명시. `.env.example`에 `ALLOW_SOURCE_AUTOCORRECT=` 주석 추가.
### 1.3 doneWhen
- `ALLOW_SOURCE_AUTOCORRECT`가 off(기본)면 `autoCorrect: true` 요청도 `runCorrectionLoop` 미호출 · Bridge file-write 0건 · QA 결과만 반환.
- 게이트 on(dev)에서만 기존 correction 동작(회귀 없음). 기존 7개 contract 시나리오 통과.

## 2. 항목 2 — 실 worker job API 연결(inbound/http): 업로드 → 작업 상태 → QA → Repair
### 2.1 목표
빈 placeholder(`src/inbound/http`)를 최소 worker job 어댑터로 실체화하여 validation-pptx를 실 job 라이프사이클(업로드 참조 → 상태 → QA → Repair)에 연결한다. QA는 기존 `runValidation`(autoCorrect 미전송) 재사용, Repair는 **문서 수준 hand-off**로 한정.
### 2.2 상세 구현
1. `services/validation-pptx/src/inbound/http/jobRoutes.ts`(신규): Fastify 플러그인.
   - `POST /jobs` — body = upload 참조(`jobId?`, `originalPptx|originalSlidesDir|originalTextSlidesDir…`, `translatedPptx|…`, `threshold?`, `analyzeWithVision?`). job 레코드 생성 후 `{ ok, jobId, status: 'queued' }` 반환. **`autoCorrect`는 절대 전달하지 않는다**(source-code 수정 불가).
   - `GET /jobs/:id` — `{ ok, data: { jobId, status, qa?, repair? } }`. status ∈ `queued|running|done|failed`(gateway `GW_STATUS_MAP` 정렬).
2. `services/validation-pptx/src/inbound/http/jobStore.ts`(신규): 인메모리 job store(멱등 — 동일 `jobId` 재생성은 기존 레코드 반환). 상태 전이 `queued → running → done|failed`. 최소 필드(생성시각, 입력 참조, qa, repair, error). 크래시/timeout 방어는 기존 export/validate timeout 재사용.
3. QA 단계: job 실행 시 `runValidation(request, progress)` 호출(**autoCorrect 미포함**) → `qa = { overallStatus, totalSlides, passedSlides, failedSlides, layers, visionAnalyses }`.
4. Repair 단계(문서 수준 hand-off): QA 결과에서 실패 slide의 `visionAnalyses[].differences`(overflow/clipping/missing/overflow 등)와 `suggestedFixArea`를 **repair plan**으로 요약해 `repair = { status: 'PLAN_READY'|'PASS'|'MANUAL_REVIEW', manualReviewRequired, items[] }` 반환. **source-code 미수정 · requiresRestart 없음.** (실 문서 자동 보정 엔진은 P2 별도 — 본 세션 범위 밖.)
5. `services/validation-pptx/src/server.ts`: `app.register(jobRoutes)`로 mount(기존 `/validate` 동기 경로 유지). `src/inbound/worker/.gitkeep`는 유지하고 "render-worker 위임은 #6/#7 후속" 주석만 갱신(큐 consumer 신규 구현은 범위 밖).
### 2.3 doneWhen
- `POST /jobs` → `GET /jobs/:id` 폴링으로 `queued→running→done` 관찰, `done`에서 `qa`(overallStatus/layers/visionAnalyses) + `repair`(문서 수준 plan) 포함.
- 전 경로에서 `autoCorrect` 미전송 · Bridge file-write 0건 · source-code 미수정.
- 상태 어휘가 gateway 계약과 정렬(`queued|running|done|failed`).

## 3. 항목 3 — 계약 테스트(contract tests)
### 3.1 목표
doneWhen을 계약 테스트로 잠근다 — 사용자/worker 경로가 source-code autoCorrect를 트리거하지 않음 + job 라이프사이클(업로드→상태→QA→Repair) 검증.
### 3.2 상세 구현
1. `tests/unit/validation-pptx-contract.test.mjs` 확장:
   - (a) 게이트: `ALLOW_SOURCE_AUTOCORRECT` off에서 `runValidation({ autoCorrect: true, … 실패 slide })` → `result.correction` 미생성(undefined) · Bridge 엔드포인트 호출 0건. (mock Bridge 서버로 요청 수 0 확인.)
   - (b) worker job: `jobStore`/`jobRoutes`(또는 export된 job 실행기)로 `POST /jobs` → `GET /jobs/:id`가 `queued→…→done` 전이 · `qa.overallStatus` 존재 · `repair`가 문서 수준(source-code 파일 미변경, `requiresRestart` 없음) · 전 과정에서 Bridge file-write 0건.
2. 기존 7 시나리오는 그대로 유지(게이트 on 조건으로 실행되던 것은 테스트 내 `ALLOW_SOURCE_AUTOCORRECT=true` 세팅 또는 `runCorrectionLoop` 직접 호출로 회귀 보존).
### 3.3 doneWhen
- `node --test tests/unit/validation-pptx-contract.test.mjs`(또는 워크스페이스 test 러너) 전체 통과. 신규 (a)(b) 시나리오 green, 기존 7 시나리오 회귀 없음.

---

## 실행 순서 · 의존성
- 순서: **1(게이트) → 2(worker 연결) → 3(테스트)**. 항목 2는 항목 1 게이트 위에서만 안전(worker 경로가 autoCorrect 미전송 + 게이트 이중 안전).
- 선행(외부): #6 engine SoT(`ppt-translate-v3`) — QA export 경로 참조. 본 세션은 신규 엔진 참조 도입 없음.
- 후속(외부): #7 translation-gateway가 본 worker job API를 gateway 업로드→다운로드 E2E에 연결(임계경로). render-worker COM 격리도 후속.
- 파이프라인: 본 master_plan 확정 → `2_json`(항목별 `plan/update/20260821-1/0N-*.json`) → `3_checklist` → `4_excute` → `5_validation`.

## 위험 / 확인 필요
- **PMF-FREEZE 경계**: "Repair"를 실 문서 자동 보정 엔진으로 확대하지 않는다 — 본 세션은 QA 결과 → 문서 수준 repair plan hand-off로 한정(신규 기능 금지). 실 보정 엔진은 P2(별도 게이트) 이후.
- **게이트 기본값**: `ALLOW_SOURCE_AUTOCORRECT` 기본 off. dev/bridge에서만 on. 프로덕션/사용자 배포에서 on 금지(문서 명시).
- **회귀**: 기존 `POST /validate` 동기 계약·7개 contract 시나리오 유지 필수. job 어댑터는 `/validate`와 공존(중복 로직 아닌 `runValidation` 재사용).
- **worker 실행 모델**: 인메모리 job store는 단일 프로세스 최소 구현(멱등). 영속 큐/render-worker 위임은 #7·후속 — 본 세션에서 신규 인프라 만들지 않는다.

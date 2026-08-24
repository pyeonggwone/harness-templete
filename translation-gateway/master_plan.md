# master_plan.md — translation-gateway stub → Windows Pilot worker job API 연결 (업로드→QA→Repair→다운로드 E2E)

> 템플릿: `.plan/translation-gateway/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/translation-gateway/` · JSON 산출물: `.plan/translation-gateway/plan/update/20260821-1/*.json`
> 인덱스: `.plan/_pipeline-index.md` #7 (임계경로, Wave 3, 선행 6·5) · 갭 근거: `../../TODO.md` P2(통합)

## 0. 개요

- 요구(명시된 갭 #7): `app/translation-gateway`는 현재 **stub**(PPT 경로가 `--no-validate-pptx`로 번역만 수행, QA·Repair 없음)이다. 이를 **실 Windows Pilot worker job API**에 연결하고, **업로드 → job 상태 → QA → Repair → 다운로드** E2E를 배선한다.
- 제품 정의(`../../TODO.md` §0): 범용 번역 SaaS가 아니라 **영문 PPTX → 한국어 번역 후 레이아웃 깨짐을 찾아 고치는 PPTX QA·Repair 제품**. 경쟁 포인트는 번역 모델이 아니라 **번역 후 수동 DTP 시간 절감**.
- 확정된 결정(2026-08-21):
  1. **실행 구조 = supervised desktop worker**(TODO P0). PowerPoint COM(ppt-translate-v3)은 **사용자가 로그인한 Windows 데스크톱**에서만 구동한다. **unattended Windows Service / 공개 멀티테넌트 SaaS worker 금지**. COM Pilot과 운영 아키텍처는 별도 단계로 관리.
  2. **변경 범위 = `app/translation-gateway/` 로 한정.** worker 서비스도 `app/translation-gateway/worker/` 하위에 둔다(엔진·플랫폼 소스 수정 금지 — 선행 6·5에서 완료). gateway↔worker는 **HTTP job API 계약**으로만 결합.
  3. **stub 대체 방식 = 어댑터 + 폴백.** gateway가 worker에 잡을 위임하는 `worker` executor를 추가하되, `PILOT_WORKER_URL` 미설정 시 기존 in-process spawn/noop 경로를 **그대로 유지**(회귀 없음, 안전 경로).
  4. **Repair 경계(PMF-FREEZE 준수).** Repair = **사용자 PPTX의 문서 레이아웃 보정**(엔진 autofit/폰트 축소/줄바꿈/안전영역 이동)만 수행 = 제품 코어. **소스 코드 자동 수정 Bridge 루프는 동결**이므로 validation은 항상 `autoApply=false`(QA + correction-plan 리포트 전용)로만 호출한다.
  5. **원본 비손상 = 하드 요구.** 업로드 원본은 절대 in-place 변경하지 않고, 보정 산출물은 **별도 파일**로 만든다. QA/Repair 실패 시 번역 산출물(_KR.pptx)을 손상시키지 않고 **별도 결과·리포트 파일**을 남긴다.

### globalRules
- **PMF-FREEZE 존중**(근거 `../../TODO.md`): 지정 갭(#7) 외 신규 기능 금지. PDF/EPUB/DOCX 확장·로그인·결제·다중 provider는 이 세션 범위 밖.
- **변경 범위 = `app/translation-gateway/` 만.** 엔진(`localization.md-engine`)·플랫폼(`localization.md-platform`) 소스는 읽기 참조만(계약 고정). worker 신규 코드는 `app/translation-gateway/worker/`.
- **supervised desktop 제약**: worker는 localhost 바인드 + 공유 시크릿 헤더(`x-pilot-secret`) 기본, 무인 서비스/공개 노출 금지. COM 미가용 호스트(Linux VM 등)는 `unavailable` 사유 반환(기존 capabilities 게이팅 재사용).
- **Repair = 문서 보정만.** validation-pptx 호출은 `autoApply=false` 고정. 소스코드 autoCorrect(Bridge executeBridgeTasks) 절대 트리거 금지(동결 + 항목 5에서 사용자 job 비활성).
- **원본 비손상**: 업로드 bytes는 read-only. 산출물은 `output/` 하위 별도 파일. 실패 시에도 번역본 유지 + 별도 결과 파일. OOXML 무결성 게이트(PK 시그니처 + `[Content_Types].xml`)를 QA/Repair 산출물에도 적용.
- **0-dep 유지**: gateway·worker 모두 vanilla node(외부 의존 0). 기존 컨벤션(`json()`/`cors()`/`x-user-id`) 준수.
- **기존 사용자 파일 덮어쓰기 금지**: 구현 전 현재 내용 확인. 시크릿은 비추적 `.env`/Key Vault.
- **데이터 정책**: 사용자 문서·번역문을 모델 학습에 사용하지 않는다(명문화 — TODO P2).

### 현재 상태 (Discovery)
- **gateway(:4001)** — 이미 job API·생명주기 보유. `server.mjs`: `POST /translate-job`(업로드), `GET /jobs/:id`(상태), `/jobs/:id/events`(SSE), `/jobs/:id/viewer`, `/jobs/:id/download`. `x-user-id`(web-lite 세션검증 후 주입) 소유권 검증. `OPTIONS`/CORS.
- **엔진 실행** — `lib/engines.mjs`: `buildCommand`의 `mode==='com'` 분기가 `uv run ... ppt_translate.py run <src> --no-validate-pptx --no-move-done`를 spawn(**= stub: 번역만, QA off**). `spawnExecutor`(실 spawn)·`noopExecutor`(합성 산출물)·`createEngineRunner`(GATEWAY_RUNNER=noop 스위치).
- **오케스트레이션** — `lib/dispatch.mjs`: `createDispatcher`·`runAsync`·`setStatus`(queued/running/done/failed/unavailable/needs_decrypt). per-user inflight 슬롯(F6). `notifyComplete`→`postComplete`(`PLATFORM_CALLBACK_URL/internal/jobs/:id/complete`, `x-internal-secret`). OOXML 무결성 게이트 `ooxmlDegraded`(PK + `[Content_Types].xml`).
- **인프라 포트** — `lib/config.mjs`(env→config), `lib/routing.mjs`(ppt/pptx→`ppt-translate-v3`, kind=`ppt`), `lib/store/`(postgres/memory durable), `lib/queue/`(memory/redis), `lib/workspace.mjs`(사용자 격리·job dir), `lib/audit.mjs`, `lib/openability.mjs`(암호화 감지→needs_decrypt).
- **엔진 SoT(선행 6, 읽기 참조)** — `ppt-translate-v3`(COM/pywin32): CLI `run <in.pptx>`, 플래그 `--validation-url http://127.0.0.1:4010/validate`·`--validation-threshold`·`--validation-vision`·`--validation-bridge-handoff`. QA=validation-pptx POST, Repair 일부=`verify_and_fix`(잔여 영문 재번역). 산출물 `{stem}_KR.pptx`·`segments.json`·`translated.json`·`verification.json`·`validation-pptx-result.json`. **HTTP 서버 없음(CLI, spawn 전용).** 비-COM 대체 `ppt-translate-v3-oxml`(python-pptx): `python -m ppt_translate_oxml run`, `layout_qa.annotate_pptx_segments`(needsReview/overflow), `layout_adapt.adapt_entries`(폰트 축소/word_wrap/autofit), 산출물 `{stem}_KR.pptx`+`uni-json-pptx.json`.
- **플랫폼 QA(선행 5, 읽기 참조)** — `services/validation-pptx`(:4010) `POST /validate`. `ValidateRequest{jobId, originalPptx/translatedPptx, threshold=0.95, analyzeWithVision, autoCorrect, autoApply, ...}`. `runCorrectionLoop`/`generateBridgeTasks`/`executeBridgeTasks`. **읽기 전용 서비스(콜백 리스너 없음).**
- **미존재** — **Windows Pilot worker(job API)는 없음**(신규 생성 필요). 플랫폼 측 `/internal/jobs/:id/complete` 핸들러도 미확인(gateway는 이미 POST 발신).
- **검증 자산** — `test/`: `dispatch`·`dispatch-callback`·`engines`·`gateway-contract`·`parallel-dispatch`·`store`·`workspace` 등. `scripts/`: `e2e-queue.mjs`(noop 다중유저 공정성)·`verify-engine.mjs`(실 엔진 ZIP 무결성). `npm test`=`node --test test/*.test.mjs`.

---

## 1. 항목 1 — Windows Pilot worker job API (supervised desktop worker)
### 1.1 목표
COM(ppt-translate-v3)을 구동하는 **최소 0-dep Node HTTP worker**를 `app/translation-gateway/worker/`에 신설한다. gateway가 위임할 수 있는 실 job API(제출·상태·아티팩트)를 제공하고, 내부적으로 **번역 → QA(validation) → 문서 Repair**를 순차 실행해 보정 PPTX + 슬라이드별 QA 리포트를 산출한다.
### 1.2 상세 구현
1. `worker/server.mjs`(vanilla node http, 기본 localhost:4020): 엔드포인트
   - `POST /jobs` — 원본 PPTX(멀티파트 또는 raw bytes) + 옵션(`sourceLang`/`targetLang`/`threshold`) 수신 → `jobId` 발급 → job dir 저장 → 비동기 실행 시작 → `202 {jobId,status}`.
   - `GET /jobs/:id` — `{status, phase, message, logs(tail), outputs[]}` 반환(phase = translate|qa|repair).
   - `GET /jobs/:id/artifact/:name` — 산출물 스트림 다운로드(보정 PPTX·QA 리포트·번역본). 소유권/경로 트래버설 방지.
   - `GET /health` — `{ok, service:'pilot-worker', com:<available|reason>, ppt:<mode>}` (capabilities 재사용).
2. `worker/lib/runner.mjs`: ppt-translate-v3를 **validation 활성**으로 spawn — `uv run --python 3.12 ppt_translate.py run <src> --validation-url http://127.0.0.1:4010/validate --validation-threshold <t> --no-move-done`(QA on). 산출물(`{stem}_KR.pptx`·`validation-pptx-result.json`·`verification.json`)을 job `output/`으로 수집. COM 미가용 시 `unavailable` 반환. (gateway `engines.mjs`의 커맨드 빌드 패턴 재사용.)
3. **supervised 제약**: 기본 `127.0.0.1` 바인드 + `x-pilot-secret`(공유 시크릿) 필수 헤더. 무인 서비스/공개 바인드는 opt-in env로만 허용하되 문서에 비권장 명시. 사용자 로그인 세션에서만 실행.
4. **durable 최소화**: job 메타는 worker 로컬 파일(job dir `job.json`)로 crash recovery 가능하게 유지(기존 gateway store 컨벤션 참고, 0-dep). 상한/타임아웃/임시정리는 항목 4와 공유.
### 1.3 doneWhen
- `POST /jobs`(PPTX) → `GET /jobs/:id`가 translate→qa→repair→done 전이 노출, `GET /jobs/:id/artifact/<보정본>` 다운로드 가능. COM 미가용 호스트에서는 `unavailable` 사유 반환. `node --check worker/**`, 공유 시크릿 없는 요청 401/403.

## 2. 항목 2 — gateway worker-client executor (stub → worker 연결)
### 2.1 목표
gateway가 PPT 잡을 in-process spawn 대신 **Pilot worker job API로 위임**하도록 `worker` executor/adapter를 추가한다. 미설정 환경은 기존 경로를 그대로 유지(폴백).
### 2.2 상세 구현
1. `lib/adapters/worker.mjs`(신규): `createWorkerClient({baseUrl, secret})` — `submit(bytes,filename,opts)`·`poll(jobId)`·`streamLogs(jobId,onLog)`·`fetchArtifacts(jobId,outputDir)`. 0-dep(fetch/http). 실패·타임아웃 매핑(fail3/fail6 컨벤션).
2. `lib/engines.mjs` `createEngineRunner`: `kind==='ppt'` 이고 `config.pilotWorkerUrl` 설정 시 **worker executor** 선택 — worker에 제출 → 상태 폴링/로그 스트림을 `onLog`로 중계 → 완료 시 아티팩트를 job `output/`로 내려받아 기존 `workspace.listOutputs` 계약에 합류. 미설정 시 기존 spawn/noop 분기 **불변**.
3. gateway `dispatch.runAsync`는 runner 결과 계약(`{status, outputs, uniJsonPath}`)을 그대로 사용 — worker 경로도 동일 계약을 채워 `setStatus('done')`·`notifyComplete`가 무변경 동작.
4. 소유권/보안: worker 호출에 `x-pilot-secret` 주입(env). worker URL·시크릿은 비추적 `.env`.
### 2.3 doneWhen
- `PILOT_WORKER_URL` 설정 시 PPT 업로드가 worker로 위임되어 job `output/`에 보정본·리포트가 수집되고 `/jobs/:id/download`로 내려받힌다. 미설정 시 기존 spawn/noop 경로 회귀 없음. `node --check lib/adapters/worker.mjs`.

## 3. 항목 3 — QA→Repair 단계 모델(job 상태·SSE)
### 3.1 목표
"업로드 → job 상태 → QA → Repair → 다운로드"가 **관측 가능한 단계**로 드러나도록 job 상태/이벤트 모델을 확장한다.
### 3.2 상세 구현
1. `lib/dispatch.mjs`: running 하위 **phase**(`translate`→`qa`→`repair`) 개념 추가. `setStatus`/`emit` 프레임에 `phase`·단계별 message 포함(터미널 status 집합은 불변: done/failed/unavailable/needs_decrypt).
2. worker(항목 1)·client(항목 2)가 보고하는 단계 신호를 gateway job phase로 매핑. SSE `/jobs/:id/events` 프레임에 `phase` 필드 추가(web-lite 진행표시용). 기존 `logs`/`filename` 필드 유지.
3. QA 단계 = validation 결과(pass/fail 슬라이드 수·score) 요약을 로그·리포트에 기록. Repair 단계 = 적용된 보정(폰트 축소/wrap/이동) 요약. 둘 다 job에 `qaSummary`/`repairSummary` 메타로 patch(write-through).
4. `viewer`/download가 QA 리포트를 asset으로 노출(`classifyAsset`에 `report` 이미 존재 — 리포트 파일명 규칙 정합).
### 3.3 doneWhen
- 단일 PPTX 잡의 `/jobs/:id`·SSE가 translate→qa→repair→done phase를 순서대로 노출하고, QA/Repair 요약이 job 메타·리포트에 남는다. 기존 non-ppt(pdf/epub) 잡은 phase 없이 기존과 동일 동작.

## 4. 항목 4 — 실패 격리 · 원본 비손상 · 별도 결과 파일 (+ ops 하드닝)
### 4.1 목표
어떤 실패에서도 **업로드 원본·번역본을 손상시키지 않고**, 결과를 **별도 파일**로 남긴다. TODO P2의 임시정리·크기제한·타임아웃·crash recovery를 충족.
### 4.2 상세 구현
1. **비손상 불변식**: 업로드 bytes는 `input/`에 read-only 보관, 모든 산출은 `output/` 하위 **새 파일**. Repair는 번역본(`_KR.pptx`) 사본에만 적용 → 보정본은 별도명(`{stem}_KR_repaired.pptx`). 원본/번역본 파일은 in-place 수정 금지(테스트로 바이트 불변 검증).
2. **실패 시 별도 결과 파일**: QA/Repair 실패 또는 무결성 게이트(`ooxmlDegraded`) 탈락 시 job을 `failed`로 두되 번역본은 유지하고, `output/result-<jobId>.json`(사유·미보정 슬라이드·수동검토 목록)을 남긴다. `notifyComplete` payload에 `degraded`/`manualReview` 반영.
3. **다운로드 선택**: `/jobs/:id/download`는 QA pass 시 보정본, 실패 시 **번역본 + result 리포트**를 반환(원본 절대 미제공/미변경). 409/NOT_READY 컨벤션 유지.
4. **ops 하드닝**: 임시 작업물(scratch) job 종료 시 자동 삭제(성공/실패 공통, 원본·산출물 제외). `MAX_UPLOAD_BYTES`·`engineTimeoutMs` 재사용 + worker 측 동일 상한. crash recovery = durable store(gateway) + worker job.json 재개.
### 4.3 doneWhen
- 강제 실패(무결성 탈락/타임아웃) 주입 시 원본·번역본 바이트 불변, `output/result-*.json` 생성, download가 번역본+리포트 반환. scratch 정리 확인. 단위 테스트로 비손상·별도파일 검증.

## 5. 항목 5 — E2E 배선·검증 (업로드→상태→QA→Repair→다운로드)
### 5.1 목표
전 구간 E2E를 **mock worker**로 재현하는 스크립트·테스트를 추가하고, 실 COM 경로는 Windows Pilot 호스트용 게이트 검증으로 분리한다.
### 5.2 상세 구현
1. `scripts/e2e-pilot.mjs`(신규): mock worker(또는 `GATEWAY_RUNNER=noop`+worker stub)로 업로드 → `/jobs/:id`·SSE phase(translate/qa/repair) 확인 → `/jobs/:id/download`로 보정본 수신, 크기>0·OOXML 무결성(PK+Content_Types) 검증. 실패 케이스: 무결성 탈락 주입 시 원본 불변 + result 리포트 확인.
2. `test/gateway-contract.test.mjs` 확장 또는 `test/pilot-e2e.test.mjs`(신규): worker executor 주입(mock)으로 phase 전이·download·실패 격리를 `node --test`로 검증(0-dep, 실 COM/docker 불필요).
3. **실 COM 게이트**: `RUN_PILOT_E2E=1` + `PILOT_WORKER_URL` 설정 시 실 worker(ppt-translate-v3 COM)로 `verify-engine.mjs` 유사 회귀 — **Windows + PowerPoint 호스트에서만** 실행(이 환경 불가, 문서화). doneWhen 근거(실 PPTX 1건)는 이 게이트에서 확정.
### 5.3 doneWhen
- mock E2E(`node scripts/e2e-pilot.mjs` + `node --test`)가 translate→qa→repair→download 성공 및 실패 격리를 통과. 실 COM E2E는 Windows Pilot 호스트에서 `RUN_PILOT_E2E=1`로 재현(환경 게이트).

## 6. 항목 6 — config · env · deploy · docs (0-dep, supervised)
### 6.1 목표
worker 연결에 필요한 설정/배포/문서를 gateway 컨벤션대로 추가한다(신규 기능 아님 — 배선 지원).
### 6.2 상세 구현
1. `lib/config.mjs`: `pilotWorkerUrl`(`PILOT_WORKER_URL`), `pilotWorkerSecret`(`PILOT_WORKER_SECRET`), `qaThreshold`(`QA_THRESHOLD`, 기본 0.95), `qaValidationUrl`(`QA_VALIDATION_URL`, 기본 `http://127.0.0.1:4010/validate`) 추가. 미설정 시 기존 동작 불변.
2. `.env.example` + `worker/.env.example`: 위 키 + supervised 제약 주석(무인/공개 노출 비권장) 추가.
3. `deploy/`: worker를 supervised desktop에 설치·기동하는 안내(`worker/README.md` 또는 `deploy/README.md` 보강) — 사용자 로그인 세션 스케줄드 태스크/수동 기동, COM/PowerPoint 선결. **무인 서비스 등록 금지** 명시(TODO P0 근거·Microsoft 비지원 링크).
4. **데이터 정책 명문화**: gateway/worker README에 "사용자 문서·번역문 모델 학습 미사용" 정책 1절 추가(TODO P2).
### 6.3 doneWhen
- 신규 env 키가 config에 반영되고 미설정 시 회귀 없음. `.env.example`/README에 supervised 제약·데이터 정책 명시. `node --check lib/config.mjs`.

---

## 실행 순서 · 의존성
- 순서: **1(worker API 계약) → 2(gateway client) → 3(phase 모델) → 4(실패격리) → 6(config/deploy/docs) → 5(E2E 검증)**.
- 병렬: 1↔2는 API 계약 확정 후 병행 가능. 3·4는 dispatch에 함께 수렴(충돌 주의 — 순차 권장). 6은 소규모·선행 참조라 조기 진행 가능.
- 선행(인덱스 #7): **6 app-engine**(SoT=ppt-translate-v3 단일화) · **5 app-platform**(validation-pptx 사용자 job의 source-code autoCorrect 비활성). 본 세션은 이 두 계약을 **읽기 고정**으로 전제.
- 파이프라인: 본 master_plan 확정 → 2_json(`plan/update/20260821-1/00-index.json`+`01..06`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- **실 COM E2E 환경 제약**: doneWhen "실 PPTX 1건 업로드→QA→Repair→다운로드"는 **Windows + PowerPoint(supervised desktop)** 필요. 현 개발 환경(Linux/VM, COM 미가용)에서는 mock/noop E2E까지만 검증 가능 — 실 E2E는 Pilot 호스트 게이트(`RUN_PILOT_E2E=1`)로 분리.
- **Repair 경계 오용 위험**: validation `autoApply=true`(Bridge 소스코드 자동수정)는 **동결 항목**. 반드시 `autoApply=false`(문서 보정 + correction-plan 리포트)만 호출. 항목 5(app-platform)의 "사용자 job autoCorrect 비활성"과 정합.
- **원본 비손상 회귀**: 기존 spawn/noop 경로·non-ppt 잡은 불변 유지 필수(폴백 안전 경로). worker 경로 추가가 기존 계약을 깨지 않도록 어댑터 경계 고정.
- **supervised 제약 준수**: worker 공개 바인드/무인 서비스 금지(TODO P0). 시크릿 헤더·localhost 기본.
- **PMF-FREEZE**: PDF/EPUB/DOCX·로그인·결제·조직 확장은 범위 밖. 본 갭은 PPTX QA·Repair 임계경로에 한정.

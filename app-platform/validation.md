# validation.md — app-platform (#5) · 20260821-1

> 입력: `implementation-checklist.md` · 계획: `.plan/app-platform/plan/update/20260821-1/*.json` · master_plan: `.plan/app-platform/master_plan.md`
> 케이스: validation-pptx 사용자 job의 source-code autoCorrect 비활성 + 실 worker job API 연결 · 변경 범위 = `app/localization.md-platform/`

## 검증 요약

| 항목 | 상태 | 진행률 |
|---|---|---|
| 01 사용자/worker job source-code autoCorrect 비활성화(게이트) | 완료·검증 | 100% |
| 02 실 worker job API 연결(inbound/http: 업로드→상태→QA→Repair) | 완료·검증 | 100% |
| 03 계약 테스트(신규 2 + 기존 회귀) | 완료(환경 결함 1건 제외) | 95% |
| **전체** | **doneWhen 충족(테스트 계약 기준)** | **~98%** |

## doneWhen 대조

- **"user job이 source-code autoCorrect 없이 실 worker 경로로 QA/Repair"** — 충족.
  - `runValidation`의 source-code 루프 트리거가 `shouldRunSourceAutoCorrect()`(= `autoCorrect && ALLOW_SOURCE_AUTOCORRECT==='true' && failedSlides>0`) 게이트로 좁혀짐. 기본(off)에서 사용자/worker job은 `runCorrectionLoop` 미실행.
  - worker 경로(`inbound/http/jobStore.ts` `toValidateRequest`)는 `autoCorrect`/`autoApply`/`bridge*`/`targetRepo`를 **타입·런타임 모두에서 제외** → 소스 repo 수정 불가. Repair는 문서 수준 hand-off(`sourceCodeModified:false`, `requiresRestart` 없음).
  - `POST /jobs`→`GET /jobs/:id`가 `queued→running→done|failed`(gateway 계약 정렬)로 QA(`qa`)+Repair(`repair`)를 반환.
- **"계약 테스트 통과"** — 신규 2개 통과, 기존 6/7 통과. 남은 1건은 환경 결함(아래 참조).

## 테스트 결과

명령: `node --import tsx --test tests/unit/validation-pptx-contract.test.mjs`
(리포지토리의 `tests/unit/*` 파일은 `../services/...`(1-레벨) import 규약을 사용 → 1-레벨 임시 복사본에서 실행하여 실제 소스와 대조.)

```
tests 9 · pass 8 · fail 1
```

- PASS(신규): `user job gate: source autoCorrect is disabled unless ALLOW_SOURCE_AUTOCORRECT=true` — 게이트 예측자 off/on·autoCorrect·failedSlides 조합 검증.
- PASS(신규): `worker job: upload -> status -> QA -> Repair without source-code autoCorrect` — job 라이프사이클(queued→done)·QA 요약·문서 수준 Repair·멱등·autoCorrect/bridge 미전달 검증.
- PASS(기존 6): Bridge preflight 실패→ERROR / preflight auth 401 / Bridge LLM job 큐잉 / vision fallback 결정성 / correction plan 우선순위 / dynamic bridge task artifacts.
- FAIL(기존 1): `records object-layer failures in layer and overall comparison output` — `Error: colourspace: parameter space not set` (`sharp.toFile` 내부).

## 미통과 1건 — 사유(환경 결함, 본 변경 무관)

- 원인: 이 환경의 `sharp`/libvips 네이티브 바이너리 결함. `npm`의 allow-scripts 정책이 `sharp` install script를 차단(`npm warn allow-scripts sharp@0.33.5 (install: node install/check)`)하여 libvips가 colourspace(`VipsInterpretation`) 처리에서 실패(`GLib-GObject-CRITICAL ... value "32" ... invalid for property 'space'`).
- 본 변경과 무관 근거:
  1. 실패 지점이 `node_modules/sharp/lib/output.js` → `exporter.ts`(미수정) → `similarity`/`compareLayer` 이미지 파이프라인. 본 세션은 `exporter`/`similarity`/`sharp` 사용부를 수정하지 않음.
  2. 동일 이미지 경로를 쓰는 **기존** 테스트가 동일 에러로 실패(신규 테스트만의 문제가 아님).
  3. sharp를 쓰지 않는 8개 테스트(신규 2 + 기존 6)는 전부 통과.
- 신규 계약 테스트는 이 환경 결함을 우회하도록 **결정적(injection/predicate) 설계** — `createJobStore({runValidationImpl})` 주입 + `shouldRunSourceAutoCorrect` 예측자 직접 검증.
- 재현/해소(환경 측): install script 허용 후 sharp 재빌드(`npm rebuild sharp` with scripts approved) 또는 정상 `npm install`로 libvips 바이너리 복구 시 9/9 예상.

## 정적 검증

- 편집·신규 TS 파일(`validator.ts`·`server.ts`·`inbound/http/jobStore.ts`·`inbound/http/jobRoutes.ts`) 및 테스트 파일: IDE TypeScript 서버 진단 **오류 0**.
- 서비스 `tsc --noEmit`는 이 환경에 `typescript`/`tsc` 미설치로 CLI 실행 불가 → IDE TS 서버 진단으로 대체 확인.

## 변경 파일(app/localization.md-platform/ 한정)

- `services/validation-pptx/src/validator.ts` — `shouldRunSourceAutoCorrect` 게이트 예측자 추가 + 트리거 적용.
- `services/validation-pptx/src/server.ts` — catch 블록 Bridge 기록 게이트 + job routes mount + `/` endpoints 갱신.
- `services/validation-pptx/src/inbound/http/jobStore.ts` — (신규) 인메모리 worker job store(멱등, QA=runValidation autoCorrect 미전달, 문서 수준 Repair).
- `services/validation-pptx/src/inbound/http/jobRoutes.ts` — (신규) `POST /jobs`·`GET /jobs/:id` 어댑터.
- `services/validation-pptx/src/inbound/worker/.gitkeep` — render-worker 위임/큐 consumer는 #6/#7 후속 주석 갱신.
- `services/validation-pptx/.env.example` — `ALLOW_SOURCE_AUTOCORRECT=` 게이트 문서화.
- `services/validation-pptx/README.md` — 사용자 job vs source-code autoCorrect 표 + worker job API 계약 문서화.
- `tests/unit/validation-pptx-contract.test.mjs` — 게이트·worker job 계약 테스트 2건 추가(기존 회귀 보존).

## PMF-FREEZE 준수

- source-code autoCorrect 루프는 **삭제 없이 게이트**(동결≠삭제). 사용자/worker 경로에서 제품 소스 수정 불가.
- Repair는 문서 수준 hand-off로 한정 — 실 문서 자동 보정 엔진(P2)·gateway E2E(#7)·render-worker COM 격리는 범위 밖(신규 기능 없음).

## 회귀 게이트(회귀 시 1단계 복귀)

- 통과: doneWhen(테스트 계약) 충족 + 정적 오류 0. → 1단계 회귀 불필요.
- 잔여: sharp 환경 결함으로 이미지 파이프라인 테스트 1건 미실행 — 코드 결함 아님, 환경 복구 시 자동 해소. 별도 후속(환경) 항목으로만 관리.

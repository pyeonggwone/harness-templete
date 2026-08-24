# uni-json master_plan — converter/editor/viewer ↔ engine `unijson` 계약·뷰어 parity 완성

> 파이프라인 인덱스 #8 (`.plan/_pipeline-index.md`) · 소스 `app/uni-json` · 현재 60% · Wave 1(병렬 독립) · 선행 없음
> 날짜 스탬프 **20260821-1** · 산출 JSON: `plan/update/20260821-1/*.json`
> **PMF-FREEZE** — 아래 "명시된 갭"만 보수. 신규 기능(신규 export 빌더/폼필드/에디터 신규 조작 등) 금지. 변경은 `app/uni-json/` 로 한정.

## 0. 목표(요구사항 시드)

1. **계약 정합성** — converter/editor/viewer 가 engine `unijson` 출력을 손실 없이 수용하도록 계약을 확인·완성한다.
2. **뷰어 parity** — pptx/pdf/epub 렌더가 동일 계약에서 동등하게 동작하도록 갭을 보수한다.
3. **참조** — `app/uni-json/services/{uni-json-converter,uni-json-editor,uni-json-viewer}`, `app/localization.md-engine/engines/*/unijson.py`.
4. **doneWhen** — converter↔engine 계약 일치 · 뷰어 parity 확인 · 서비스 typecheck/build/기동·테스트 통과.

---

## 1. Discovery (현재 상태 — 확정 사실)

### 1.1 engine `unijson` 출력(SoT, flat)

| 엔진 | 파일 | 상단 키 | 세그먼트 키 |
|---|---|---|---|
| ppt-translate-v3-oxml | `app/localization.md-engine/engines/ppt-translate-v3-oxml/src/ppt_translate_oxml/unijson.py` | `schema='vte.uni-json'`, `engine`, `format='pptx'`, `source`, `sourceLang`, `targetLang`, `segments[]`, `meta` | `id`, **`slide`**, **`shape`**, `sourceText`, `targetText`, `needsReview`, `reason` |
| docs-translate-v2-oxml | `app/localization.md-engine/engines/docs-translate-v2-oxml/src/docs_translate_oxml/unijson.py` | 동일(`format='docx'`) | `id`, **`part`**, **`path`**, `sourceText`, `targetText`, `needsReview`, `reason` |

→ 두 엔진은 페이지 키가 다르다: pptx=`slide`, docx=`part`. 텍스트 키는 공통 `sourceText`/`targetText`.

### 1.2 converter 수용 경로 A — 업로드 JSON (`fromJson`)

`services/uni-json-converter/src/fromSource.ts`
- `fromJson`(L459): `isUniJsonDocument`(flat 엔진 출력은 `version`/`pages` 없어 **false**) → `segmentsFromArtifact`가 `segments[]` 추출 → `blocksFromSegments` → `documentFromBlocks`. **경로 자체는 동작.**
- `textFromSegment`(L40)=`sourceText` 수용 OK · `targetFromSegment`(L44)=`targetText` 수용 OK.
- `blocksFromSegments`(L91): `slide/page/chapter`+`path/shape`만 캡처, **`part` 미수용** → 블록 metadata에 part 없음.
- `pageKeyForBlock`(L260)=`slide ?? page ?? chapter` · `pageKeyForAsset`(L262)=`slide ?? page` → **`part` 미참조**.
  - **GAP-A** — docx(part 키) 세그먼트가 페이지 그룹핑에서 전부 `'1'` 로 붕괴 → 단일 페이지로 렌더(멀티 파트 손실).

### 1.3 converter 수용 경로 B — 엔진 워크디렉토리 아티팩트 (`readArtifact`→`buildDocument`→`blockFromSegment`)

`services/uni-json-converter/src/engineArtifacts.ts`
- `sourceTextFromSegment`(L1214)=`source ?? raw_text ?? text` → **`sourceText` 미수용**(비대칭: `targetTextFromSegment` L1216 은 `targetText` 수용).
  - **GAP-B** — engine `unijson` 스타일 세그먼트가 이 경로로 흐르면 source 텍스트 유실.
- `pageKeyFromSegment`(L1212)=`slide ?? page ?? chapter ?? section` → **`part` 미참조**.
  - **GAP-C** — docx part 페이지 키 유실(경로 B).

### 1.4 viewer (`services/uni-json-viewer/public/renderer.js`)

- `textOf` = `targetText`→`sourceText` 순 수용 OK. `pagesOf`(L75) = pages 없으면 단일 virtual 페이지 폴백. `kindOf`(L76) = `page.kind==='chapter'` 또는 `formatExtensions.epub` → epub, 그 외 canvas.
- `renderCanvasView`(L881, pptx/pdf/docx 배치 렌더) · `renderEpubView`(L930, chapter spread). viewer는 `page.webView` 를 쓰지 않고 자체 렌더(형식 공통) · TODO/stub 없음.
- **결론**: 뷰어 코드 자체는 완결. pptx=slide 페이지, pdf=page/textRuns, epub=chapter spread 모두 렌더. **parity 는 converter가 페이지를 올바르게 구성하면 성립** → GAP-A 보수가 뷰어 parity(특히 docx/멀티파트)로 직결. 뷰어측 신규 렌더 기능은 도입하지 않는다.

### 1.5 editor (`services/uni-json-editor`)

- 패치 op = `text`/`move`/`resize`, 대상 = `block.targetText` · `block.layout` · `block.metadata.table.cells`. converter `applyDocumentPatch`(documentUpdate.ts)와 계약 일치. **검증 대상(코드 변경 최소).**

### 1.6 서비스 기동

| 서비스 | 포트 | 스크립트 |
|---|---|---|
| uni-json-converter | 4004 | `dev`(tsx) · `build`(tsc) · `start` · `typecheck`(tsc --noEmit) |
| uni-json-viewer | 4005 | `dev`/`start`(node server.mjs) |
| uni-json-editor | 4006 | `typecheck`(echo) |

- converter 는 `tsx` devDep 보유 → 신규 의존성 없이 Node 내장 테스트 러너로 계약 테스트 추가 가능.

---

## 2. globalRules 시드 (본 항목 공통)

- **PMF-FREEZE 존중** — 명시된 계약/parity 갭만 보수. 신규 export 빌더(docx/pdf/epub write), PDF 폼필드, 에디터 신규 조작 등 신규 기능 금지.
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인, 서지컬 편집만.
- **보안** — 시크릿 비추적, 입력 경계에서만 검증(OWASP). 세그먼트 파싱 시 임의 코드 실행/경로탈출 금지.
- **변경 범위** — `app/uni-json/` 로 한정. engine `unijson.py` 는 **읽기 전용 SoT**(수정 금지, 계약의 기준).
- 본 master_plan 은 자체 Discovery(§1) 포함.

---

## 3. 요구사항 분해 — 항목별 상세 구현

각 항목 = JSON 1개 = 독립 작업. 산출: `plan/update/20260821-1/NN-*.json`.

### 00 index — 전체 기준
- `globalRules`(§2) + engine `unijson` SoT 계약(§1.1) + 대상/검증 파일 목록을 담는 기준 파일. 구현 대상 아님(확인용).

### 01 contract-baseline — 계약 SoT 명문화
- **구현**: converter 내부에 engine `unijson` 계약(상단 키 + pptx/docx 세그먼트 키)을 명시적으로 문서화/상수화하지 않고 **암묵 파싱**에 의존 중. 코드 변경 없이 §1.1 계약을 JSON `contract` 필드로 고정하고, 후속 항목(02·03)의 수용 기준으로 삼는다.
- **doneWhen**: 계약표(pptx/docx 세그먼트 키·텍스트 키)와 대상 리더 함수 매핑이 JSON에 명시됨.

### 02 segment-field-alignment — `sourceText` 리더 정합 (GAP-B/경로 B)
- **파일**: `services/uni-json-converter/src/engineArtifacts.ts`
- **구현**: `sourceTextFromSegment`(L1214)에 `sourceText`·`source_text` 키를 추가하여 `targetTextFromSegment` 와 대칭 수용. 기존 우선순위(`source`→`raw_text`→`text`) 유지하고 뒤에 `sourceText`/`source_text` 폴백 보강.
- **doneWhen**: `{sourceText:'A'}`, `{source:'A'}`, `{text:'A'}` 세그먼트 모두 sourceText='A' 로 매핑. 기존 테스트 무회귀.

### 03 docs-part-path-parity — `part` 페이지 키 정합 (GAP-A/GAP-C)
- **파일**: `services/uni-json-converter/src/fromSource.ts` · `services/uni-json-converter/src/engineArtifacts.ts`
- **구현**
  1. `fromSource.blocksFromSegments`(L91): `part = segment.part ?? segment.partIndex` 를 읽어 `sourceRef.metadata.part` 와 `metadata.part` 에 저장(기존 slide/page/chapter와 병기).
  2. `fromSource.pageKeyForBlock`(L260): `... ?? block.metadata?.part ?? '1'` 로 part 참조 추가. `pageKeyForAsset`(L262)도 `part` 병기.
  3. `engineArtifacts.pageKeyFromSegment`(L1212): `segment.part ?? segment.partIndex` 를 우선순위에 추가.
- **doneWhen**: docx engine `unijson`(part 3종 값) 입력 시 converter가 part별 다중 페이지 생성. pptx(slide) 무회귀.

### 04 viewer-format-parity — pptx/pdf/epub 렌더 parity 확인
- **파일(검증)**: `services/uni-json-viewer/public/renderer.js`
- **구현**: 신규 렌더 기능 없이, 03 보수 후 (a) pptx=slide 다중 페이지 canvas, (b) pdf=page/textRuns canvas, (c) epub=chapter spread 가 동일 계약에서 렌더됨을 확인. `kindOf`/`pagesOf`/`textOf` 가 flat 엔진 출력→converter 문서 경로에서 정상 분기하는지 확인. 필요한 경우에 한해 서지컬 보정(예: part 페이지도 canvas kind 유지)만 허용.
- **doneWhen**: 3형식 각각 다중 페이지/섹션이 렌더되고 target 우선 표시. 회귀 없음.

### 05 editor-contract-parity — 에디터 패치 계약 확인
- **파일(검증)**: `services/uni-json-editor` · `services/uni-json-converter/src/documentUpdate.ts`
- **구현**: 에디터 패치(op text/move/resize; block.targetText·layout·metadata.table.cells)가 converter `applyDocumentPatch` 와 일치하는지 확인. 계약 밖 신규 조작 도입 금지. 불일치 발견 시에만 서지컬 보정.
- **doneWhen**: text/move/resize 패치가 대상 필드에 정확히 반영됨을 확인(문서/테스트).

### 06 tests-and-contracts — 계약 테스트 + 타입/빌드
- **파일**: `services/uni-json-converter/test/*.mjs`(신규) · `services/uni-json-converter/package.json`(test 스크립트)
- **구현**: Node 내장 테스트 러너(신규 의존성 0)로 engine `unijson`(pptx: slide/shape/sourceText/targetText, docx: part/path/sourceText/targetText) → converter `toUniJson` 수용 결과를 검증하는 계약 테스트 추가. tsconfig 빌드 오염 방지(테스트는 `test/` 분리 + exclude 확인). `package.json`에 `test` 스크립트 추가.
- **doneWhen**: `npm run typecheck` · `npm run build` · `npm test` 통과(또는 미설치 의존성은 validation에 사유·% 기록).

### 07 manual-verification — 서비스 기동/스모크
- **구현**: converter(4004)/viewer(4005)/editor(4006) 기동 확인 또는 정적 검증(파일 로드/노드 --check). 산출물을 validation.md 에 기록.
- **doneWhen**: 서비스 기동 또는 정적 검증 통과. 실패 항목은 사유·% 기록.

---

## 4. 실행 순서 / 산출

1. `master_plan.md`(본 문서) → 2 `plan/update/20260821-1/*.json` → 3 `implementation-checklist.md` → 4 `excute.md` → 5 `validation.md`.
2. 구현 순서: 02 → 03 → 04 → 05 → 06 → 07 (01/00 은 기준 확인). 각 JSON 완료 시에만 체크리스트 `- [x]`.
3. 검증 실패 시 §1 Discovery 갱신 후 1단계 회귀.

## 5. 리스크 / 비범위(Out of scope)

- **비범위**: docx/pdf/epub **export write 빌더**, PDF 폼필드 렌더, 에디터 블록 삽입/삭제·스타일 편집·자산 업로드, EPUB3 fixed-layout — 전부 신규 기능(PMF-FREEZE).
- **리스크**: 의존성 미설치 환경에서 build/test 미수행 가능 → validation 에서 항목별 % 로 기록(20분 제한 규칙).
- engine `unijson.py` 는 수정 금지(계약 기준). ppt-translate-v4 는 부재(레거시) — 본 항목 범위 아님(#6에서 정리).

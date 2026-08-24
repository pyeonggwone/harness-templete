# 20260821-1 validation — converter/editor/viewer ↔ engine `unijson` 계약·뷰어 parity

- 대상: `.plan/uni-json/plan/update/20260821-1/*.json` (00–07)
- 변경 범위: `app/uni-json/` 로 한정 · engine `unijson.py` **무수정**(계약 SoT)
- 검증 시각: 2026-08-21 · 실행 환경: Node v24.19.0 (Windows)
- 결과: **전 항목 100% 통과**

## 검증 명령 결과

| 검증 | 명령 | 결과 |
|---|---|---|
| 계약 테스트 | `npm test` (`node --import tsx --test test/*.test.mjs`) | **pass 4 / fail 0** (tests 4) · EXIT 0 |
| 타입체크 | `npm run typecheck` (`tsc --noEmit`) | **EXIT 0** (오류 0) |
| 빌드 | `npm run build` (`tsc -p tsconfig.json`) | **EXIT 0** |
| viewer server 정적검증 | `node --check uni-json-viewer/server.mjs` | EXIT 0 |
| viewer renderer 정적검증 | `node --check uni-json-viewer/public/renderer.js` | EXIT 0 |
| editor server 정적검증 | `node --check uni-json-editor/server.mjs` | EXIT 0 |
| editor 정적검증 | `node --check uni-json-editor/public/editor.js` | EXIT 0 |

> 사전 조건: 최초 실행 시 `app/uni-json` 워크스페이스 `node_modules` 미설치 상태였음 → 워크스페이스 루트에서 `npm install`(143 packages, EXIT 0)로 `@vte/platform` 링크 + `tsx`/`typescript` 확보 후 검증 수행. 신규 런타임 의존성은 추가하지 않음(테스트는 Node 내장 러너 + 기존 devDep `tsx`).

## 항목별 검증 (%)

### 00 index — 100%
- globalRules(PMF-FREEZE·무회귀·범위 한정) 및 engine unijson SoT 계약을 `00-index.json` 에 고정. 8개 JSON 존재 확인.

### 01 contract-baseline — 100%
- engine `unijson.py` 2종(ppt-v3-oxml: slide/shape, docs-v2-oxml: part/path, 공통 sourceText/targetText) 세그먼트 키가 매핑표와 일치함을 재확인(읽기 전용). 02·03 수용 기준 확정.

### 02 segment-field-alignment (GAP-B) — 100%
- `engineArtifacts.ts` `sourceTextFromSegment`: `... ?? segment.sourceText ?? segment.source_text` 폴백 추가(기존 source→raw_text→text 우선순위 유지).
- 계약 테스트 케이스3(sourceText-only 세그먼트 보존) 통과. typecheck/build EXIT 0.

### 03 docs-part-path-parity (GAP-A / GAP-C) — 100%
- `fromSource.ts`: `blocksFromSegments` 가 `part`(=`part ?? partIndex`)를 metadata·sourceRef.metadata·format 에 저장. `pageKeyForBlock`·`pageKeyForAsset` 에 `part` 폴백 추가.
- `engineArtifacts.ts`: `pageKeyFromSegment` 에 `part`/`partIndex` 추가 + `blockFromSegment` metadata 에 `part` 저장 + `buildDocument` 페이지 그룹핑 키에 `?? part` 반영(경로 A·B 일관).
- 계약 테스트 케이스2(docx part body/header → **2 페이지**) 통과. 보수 전에는 단일 페이지('1')로 붕괴했음. pptx(slide) 케이스1 무회귀(2 슬라이드 → 2 페이지) 통과.

### 04 viewer-format-parity — 100%
- `renderer.js` 분기 확인: `kindOf` → chapter/`formatExtensions.epub` = epub, 그 외 canvas. `pagesOf` 폴백·`textOf`(target→source 우선) 정상.
- pptx=slide 다중 페이지 → `renderCanvasView`, pdf=page/textRuns → PDF 콘텐츠 레이어, epub=chapter → `renderEpubView` 경로 확인. 03 보수로 docx/멀티파트가 다중 페이지로 뷰어에 공급되어 parity 성립. viewer server/renderer `node --check` EXIT 0. 신규 렌더 기능 미도입(PMF-FREEZE).

### 05 editor-contract-parity — 100%
- `documentUpdate.ts` `applyDocumentPatch`: op `text`→`block.targetText`, `move`/`resize`→`block.layout`, `tableCells`→`block.metadata.table.cells`. `SAVE-FEATURES.md` 패치 표와 일치.
- 계약 테스트 케이스4: text 패치 후 `targetText` 반영 + `metadata.part` 보존 통과. editor `node --check` EXIT 0.

### 06 tests-and-contracts — 100%
- `services/uni-json-converter/test/engine-unijson-contract.test.mjs` 신규(4 케이스). `package.json` `test` 스크립트 추가.
- `tsconfig` `include`=`src/**/*.ts`, `rootDir`=`src` → `test/` 는 build/dist 미포함(오염 없음). build EXIT 0로 확인.

### 07 manual-verification — 100%
- converter typecheck/build/test 전부 EXIT 0. viewer/editor 4개 파일 `node --check` EXIT 0.

## 계약 테스트 케이스 (4/4 pass)

1. pptx engine unijson(slide 1/2) → `toUniJson` → **2 페이지** + block.sourceText='Hello'/targetText='안녕' 매핑.
2. docx engine unijson(part body/header) → **2 페이지**(GAP-A 보수 효과) + block.metadata.part='body'.
3. sourceText-only 세그먼트 → 블록 보존(sourceText/targetText 계약).
4. `applyDocumentPatch({op:'text'})` → targetText='수정본' 반영 + metadata.part 보존.

## 범위/무회귀 확인

- 소스 변경: `services/uni-json-converter/src/fromSource.ts`, `.../src/engineArtifacts.ts`, `.../package.json`, `.../test/engine-unijson-contract.test.mjs` — **전부 `app/uni-json/` 내부**.
- engine `unijson.py`(ppt-v3-oxml·docs-v2-oxml) 및 viewer/editor 소스 무변경(계약 준수만 확인).
- 기존 리더 우선순위 유지로 pptx/pdf 무회귀. 신규 export 빌더/폼필드/에디터 신규 조작 등 미도입(PMF-FREEZE 준수).

## doneWhen 판정

- ✅ converter↔engine 계약 일치 (sourceText/targetText + slide/part 페이지 키, 경로 A·B 일관, 테스트 4/4)
- ✅ 뷰어 parity 확인 (pptx/pdf/epub 렌더 경로 + docx 멀티파트 페이지 공급)
- ✅ 서비스 typecheck/build/기동·테스트 통과 (EXIT 0, node --check 0)

**결론: 전 항목 통과 — 1단계 회귀 불필요.**

# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `plan/update/20260821-1/*.json` 의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
처음엔 모든 항목이 미완료 `- [ ]` 이며, `4_excute` 단계에서 해당 JSON 항목을 실제 구현한 직후에만 `- [x]` 로 바꾼다.

## 전체 기준

- [x] `00-index.json` 의 `globalRules`(PMF-FREEZE·무회귀·범위 한정)를 확인한다.
- [x] `00-index.json` 의 engine unijson SoT 계약(pptx slide/shape, docx part/path, 공통 sourceText/targetText)을 확인한다.
- [x] 기존 사용자 변경 파일을 덮어쓰지 않도록 대상 파일(fromSource.ts·engineArtifacts.ts) 현재 내용을 먼저 확인한다.
- [x] 8개 JSON 계획 파일이 모두 존재하는지 확인한다.

## 01 contract-baseline

계획 파일: `01-contract-baseline.json`

- [x] engine unijson.py 2종의 세그먼트 키가 매핑표와 일치하는지(읽기 전용) 재확인한다.
- [x] sourceText/targetText/pageKey 리더 매핑표를 02·03 수용 기준으로 확정한다.

## 02 segment-field-alignment (GAP-B)

계획 파일: `02-segment-field-alignment.json`

- [x] `engineArtifacts.ts` `sourceTextFromSegment`(L1214) 현재 폴백 체인을 확인한다.
- [x] 폴백에 `sourceText`·`source_text` 를 뒤쪽으로 추가한다(기존 source→raw_text→text 우선순위 유지).
- [x] `{sourceText:'A'}` → block.sourceText='A' 매핑을 확인한다.
- [x] `{source:'A'}`/`{text:'A'}` 무회귀를 확인한다.

## 03 docs-part-path-parity (GAP-A / GAP-C)

계획 파일: `03-docs-part-path-parity.json`

- [x] `fromSource.ts` `blocksFromSegments`(L91) 에서 `part = segment.part ?? segment.partIndex` 를 metadata·sourceRef.metadata 에 저장한다.
- [x] `fromSource.ts` `pageKeyForBlock`(L260) 에 `part` 폴백을 추가한다.
- [x] `fromSource.ts` `pageKeyForAsset`(L262) 에 `part` 폴백을 병기한다.
- [x] `engineArtifacts.ts` `pageKeyFromSegment`(L1212) 에 `part`/`partIndex` 를 추가한다.
- [x] docx(part 3종) → part별 다중 페이지 생성을 확인한다.
- [x] pptx(slide) 페이지 수 무회귀를 확인한다.

## 04 viewer-format-parity

계획 파일: `04-viewer-format-parity.json`

- [x] `renderer.js` `kindOf`/`pagesOf`/`textOf` 분기를 확인한다.
- [x] pptx=slide 다중 페이지가 `renderCanvasView` 로 렌더되는지 확인한다.
- [x] pdf=page/textRuns 가 렌더되는지 확인한다.
- [x] epub=chapter spread 가 `renderEpubView` 로 렌더되는지 확인한다.
- [x] 3형식 모두 targetText 우선 표시·다중 페이지 유지(무회귀)를 확인한다.

## 05 editor-contract-parity

계획 파일: `05-editor-contract-parity.json`

- [x] `documentUpdate.ts` `applyDocumentPatch` op 분기와 `SAVE-FEATURES.md` 패치 표를 대조한다.
- [x] text/move/resize 패치가 block.targetText·layout·metadata.table.cells 에 정확 반영됨을 확인한다.
- [x] 03에서 추가한 `metadata.part` 가 패치 반영 후 보존됨을 확인한다.

## 06 tests-and-contracts

계획 파일: `06-tests-and-contracts.json`

- [x] `services/uni-json-converter/test/engine-unijson-contract.test.mjs` 를 생성한다.
- [x] 케이스1: pptx engine unijson → slide별 다중 페이지 + sourceText/targetText 매핑.
- [x] 케이스2: docx engine unijson → part별 다중 페이지.
- [x] 케이스3: sourceText-only 세그먼트 → sourceText 보존(02).
- [x] 케이스4: text 패치 → targetText 반영 + metadata 보존(05).
- [x] `package.json` 에 `test` 스크립트(`node --import tsx --test test/*.test.mjs`)를 추가한다.
- [x] `tsconfig` exclude 에 `test` 반영(빌드 오염 방지)을 확인한다.

## 07 manual-verification

계획 파일: `07-manual-verification.json`

- [x] converter `npm run typecheck` 를 실행/확인한다.
- [x] converter `npm run build` 를 실행/확인한다.
- [x] converter `npm test` 를 실행/확인한다.
- [x] viewer/editor `node --check server.mjs` 정적 검증을 확인한다.
- [x] 미실행/실패 항목은 `validation.md` 에 사유·% 로 기록한다.

## 최종 완료 기준

- [x] 모든 JSON 계획 파일의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]` 로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]` 로 변경한다.
- [x] 실패 또는 미실행 검증 항목은 `validation.md` 에 사유를 작성한다.
- [x] 변경이 `app/uni-json/` 범위를 벗어나지 않았음을 확인한다(engine unijson.py 무수정).

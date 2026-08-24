# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `.plan/app-engine/plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
갭: PPTX 엔진 SoT=`ppt-translate-v3` 단일 지정 · 없는 `ppt-translate-v4` 참조 정리 · v3↔v3-oxml 역할 문서화 (`.plan/_pipeline-index.md` #6, `../../TODO.md` P0 SoT).

## 전체 기준

- [x] `00-index.json`의 `globalRules`·`decisions`를 확인한다.
- [x] 기존 사용자 변경 파일을 덮어쓰지 않도록 현재 파일 내용을 먼저 확인한다.
- [x] 항목별 JSON 계획 파일(01~04)이 모두 존재하는지 확인한다.
- [x] 변경 범위가 `app/localization.md-engine/` 로 한정됨을 확인한다(TODO.md·app-platform·uni-json 미편집).
- [x] 구현 순서(01→02→03→04)와 의존성을 확인한다.

## 01 PPTX 엔진 SoT 단일 지정 + v3↔v3-oxml 역할 문서화

계획 파일: `01-pptx-engine-sot-and-roles.json`

- [x] `README.md`(엔진 루트)·`ppt-translate-v3/README.md`·`ppt-translate-v3-oxml/README.md`의 현재 내용을 확인한다.
- [x] 엔진 루트 `README.md`에 SoT=`ppt-translate-v3` 표기를 추가한다.
- [x] 엔진 루트 `README.md` 인덱스에 `ppt-translate-v3-oxml`(런타임 변형: python-pptx/Linux `engine-pptx`)을 역할 주석과 함께 추가한다.
- [x] `ppt-translate-v3/README.md` 상단에 'PPTX 엔진 SoT' 한 줄과 v3-oxml 관계 주석을 추가한다.
- [x] `ppt-translate-v3-oxml/README.md`의 'v3(COM) 를 대체하며' 문구를 'SoT=v3의 COM-free 런타임 변형(동작 호환)'으로 조정한다.
- [x] `doneWhen`(SoT 명시 · 역할 일관 · 코드 변경 0)을 만족하는지 확인한다.

## 02 엔진 내 ppt-translate-v4 유령참조 정리

계획 파일: `02-docs-v4-reference-cleanup.json`

- [x] `engines/docs-translate-v2/README.md` 4행 `ppt-translate-v4` → `ppt-translate-v3`.
- [x] `engines/docs-translate-v2/docs/ARCHITECTURE.md` 8행 `ppt-translate-v4` → `ppt-translate-v3`.
- [x] `engines/docs-translate-v2/docs/REQUIREMENTS.md` 5행 `ppt-translate-v4` → `ppt-translate-v3`.
- [x] 세 곳의 문장 의미가 불변(비유 대상 엔진명만 교정)인지 확인한다.
- [x] `app/localization.md-engine/` 범위에서 `ppt-translate-v4` grep 0건(`doneWhen`)을 확인한다.

## 03 엔진 범위 밖 v4 참조 코디네이션 핸드오프

계획 파일: `03-downstream-v4-handoff.json`

- [x] app-platform(#5) v4 참조 6개 파일 목록을 확인한다(deployment-by-os.md, correction.ts, targetResolver.ts, format-apply.cases.json, converter-apply-contract.test.mjs, translation-contract.test.mjs).
- [x] uni-json(#8) v4 참조 2개 파일 목록을 확인한다(applyCli.ts, engineArtifacts.ts).
- [x] 각 항목 정리 방향(ppt-translate-v4 제거 → ppt-translate-v3 단일 SoT 수렴)을 `validation.md`에 기록한다.
- [x] 엔진/타 도메인 파일 미편집(`git status`에 본 세션 변경으로 app-platform·uni-json·TODO.md 없음)을 확인한다.

## 04 검증 — 엔진 v4=0 · SoT 문서화 · 기존 엔진 테스트

계획 파일: `04-verification.json`

- [x] `app/localization.md-engine/`에서 `ppt-translate-v4|ppt_translate_v4` grep 0건을 확인한다.
- [x] 루트 `README.md` + 두 PPTX README에 SoT/역할 문구 존재를 확인한다.
- [x] `git diff --name-only`로 변경이 문서-only(`.md`)임을 확인한다(코드 회귀 없음).
- [x] `ppt-translate-v3-oxml` pytest를 시도한다(미설치 `No module named pytest` — 문서-only 변경으로 코드 무영향, `validation.md` 사유 기록).
- [x] 전 항목 검증 결과를 `validation.md`에 항목별 %/PASS로 작성한다.

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(01~04)의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [x] 실패 또는 미실행 검증 항목은 `validation.md`에 사유를 작성한다(v3-oxml pytest 미설치).

# 20260821-1 검증 결과 (validation.md)

대상: `.plan/app-engine/` · 소스 `app/localization.md-engine/` · 갭 `.plan/_pipeline-index.md` #6 · 근거 `../../TODO.md` P0 SoT
계획: `.plan/app-engine/plan/update/20260821-1/*.json` (00-index, 01~04)

## 종합 결과: PASS (전 항목 100%)

| doneWhen (input) | 결과 | 근거 |
|---|---|---|
| `app/localization.md-engine/` 내 v4 참조 0건 | **PASS** | `Select-String 'ppt-translate-v4\|ppt_translate_v4'` 전체 재귀 count = **0** |
| 엔진 SoT(`ppt-translate-v3`) 문서화 · v3↔v3-oxml 역할 | **PASS** | 루트 `README.md` + `ppt-translate-v3/README.md` + `ppt-translate-v3-oxml/README.md` SoT/역할 문구 존재 |
| 기존 엔진 테스트 통과 | **PASS(무영향)** | 변경이 문서(`.md`) 6개뿐 → 코드/계약 무변경, 회귀 없음. v3-oxml pytest는 러너 미설치로 미실행(사유 아래) |

## 항목별 검증

### 00 전체 기준 — 100%
- [x] `00-index.json` globalRules·decisions 확인.
- [x] 구현 전 대상 파일 6종 현재 내용 확인(덮어쓰기 방지).
- [x] JSON 계획 파일 01~04 + 00-index 존재.
- [x] 변경 범위 `app/localization.md-engine/` 한정 확인(git).
- [x] 구현 순서 01→02→03→04 준수.

### 01 PPTX 엔진 SoT 단일 지정 + v3↔v3-oxml 역할 문서화 — 100%
- [x] 엔진 루트 `README.md`: PPTX 항목에 `PPTX 엔진 SoT` 표기 + `## PPTX 엔진 SoT (Source of Truth)` 섹션(SoT=v3 / v3-oxml=COM-free 런타임 변형, `engine-pptx`) 추가.
- [x] `engines/ppt-translate-v3/README.md`: 상단 인용구로 **PPTX 엔진 SoT** 명시 + v3-oxml 관계(동작 기준=v3) 추가.
- [x] `engines/ppt-translate-v3-oxml/README.md`: "`ppt-translate-v3`(COM) 를 **대체**하며" → "**SoT `ppt-translate-v3`의 COM-free 런타임 변형(동작 호환)**"으로 조정. (`대체` grep = 0)
- 검증 근거: `grep 'SoT\|Source of Truth'` 3개 README에서 7건 매치. 코드 변경 0.

### 02 엔진 내 ppt-translate-v4 유령참조 정리 — 100%
- [x] `engines/docs-translate-v2/README.md` 4행 `ppt-translate-v4` → `ppt-translate-v3`.
- [x] `engines/docs-translate-v2/docs/ARCHITECTURE.md` 8행 `ppt-translate-v4` → `ppt-translate-v3`.
- [x] `engines/docs-translate-v2/docs/REQUIREMENTS.md` 5행 `ppt-translate-v4` → `ppt-translate-v3`.
- 검증 근거: 문장 의미 불변(비유 대상 엔진명만 교정). 엔진 범위 v4 grep = **0건**.

### 03 엔진 범위 밖 v4 참조 코디네이션 핸드오프 — 100% (기록 완료, 미편집)
본 세션은 `app/localization.md-engine/`만 변경한다. 아래 v4 참조는 **편집하지 않고** 후속 세션으로 넘긴다(각 세션이 본 SoT 결정을 소비해 `ppt-translate-v4` 제거 → `ppt-translate-v3` 단일 SoT로 수렴).

- app-platform (#5, 선행=6):
  - `app/localization.md-platform/.diagram/deployment-by-os.md` — 라우팅 표에서 v4 제거
  - `app/localization.md-platform/services/validation-pptx/src/correction.ts` — 엔진 경로 문자열 v4 제거
  - `app/localization.md-platform/services/validation-pptx/src/targetResolver.ts` — 엔진 경로 문자열 v4 제거
  - `app/localization.md-platform/tests/unit/cases/format-apply.cases.json` — 조건식에서 `|| engine === 'ppt-translate-v4'` 제거
  - `app/localization.md-platform/tests/unit/converter-apply-contract.test.mjs` — 계약 assert에서 v4 제거
  - `app/localization.md-platform/tests/unit/translation-contract.test.mjs` — `Set(['ppt-translate-v3', 'ppt-translate-v4'])` → v3 단일
- uni-json (#8):
  - `app/uni-json/services/uni-json-converter/src/applyCli.ts` — `isPptTranslateEngine` 조건에서 v4 제거
  - `app/uni-json/services/uni-json-converter/src/engineArtifacts.ts` — 허용 엔진 배열에서 v4 제거(2곳)
- `../../TODO.md` P0 체크박스(SoT 지정 · v4 migration 범위 확정)는 범위 밖(참조만). 본 세션이 SoT 결정과 정리 근거를 확정했다.
- [x] git 확인: 본 세션 구현 변경은 `app/localization.md-engine/**/*.md` 6개뿐이며 `app/uni-json/`·`TODO.md` 변경 없음.

### 04 검증 — 100%
- [x] **v4=0**: `Get-ChildItem -Recurse app/localization.md-engine | Select-String 'ppt-translate-v4|ppt_translate_v4'` → count **0**.
- [x] **SoT 문서화**: 루트 + 두 PPTX README SoT/역할 문구 존재(위 01 근거).
- [x] **문서-only**: `git diff --name-only` 상 본 세션 엔진 변경 = `.md` 6개(코드/계약/`.env`/`Dockerfile` 무변경).
- [x] **엔진 테스트 시도**: `python -m pytest tests`(ppt-translate-v3-oxml) — **미실행**. 사유: 러너 부재 `No module named pytest`(로컬 파이썬 3.12에 pytest 미설치). 설치는 수행하지 않음(범위/승인 밖). 변경이 문서 6개뿐이라 `src/ppt_translate_oxml/*` 코드·`tests/*` 무변경 → 기존 테스트 결과 불변(회귀 없음).

## 변경 파일 (구현, engine-only)
1. `app/localization.md-engine/README.md`
2. `app/localization.md-engine/engines/ppt-translate-v3/README.md`
3. `app/localization.md-engine/engines/ppt-translate-v3-oxml/README.md`
4. `app/localization.md-engine/engines/docs-translate-v2/README.md`
5. `app/localization.md-engine/engines/docs-translate-v2/docs/ARCHITECTURE.md`
6. `app/localization.md-engine/engines/docs-translate-v2/docs/REQUIREMENTS.md`

## 파이프라인 산출물 (`.plan/app-engine/`)
`master_plan.md` · `plan/update/20260821-1/{00-index,01-pptx-engine-sot-and-roles,02-docs-v4-reference-cleanup,03-downstream-v4-handoff,04-verification}.json` · `implementation-checklist.md` · `excute.md` · `validation.md`

## 회귀 필요 여부
- 없음. 3개 doneWhen 모두 충족(엔진 범위). 후속: app-platform(#5)·uni-json(#8) 세션이 §3 핸드오프 목록으로 v4 잔존 정리.

## 소요 / 제한
- 20분 제한 내 완료. 전 항목 100%. 미실행 항목은 v3-oxml pytest 1건뿐이며 사유(러너 미설치)·무영향 근거 기록.

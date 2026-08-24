# master_plan.md — PPTX 엔진 SoT 단일화 · v4 유령참조 정리 · v3↔v3-oxml 역할 문서화

> 템플릿: `.plan/app-engine/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/app-engine/` · JSON 산출물: `.plan/app-engine/plan/update/20260821-1/*.json`
> 파이프라인 인덱스: `.plan/_pipeline-index.md` #6 (`app/localization.md-engine`, 현재 68%, Wave 1, 선행 없음)

## 0. 개요

- 요구(명시된 갭 · #6): **PPTX 엔진 SoT를 `ppt-translate-v3` 하나로 지정**하고, 존재하지 않는 `ppt-translate-v4` 참조를 정리하며, `ppt-translate-v3` ↔ `ppt-translate-v3-oxml` 역할 관계를 문서화한다. 근거: `../../TODO.md` P0 "Source of Truth 정리".
- 모드: **Plan — 명시된 갭만 보수(PMF-FREEZE, 신규 기능 금지)**. 문서/참조 정리만 수행하며 엔진 실행 코드·계약(uni-json schema)·fail 코드는 건드리지 않는다.
- 변경 범위: **`app/localization.md-engine/` 로 한정**. `../../TODO.md`, `app/localization.md-platform`, `app/uni-json`은 참조만 하고 편집하지 않는다(핸드오프로 기록).

### 확정된 결정 (2026-08-21)
1. **SoT = `app/localization.md-engine/engines/ppt-translate-v3`** (PowerPoint COM, Windows Pilot). 제품/번역 동작의 단일 기준. 근거: `../../TODO.md` P0.
2. **`ppt-translate-v3-oxml` = SoT의 COM-free 런타임 변형**(python-pptx, Linux 컨테이너 = `docker-compose.yml` `engine-pptx`, ACA Jobs 타깃). v3 SoT와 **동작 호환**을 유지하는 배포 경로이며 **독립 SoT가 아니다**.
3. `ppt-translate-v3-oxml/README.md`의 "`ppt-translate-v3`(COM) 를 대체하며" 표현을 역할 관계(**SoT=v3의 COM-free 런타임 변형**)로 조정한다. 기능 변경 없음(문구 정정).
4. **`ppt-translate-v4`는 유령 참조**(디렉터리 부재) — 엔진 범위 내 전부 `ppt-translate-v3`로 치환한다.
5. 엔진 범위 밖 v4 참조(app-platform #5, uni-json #8)는 **본 세션에서 편집하지 않고** 핸드오프 목록으로 남긴다(각 세션이 본 SoT 결정을 소비해 정리).

### globalRules
- **PMF-FREEZE 존중** — 지정 갭(SoT 지정·v4 정리·역할 문서화) 외 신규 기능 금지(근거: `../../TODO.md`).
- **변경 범위 = `app/localization.md-engine/`** — `../../TODO.md`·app-platform·uni-json은 참조/핸드오프만, 편집 금지.
- **문서·참조만 변경** — 엔진 실행 코드·uni-json 계약·fail1~6 코드 불변 → 기존 엔진 테스트 회귀 없음.
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인(완료).
- **보안** — 시크릿은 비추적 `.env`/Key Vault(본 변경엔 시크릿 없음).
- **엔진 경계 준수**(AGENTS.md 전역규칙 1) — 작업은 `engines/<engine>/` 및 엔진 루트 인덱스 문서 경계 안에서만.

### 현재 상태 (Discovery)
- **엔진 디렉터리**: `engines/` = `docs-translate-v2`, `docs-translate-v2-oxml`, `epub-translate-v5`, `mip-protect`, `pdf-translate-v10`, `ppt-translate-v3`, `ppt-translate-v3-oxml`. **`ppt-translate-v4` 디렉터리는 존재하지 않음**(유령 참조 확정).
- **`ppt-translate-v3`**: PowerPoint COM Automation, Windows 전용, python-pptx/lxml 미사용, in-place TextRange 치환, TM(SQLite), uv. (`ppt_translate.py`, `Run-Translate.ps1`, `README.md`, `docs/ARCHITECTURE.md` 등)
- **`ppt-translate-v3-oxml`**: python-pptx(탈-COM), Linux 실행 엔진, `docker run --rm -v <jobDir>:/work` 잡 모델(pdf/epub과 동일 계약). `pyproject.toml` name=`ppt-translate-v3-oxml`, `src/ppt_translate_oxml/*`, `tests/*`(pytest). README에 "`ppt-translate-v3`(COM) 를 **대체**하며"로 적혀 있어 SoT 지정과 상충.
- **엔진 루트 `README.md`**: 엔진 4개(docs-v2/epub-v5/pdf-v10/**ppt-v3**)만 나열, **`ppt-translate-v3-oxml` 미기재**. SoT 명시 없음.
- **`docker-compose.yml`**: `engine-pptx` = `ppt-translate-v3-oxml`(기본 Linux 잡). 레거시 Windows COM = `ppt-translate-v3`(`PPT_ENGINE_MODE=com` 진입).
- **엔진 범위 내 v4 참조 3건**(정리 대상):
  - `engines/docs-translate-v2/README.md` 4행 — "`ppt-translate-v4`와 같은 방식으로…"
  - `engines/docs-translate-v2/docs/ARCHITECTURE.md` 8행 — "…| `ppt-translate-v4`와 동일하게 Office 엔진을 직접 사용 |"
  - `engines/docs-translate-v2/docs/REQUIREMENTS.md` 5행 — "`ppt-translate-v4`와 동일한 운영 방식으로…"
- **엔진 범위 밖 v4 참조**(편집 금지 · 핸드오프): app-platform(`.diagram/deployment-by-os.md`, `services/validation-pptx/src/correction.ts`·`targetResolver.ts`, `tests/unit/cases/format-apply.cases.json`·`converter-apply-contract.test.mjs`·`translation-contract.test.mjs`), uni-json(`services/uni-json-converter/src/applyCli.ts`·`engineArtifacts.ts`).

---

## 1. 항목 1 — PPTX 엔진 SoT 단일 지정 + v3↔v3-oxml 역할 문서화
### 1.1 목표
엔진 루트 인덱스와 두 PPTX 엔진 README에 **SoT=`ppt-translate-v3`** 를 명시하고, `ppt-translate-v3-oxml`을 **SoT의 COM-free 런타임 변형**으로 위치시킨다(상충 문구 조정). 기능 변경 없음.
### 1.2 상세 구현
1. `README.md`(엔진 루트): PPTX 항목에 **SoT 표기**를 추가하고 `ppt-translate-v3-oxml`을 역할 주석(런타임 변형: python-pptx/Linux 컨테이너 `engine-pptx`)과 함께 인덱스에 추가. v3=COM Pilot SoT / v3-oxml=COM-free 런타임 변형(동작 호환)의 한 줄 관계 명시.
2. `engines/ppt-translate-v3/README.md`: 상단에 **"PPTX 엔진 SoT(Source of Truth)"** 한 줄과 v3-oxml과의 관계(런타임 변형이 존재하며 동작 기준은 v3) 주석 추가. 기존 내용 보존.
3. `engines/ppt-translate-v3-oxml/README.md`: 첫 문단의 "`ppt-translate-v3`(COM) 를 **대체**하며" 를 **"SoT=`ppt-translate-v3`의 COM-free 런타임 변형(동작 호환, Linux 컨테이너 배포 경로)"** 취지로 조정. 나머지 동작/환경변수/uni-json 계약 설명은 그대로 유지.
### 1.3 doneWhen
- 엔진 루트 `README.md`에 SoT=`ppt-translate-v3` 및 `ppt-translate-v3-oxml` 역할이 명시.
- 두 PPTX 엔진 README가 서로의 역할(SoT ↔ 런타임 변형)을 일관되게 기술(“대체” 상충 문구 제거).
- 신규 기능/코드 변경 0(문서 문구만).

## 2. 항목 2 — 엔진 내 `ppt-translate-v4` 유령참조 정리
### 2.1 목표
`app/localization.md-engine/` 범위의 `ppt-translate-v4` 참조 3건을 전부 SoT 이름 `ppt-translate-v3`로 치환한다.
### 2.2 상세 구현
1. `engines/docs-translate-v2/README.md` 4행: `ppt-translate-v4` → `ppt-translate-v3`.
2. `engines/docs-translate-v2/docs/ARCHITECTURE.md` 8행: `ppt-translate-v4` → `ppt-translate-v3`.
3. `engines/docs-translate-v2/docs/REQUIREMENTS.md` 5행: `ppt-translate-v4` → `ppt-translate-v3`.
   - 세 곳 모두 "Office 데스크톱 COM을 직접 쓰는 방식"의 비유 대상이므로 의미 그대로 유지되며, 실재하는 SoT 엔진명으로만 교정한다.
### 2.3 doneWhen
- `app/localization.md-engine/` 범위에서 `ppt-translate-v4`(및 `ppt_translate_v4`·경로형) 참조 grep 결과 **0건**.
- 문장 의미 불변(비유 대상 엔진명만 교정).

## 3. 항목 3 — 엔진 범위 밖 v4 참조 코디네이션 핸드오프
### 3.1 목표
변경 범위(engine-only)를 벗어나는 v4 참조를 **편집하지 않고** 목록화하여 후속 세션(#5 app-platform, #8 uni-json)이 본 SoT 결정을 소비해 정리하도록 한다. `../../TODO.md` P0 "누락/유령 참조 목록화 + migration 범위 확정"에 대응.
### 3.2 상세 구현
1. 핸드오프 목록을 본 `master_plan.md`(§0 현재 상태)과 `validation.md`에 기록한다. 엔진 파일은 편집하지 않는다.
   - app-platform(#5, 선행=6): `app/localization.md-platform/.diagram/deployment-by-os.md`; `services/validation-pptx/src/correction.ts`, `targetResolver.ts`; `tests/unit/cases/format-apply.cases.json`, `converter-apply-contract.test.mjs`, `translation-contract.test.mjs`.
   - uni-json(#8): `app/uni-json/services/uni-json-converter/src/applyCli.ts`, `engineArtifacts.ts`.
2. 각 항목의 정리 방향(=`ppt-translate-v4` 제거, `ppt-translate-v3` 단일 SoT로 수렴)을 한 줄로 명시한다.
3. `../../TODO.md` P0 체크박스(SoT 지정·v4 migration 범위 확정)는 **참조만** — 본 세션에서 파일 편집하지 않음(범위 밖).
### 3.3 doneWhen
- 엔진 범위 밖 v4 참조 파일 목록과 정리 방향이 plan 산출물에 기록.
- 엔진 디렉터리 내 파일은 **미편집**(git diff에 app-platform/uni-json/TODO.md 없음).

## 4. 항목 4 — 검증(엔진 v4=0 · SoT 문서화 · 기존 엔진 테스트)
### 4.1 목표
doneWhen 3종(“v4 참조 0건 · 엔진 SoT 문서화 · 기존 엔진 테스트 통과”)을 실측으로 확인한다.
### 4.2 상세 구현
1. **v4=0**: `app/localization.md-engine/`에서 `ppt-translate-v4|ppt_translate_v4|ppt-translate.*v4` grep → 0건 확인(에픽 `pdf-translate-v4`·package-lock 해시 등 무관 매치는 제외).
2. **SoT 문서화**: 루트 `README.md` + 두 PPTX README에 SoT/역할 문구 존재 확인.
3. **기존 엔진 테스트**: 변경이 **문서-only**임을 `git diff --name-only`로 확인(코드 파일 0) → 코드 회귀 없음. 가능하면 `ppt-translate-v3-oxml` pytest(`python -m pytest`) 시도, 의존성(python-pptx/httpx) 부재 시 사유와 함께 "문서 변경으로 코드 무영향" 기록.
### 4.3 doneWhen
- v4 grep 0건, SoT 문구 존재, 변경 파일이 전부 `app/localization.md-engine/**` 하위 `.md`.
- 테스트 실행 결과 또는 미실행 사유가 `validation.md`에 기록.

---

## 실행 순서 · 의존성
- 순서: **1(SoT·역할 문서) → 2(엔진 v4 정리) → 3(핸드오프 기록) → 4(검증)**. 1과 2는 파일이 겹치지 않아 병행 가능(1=README 3종, 2=docs-translate-v2 3종).
- 파이프라인: 본 master_plan 확정 → 2_json(항목별 `plan/update/20260821-1/0N-*.json`) → 3_checklist → 4_excute → 5_validation.
- 산출 폴더: `.plan/app-engine/plan/update/20260821-1/`.

## 위험 / 확인 필요
- **SoT vs 런타임 변형 상충**: `docker-compose.yml`은 `engine-pptx`=`ppt-translate-v3-oxml`(기본 Linux 잡)로 배선되어 있어, "SoT=v3"와 "런타임 기본=v3-oxml"이 공존한다. 본 문서화는 **동작 기준(SoT)=v3 / 배포 변형=v3-oxml(동작 호환)** 로 정리하며, 런타임 배선 자체는 변경하지 않는다(범위 밖·PMF-FREEZE).
- **doneWhen "v4 참조 0건"의 범위**: 본 세션 변경 범위가 engine-only이므로 grep 0건은 **`app/localization.md-engine/` 기준**으로 판정한다. app-platform/uni-json의 v4 잔존은 #5·#8 세션에서 정리(§3 핸드오프).
- **`../../TODO.md` P0 체크박스**: 범위 밖(편집 금지). 본 세션은 SoT 결정과 정리 근거만 제공하며 체크 표시는 별도.
- **엔진 테스트 러너**: `ppt-translate-v3-oxml` pytest는 python-pptx/httpx 의존. 로컬 미설치 시 실행 불가 — 문서-only 변경이므로 코드 회귀 없음을 근거로 대체 확인.

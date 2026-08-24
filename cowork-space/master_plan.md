# master_plan.md — cowork-space (PMF 전 동결 유지 · 해제 지시 전 no-op)

> 템플릿: `.plan/template/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/cowork-space/` · 인덱스: `../_pipeline-index.md` (#9)
> 소스: `../../app/cowork-space/` · 갭 근거: `../../TODO.md` (PMF 전 동결 목록)

## 0. 개요

- **scope = "동결 유지 — 해제 지시 전 no-op"**
- 본 항목(#9 cowork-space)은 PMF 전 **동결** 상태다. `app/cowork-space`에는 `README.md`(구상 문서)만 있고 **활성 갭·구현 코드가 없다**. 따라서 이 master_plan은 **동결 근거와 해제 조건만 기록**하며, **stage 2~5(json/checklist/excute/validation)와 소스 변경을 착수하지 않는다**.
- 확정(2026-08-21, `../_pipeline-index.md` #9): 현재% = 5 · Wave = 4(opt) · **선행 = 동결 해제 지시**. 스캐폴드(프롬프트 5종 + README + 예시)만 유지.

### globalRules (본 항목 적용분)
- **PMF-FREEZE 존중** — 지정 갭 외 신규 기능 금지. cowork-space는 `../../TODO.md`의 명시적 동결 목록에 포함된다(§ "PMF 전 동결").
- **동결 = 삭제 아님** — 스캐폴드/README는 보존한다. 동결 기간 중 **유지보수와 보안 수정만** 허용된다(`../../TODO.md` "동결은 삭제가 아니다…", 실행 규칙 5).
- **기존 사용자 파일 덮어쓰기 금지** — `app/cowork-space/README.md`는 변경하지 않는다.
- **변경 범위** — 본 파이프라인 산출물은 `.plan/cowork-space/master_plan.md` **한 파일로 한정**. 소스 dir(`app/cowork-space/`)에는 무변경.
- **no-op 게이트** — 아래 "해제 조건" 전부 충족 + **명시적 동결 해제 지시**가 있기 전에는 stage 2~5를 생성하지 않는다.

### 현재 상태 (Discovery)
- 소스 인벤토리: `app/cowork-space/` = `README.md` **단일 파일**. 구현 코드·설정·테스트·CI 없음.
- README 요지: SharePoint 기반 웹 공유 작업공간 구상 — 조직의 SharePoint/Teams/OneDrive를 인증 후 웹에 표시, 개인 계정도 지원, 조직 SharePoint 연결 시 소속 계정 자동 노출, 번역물은 조직 최상위 `localization.md` 폴더에 저장. → **아이디어 단계, 착수 전.**
- 인덱스 정합성: `../_pipeline-index.md` 실행 웨이브에서 `9 cowork-space(동결)` = Wave 4(late/opt), 선행 "동결 해제 지시"로 명시됨. 본 master_plan은 그 시드와 일치한다.

---

## 1. 항목 1 — 동결 유지 (no-op)

### 1.1 목표
cowork-space를 **현 동결 상태 그대로 유지**한다. 어떤 기능 구현·배선·스캐폴드 확장도 하지 않는다.

### 1.2 상세 구현
- **없음 (no-op).** 본 master_plan 작성 외 산출물·소스 변경을 만들지 않는다.
- 유지 허용 작업(동결 정책 내): 스캐폴드/README 보존, 보안 수정(노출 시크릿 등), 링크·경로 정합성 유지. 신규 기능은 불허.
- 금지: `2_json` → `plan/update/YYYYMMDD-1/*.json`, `3_implementation-checklist` → `implementation-checklist.md`, `4_excute` → `excute.md`, `5_validation` → `validation.md` 생성. `app/cowork-space/` 코드 추가/수정.

### 1.3 doneWhen
- 본 `master_plan.md`에 **동결 근거**(§2)와 **해제 조건**(§3)이 기록되어 있다. ✅ (본 문서)
- `app/cowork-space/`가 무변경(README 단일 파일)으로 유지된다.
- stage 2~5 산출물이 **생성되지 않았다**(파이프라인 미착수).

---

## 2. 동결 근거

- **제품 방향 (`../../TODO.md` §0)**: 초기 제품은 "영문 PPTX → 한국어 번역 후 레이아웃 QA·Repair"로 범위 고정. cowork-space(SharePoint 공유 작업공간)는 이 코어 밖이다.
- **명시적 동결 목록 (`../../TODO.md` "PMF 전 동결")**: `Library`, `Practice`와 함께 **`cowork-space`가 동결 대상으로 열거**됨. "동결은 삭제가 아니다. 검증 게이트 통과 전까지 유지보수와 보안 수정만 허용한다."
- **실행 규칙 (`../../TODO.md` §실행 규칙 1·5)**: (1) P0 보안·SoT 정리 전 신규 기능 시작 금지. (5) 동결 항목은 삭제하지 않고 보안 수정만 수행.
- **인덱스 시드 (`../_pipeline-index.md` #9)**: "PMF 전 **동결** — README만 존재, 활성 갭 없음. 스캐폴드만 유지, master_plan scope = **동결 유지 — 해제 지시 전 no-op**." 선행 = 동결 해제 지시, Wave 4(opt).
- **상태 근거 (Discovery)**: 소스에 구현 코드가 없어 보수할 "명시된 갭"이 존재하지 않는다 → 파이프라인 실행 대상 아님.

## 3. 해제 조건 (동결 해제 = stage 2~5 착수 전제)

아래 **전부** 충족 + **명시적 동결 해제 지시**가 있을 때에만 본 파이프라인을 재개한다(그 시점에 §1을 실제 갭 스코프로 덮어쓰고 stage 2로 진행).

1. **PMF 게이트 통과** — `../../TODO.md`의 Gate A(문제 검증) · Gate B(기술 검증) · Gate C(제품화 결정)를 통과해 코어(PPTX QA·Repair) 반복 매출이 확인된다.
2. **P4 단계 진입** — TODO P4("반복 매출 이후 제품화") 범위에서 조직/협업 확장이 정식 백로그로 승격된다.
3. **명시적 해제 지시** — `../_pipeline-index.md` #9 "선행: 동결 해제 지시"에 따른 사용자/오너의 명시적 unfreeze 지시.
4. **갭 스코프 확정** — 해제 시 `app/cowork-space/README.md` 재검토로 "명시된 갭"(예: SharePoint/Graph 연동, `localization.md` 폴더 프로비저닝)을 Discovery로 확정한다.
5. **선행 의존 정리** — 조직/인증 연동은 `login`(Entra 조직 연결)·`services/account`(tenant/graphImport) 선례에 정렬되어야 한다(중복 배선 금지).

> 위 조건이 충족되기 전까지 본 항목은 **no-op**이며, `.plan/cowork-space/`에는 이 `master_plan.md` 외 산출물을 만들지 않는다.

---

## 실행 순서 · 의존성
- **현 시점**: stage 1(master_plan)만 = 동결 기록. stage 2~5 **미착수(동결)**.
- **해제 시**: 본 문서 §1을 실제 갭으로 갱신 → `2_json` → `3_checklist` → `4_excute` → `5_validation`. 웨이브 = 4(late/opt), 코어 서비스 안정 이후.

## 위험 / 확인 필요
- **범위 이탈 방지**: cowork-space는 PMF 코어 밖 — 해제 지시 없이 구현 착수 시 TODO 실행 규칙 1·5 위반.
- **삭제 아님**: 동결이라도 스캐폴드/README·보안 수정은 유지. 자산 삭제·이관 금지.
- **정합성**: 해제 시 `../_pipeline-index.md` #9 행(현재%·Wave·선행)과 `../../TODO.md` 동결 목록을 함께 갱신해 인덱스 드리프트를 막는다.

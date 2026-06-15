# harness-templete

요구사항을 5단계로 분해해 구현·검증까지 끌고 가는 프롬프트 파이프라인.
각 단계는 prompt 파일 하나에 대응하며, 앞 단계의 output이 다음 단계의 input이 된다.

```
1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation
        ↑                                              │
        └────────────── 검증 실패 시 회귀 ──────────────┘
```

## 1단계 — 문제 정의 (`1. master_plan_prompt.md`)

가장 중요한 단계. 요구사항을 항목별로 나누고 항목마다 상세 구현을 작성한다.
여기서 의도가 어긋나면 2~5단계 산출물은 전부 폐기되므로, 시간을 가장 많이 쏟아야 한다.

- input: 요구사항 (plan 모드)
- output: `master_plan.md`

## 2단계 — 문제 구체화 (`2. json_prompt.md`)

가장 짧지만 가장 효과적인 단계. `master_plan.md`의 각 항목을 독립 JSON 파일로 분할한다.
JSON 1개 = 작업 1개이므로, 생성된 JSON들은 서로 의존이 없어 **각각 별도 세션에서 병렬 구현**할 수 있다.

- input: `master_plan.md`
- output: `plan/update/yyyymmdd-nn/*.json`

```
plan/update/20260605-1/
├── 00-index.json   # globalRules 등 전체 기준
├── 01-scope-baseline.json
├── 02-overlay-active-window.json
└── ...
```

## 3단계 — 체크리스트 생성 (`3. implementation-checklist_prompt.md`)

JSON들의 `implementation`·`doneWhen` 항목을 실행 가능한 작업 단위로 쪼개,
전체를 한 파일에서 추적하는 단일 체크리스트를 만든다. 처음엔 모든 항목이 미완료 `- [ ]`.

- input: `plan/update/yyyymmdd-nn/*.json`
- output: `implementation-checklist.md`

```markdown
## 01 Scope Baseline
계획 파일: `01-scope-baseline.json`

- [ ] `01-scope-baseline.json`의 implementation 항목을 확인한다.
- [ ] 첫 번째 구현 항목을 반영한다.
- [ ] doneWhen 기준을 만족하는지 확인한다.
```

## 4단계 — 실행 (`4. excute_prompt.md`)

JSON 파일별로 "구현 + 체크 표시" 지시 두 줄을 나열한 실행 지시서를 만든다.
실제 구현은 이 순서대로 진행하고, 항목을 끝낼 때만 체크리스트를 `- [x]`로 바꾼다.

- input: `plan/update/yyyymmdd-nn/*.json`
- output: `excute.md`

```markdown
- [01-scope-baseline.json] 구현
- implementation-checklist.md 에서 [01-scope-baseline.json] 에 해당하는 항목 구현시 체크표시
- [02-overlay-active-window.json] 구현
- implementation-checklist.md 에서 [02-overlay-active-window.json] 에 해당하는 항목 구현시 체크표시
```

## 5단계 — 검증 (`5. validation_prompt.md`)

체크된 항목이 실제로 구현됐는지 검증한다. 미구현이면 구현하고, 전 항목 100% 통과 시 결과를 기록한다.
작업 시간은 20분 제한이며, 초과하면 중단하고 항목별 진행률(%)을 남긴다.
하나라도 통과 못 하면 **1단계로 돌아가 나머지 기준으로 파이프라인을 재실행**한다.

- input: `implementation-checklist.md`
- output: `validation.md`

## 참고 파일

- `implementation-checklist-example.md` — 3단계 체크리스트 출력 예시
- `excute-example.md` — 4단계 실행 지시서 출력 예시
# harness-templete

5단계 파이프라인. 각 단계는 prompt 파일에 대응한다.

## 1단계 — 문제 정의 (master_plan_prompt)

가장 중요. 의도가 어긋나면 2~5단계는 전부 폐기.

## 2단계 — 문제 구체화 (json_prompt)

가장 짧지만 가장 효과적. 작업을 JSON으로 분할하며, 생성된 JSON은 각각 독립 세션으로 병렬 처리한다.

## 3단계 — 체크리스트 생성 (implementation-checklist_prompt)

2단계 JSON 기반으로 작업 수행 여부를 감시하는 단일 체크리스트.

## 4단계 — 실행 (excute_prompt)

실행 커맨드 생성.

## 5단계 — 검증 (validation_prompt)

3단계 체크리스트 통과 여부 감시. 하나라도 실패하면 1단계로 돌아가 재실행.
[input]
plan/update/yyyymmdd-nn/*.json

[체크리스트]
작성된 json 별로 항목을 나눠서 체크리스트 작성
# yyyymmdd-nn 구현 검증 체크리스트

이 체크리스트는 `plan/update/yyyymmdd-nn/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.

[작성 규칙]
- `implementation-checklist.md`를 처음 생성할 때는 모든 작업 항목을 미완료 체크박스 `- [ ]`로 작성한다.
- 각 JSON 파일의 `implementation`, `doneWhen`, 검증 항목을 실행 가능한 작업 단위로 나누어 적는다.
- `00-index.json`처럼 전체 기준을 담은 파일도 확인/준비 작업으로 분리해 `- [ ]`로 작성한다.
- 체크표시는 이후 `4. excute_prompt.md` 실행 단계에서 실제로 해당 JSON 항목을 구현한 직후에만 `- [x]`로 바꾼다.
- 검증 항목은 실제 검증 명령을 실행하거나 검증 결과를 확인한 뒤에만 `- [x]`로 바꾼다.
- 예시 파일은 구조만 참고하고, 새 체크리스트의 모든 항목은 현재 JSON 계획에서 새로 만든 미완료 작업으로 작성한다.

[output]
implementation-checklist.md

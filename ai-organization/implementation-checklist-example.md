# yyyymmdd-nn 구현 검증 체크리스트

이 체크리스트는 `plan/update/yyyymmdd-nn/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.

## 전체 기준

- [ ] `00-index.json`의 `globalRules`를 확인한다.
- [ ] 기존 사용자 변경 파일을 덮어쓰지 않도록 현재 파일 내용을 먼저 확인한다.
- [ ] 항목별 JSON 계획 파일이 모두 존재하는지 확인한다.
- [ ] 구현 대상 파일과 검증 대상 파일을 확인한다.

## 01 Example Work

계획 파일: `01-example-work.json`

- [ ] `01-example-work.json`의 `implementation` 항목을 확인한다.
- [ ] 구현 대상 파일의 현재 내용을 확인한다.
- [ ] 계획 파일에 적힌 첫 번째 구현 항목을 반영한다.
- [ ] 계획 파일에 적힌 두 번째 구현 항목을 반영한다.
- [ ] `doneWhen` 기준을 만족하는지 확인한다.

## 02 Example Validation

계획 파일: `02-example-validation.json`

- [ ] `02-example-validation.json`의 검증 항목을 확인한다.
- [ ] 짧은 검증 명령을 실행한다.
- [ ] 장시간 검증이 필요하면 실행 전 확인이 필요한 항목으로 표시한다.
- [ ] 검증 결과를 `validation.md`에 작성한다.

## 최종 완료 기준

- [ ] 모든 JSON 계획 파일의 구현 항목을 처리한다.
- [ ] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [ ] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [ ] 실패 또는 미실행 검증 항목은 `validation.md`에 사유를 작성한다.

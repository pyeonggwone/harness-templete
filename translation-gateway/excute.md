# excute.md — translation-gateway 20260821-1 실행 지시

이 파일은 실행 결과 로그가 아니라, 각 JSON 계획 파일을 어떤 순서로 구현하고 체크할지 적는 실행 지시 텍스트다.
순서는 `00-index.json`의 `executionOrder`(01 → 02 → 03 → 04 → 06 → 05)를 따른다.
구현은 이 순서대로 진행하고, 항목을 끝낼 때만 `implementation-checklist.md`를 `- [x]`로 바꾼다.

- [00-index.json] 전체 기준 확인
- [01-pilot-worker-job-api.json] 구현
- implementation-checklist.md 에서 [01-pilot-worker-job-api.json] 에 해당하는 항목 구현시 체크표시
- [02-gateway-worker-client.json] 구현
- implementation-checklist.md 에서 [02-gateway-worker-client.json] 에 해당하는 항목 구현시 체크표시
- [03-qa-repair-phase-model.json] 구현
- implementation-checklist.md 에서 [03-qa-repair-phase-model.json] 에 해당하는 항목 구현시 체크표시
- [04-failure-isolation-separate-result.json] 구현
- implementation-checklist.md 에서 [04-failure-isolation-separate-result.json] 에 해당하는 항목 구현시 체크표시
- [06-config-deploy-docs.json] 구현
- implementation-checklist.md 에서 [06-config-deploy-docs.json] 에 해당하는 항목 구현시 체크표시
- [05-e2e-upload-qa-repair-download.json] 구현
- implementation-checklist.md 에서 [05-e2e-upload-qa-repair-download.json] 에 해당하는 항목 구현시 체크표시

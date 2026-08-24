[input]
plan/update/yyyymmdd-nn/*.json

[task]
plan/update/yyyymmdd-nn/*.json json 별로 아래 형식의 output 텍스트를 작성한다.
이 파일은 실행 결과 로그가 아니라, 각 JSON 계획 파일을 어떤 순서로 구현하고 체크할지 적는 실행 지시 텍스트다.

각 JSON 파일마다 다음 두 줄을 작성한다.

- [작업.json] 구현
- implementation-checklist.md 에서 [작업.json] 에 해당하는 항목 구현시 체크표시

예시:

- [01-service-menu-only.json] 구현
- implementation-checklist.md 에서 [01-service-menu-only.json] 에 해당하는 항목 구현시 체크표시
- [02-page-taxonomy.json] 구현
- implementation-checklist.md 에서 [02-page-taxonomy.json] 에 해당하는 항목 구현시 체크표시

[작성 규칙]
- `excute.md`의 본문은 JSON 파일별 구현 지시 두 줄 목록으로만 구성한다.
- 구현 결과, 검증 결과, 로그 요약은 `validation.md` 작성 단계에서 다룬다.
- JSON 파일명은 실제 `plan/update/yyyymmdd-nn/*.json` 파일명을 그대로 사용한다.
- `00-index.json`은 전체 기준 확인 항목으로 필요하면 포함하고, 구현 대상이 아니면 첫 줄을 `- [00-index.json] 전체 기준 확인`으로 쓴다.
- 각 JSON 파일의 implementation 순서를 유지한다.

[output]
3. excute.md
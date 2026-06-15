# 20260615-1 구현 검증 체크리스트

이 체크리스트는 `plan/update/20260615-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.

## 전체 기준

- [x] `00-index.json`의 `globalRules`(리전/과금모델/제품군 매핑/데이터 규칙)를 확인한다.
- [x] 기존 사용자 변경 파일(특히 `Share/` 검수본)을 덮어쓰지 않도록 현재 내용을 먼저 확인한다.
- [x] 항목별 JSON 계획 파일 4개가 모두 존재하는지 확인한다.
- [x] 구현 대상 산출물 경로(`plan/update/20260615-1/data/`, `comparison.md`, pptx)를 확인한다.

## 01 Azure VM 정보 수집 → JSON

계획 파일: `01-azure-vm-specs.json`

- [x] `01-azure-vm-specs.json`의 `implementation` 항목을 확인한다.
- [x] Azure Retail Prices API로 Korea Central·Linux·Consumption 가격을 조회한다.
- [x] VM sizes 문서에서 vCPU/메모리/임시스토리지/최대 데이터디스크/IOPS/네트워크 대역폭을 수집한다.
- [x] `os_support`에 Ubuntu/RHEL 지원 및 RHEL Azure Hybrid Benefit 메모를 기록한다.
- [x] 범용4/컴퓨팅4/메모리4 = 12개 크기를 모두 포함한다.
- [x] 각 항목에 `source_url`·`captured_at`을 기록하고 결측은 `null`+`notes` 처리한다.
- [x] `data/azure-vm-specs.json`을 저장하고 JSON 파싱 에러가 없는지 확인한다(`doneWhen`).

## 02 AWS EC2 정보 수집 → JSON

계획 파일: `02-aws-ec2-specs.json`

- [x] `02-aws-ec2-specs.json`의 `implementation` 항목을 확인한다.
- [x] AWS Price List API에서 ap-northeast-2·Linux·On-Demand·Shared 가격을 추출한다.
- [x] Instance Types 문서에서 vCPU/메모리/네트워크/EBS IOPS/스토리지를 수집한다.
- [x] Azure 12개 크기와 1:1 매핑되도록 동급 인스턴스를 정렬한다.
- [x] `os_support`에 Ubuntu/RHEL AMI 및 RHEL 시간당 추가요금 메모를 기록한다.
- [x] 범용4/컴퓨팅4/메모리4 = 12개 인스턴스를 모두 포함한다.
- [x] 각 항목에 `source_url`·`captured_at`을 기록하고 `data/aws-ec2-specs.json`을 저장한다(`doneWhen`).

## 03 비교 테이블 MD

계획 파일: `03-comparison-md.json`

- [x] `03-comparison-md.json`의 `implementation` 항목을 확인한다.
- [x] Azure 크기 ↔ AWS 인스턴스 (vCPU, 메모리) 동급 매핑 표를 작성한다.
- [x] 성능 비교 표(제품군별: vCPU/메모리/프로세서/네트워크/IOPS/가속 네트워킹)를 작성한다.
- [x] 가격 비교 표(제품군별: On-Demand $/h / 월 환산 730h / 동급 대비 차이%)를 작성한다.
- [x] 약정 비교 행(Azure Reserved·Savings Plan vs AWS RI·Savings Plans)을 추가한다.
- [x] Linux/OS 섹션(Ubuntu, RHEL 이미지·구독, Azure Hybrid Benefit for Linux)을 작성한다.
- [x] Azure 도입 특장점 요약 섹션을 작성한다.
- [x] 출처/고지 섹션(captured_at, 리전, 과금 가정, 참조 URL)을 작성한다.
- [x] 모든 표 셀이 JSON 데이터와 일치하는지 확인하고 `comparison.md`를 저장한다(`doneWhen`).

## 04 비교 PPTX

계획 파일: `04-comparison-pptx.json`

- [x] `04-comparison-pptx.json`의 `implementation` 항목을 확인한다.
- [x] `comparison.md`/JSON에서 슬라이드 데이터 구조를 구성한다.
- [x] `python-pptx`로 9개 슬라이드를 생성한다(한국어 본문, 제품/서비스명 영문 유지).
- [x] 성능/가격 표를 python-pptx table로 렌더링한다.
- [x] 생성 스크립트를 `build_pptx.py`로 저장한다(재현 가능).
- [x] 결과 pptx를 생성하고 슬라이드 내용이 `comparison.md`와 일치하며 정상 열림을 확인한다(`doneWhen`).

## 최종 완료 기준

- [x] 4개 JSON 계획 파일의 구현 항목을 모두 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [x] 실패 또는 미실행(외부 명령 확인 대기 등) 검증 항목은 `validation.md`에 사유를 작성한다.

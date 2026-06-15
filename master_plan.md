# master_plan.md — AWS EC2 vs Azure VM 비교 자료

## 0. 개요

- 케이스: AWS vs MS Azure 비교 자료 요청 (2606020030000318)
- 고객사: 삼양식품 (요청 파트너: Megazone Cloud, mkshin@megazone.com)
- 목적: AWS EC2와 Azure VM의 성능·가격 비교 자료 및 Azure 도입 특장점 제공
- 대상 OS: Ubuntu, RHEL (Linux VM)
- 산출물 4종: ① Azure VM JSON ② AWS EC2 JSON ③ 비교 테이블 MD ④ 비교 PPTX

### 공통 기준 (globalRules)

- 비교 리전: Azure `Korea Central`, AWS `Asia Pacific (Seoul) ap-northeast-2`
- 과금 모델 기준: On-Demand / Pay-As-You-Go, Linux OS, 통화 USD
- 대상 VM 제품군(고객 Linux 워크로드 중심):
  - 범용(General Purpose): Azure D-series(Dsv5/Dasv5) ↔ AWS m-series(m6i/m7i)
  - 컴퓨팅 최적화(Compute Optimized): Azure F-series(Fsv2) ↔ AWS c-series(c6i/c7i)
  - 메모리 최적화(Memory Optimized): Azure E-series(Esv5) ↔ AWS r-series(r6i/r7i)
  - GPU(선택): Azure NC-series ↔ AWS G/P-series (기존 `10. VM별상세스펙.json` 활용)
- 모든 수치 데이터는 출처 URL(`source_url`)을 JSON과 MD에 명시한다.
- 가격은 수집 시점을 `captured_at`(YYYY-MM-DD)으로 기록하고, "참고용·변동 가능" 고지를 포함한다.
- 산출물 경로: 케이스 `plan/update/20260615-1/` 및 `Share/` 디렉토리.
- 기존 사용자 파일(특히 `Share/` 내 검수본)을 덮어쓰지 않는다.

---

## 1. 항목 1 — Azure VM 정보 수집 → JSON

### 1.1 목표

Azure에서 Linux 워크로드에 적합한 VM 크기의 스펙·가격을 수집해 구조화된 JSON으로 생성한다.

### 1.2 상세 구현

1. 데이터 소스 우선순위
   - 1순위: Azure Retail Prices API (`https://prices.azure.com/api/retail/prices`) — 가격(Linux, Korea Central, Consumption).
   - 2순위: Azure VM sizes 공식 문서(learn.microsoft.com) — vCPU/메모리/스토리지/네트워크 스펙.
   - 보조: 기존 `plan/10. VM별상세스펙.json`(GPU 계열 스펙) 재사용.
2. 수집 대상 크기(예시, 각 제품군 대표 3~4개)
   - 범용: `Standard_D2s_v5`, `Standard_D4s_v5`, `Standard_D8s_v5`, `Standard_D16s_v5`
   - 컴퓨팅: `Standard_F2s_v2`, `Standard_F4s_v2`, `Standard_F8s_v2`, `Standard_F16s_v2`
   - 메모리: `Standard_E2s_v5`, `Standard_E4s_v5`, `Standard_E8s_v5`, `Standard_E16s_v5`
3. 각 크기별 수집 필드
   - `name`, `family`, `category`, `vcpus`, `memory_gib`, `processor`,
     `temp_storage_gib`, `max_data_disks`, `max_uncached_iops`,
     `network_bandwidth_gbps`, `accelerated_networking`,
     `linux_payg_usd_per_hour`, `region`, `os`, `source_url`, `captured_at`
4. OS 지원 메타: Ubuntu/RHEL 엔도스 배포판 지원 여부 및 RHEL Azure Hybrid Benefit 적용 가능성을 `os_support` 객체로 기록.
5. 결측치 처리: 특정 필드를 못 구하면 `null`로 두고 `notes`에 사유 기록(추정값 금지).

### 1.3 산출물 (doneWhen)

- `plan/update/20260615-1/data/azure-vm-specs.json` 생성.
- 위 12개 크기가 모두 포함되고, 각 항목에 `source_url`·`captured_at` 존재.
- JSON 유효성 검증 통과(파싱 에러 없음).

---

## 2. 항목 2 — AWS EC2 정보 수집 → JSON

### 2.1 목표

Azure 비교군과 동급인 AWS EC2 인스턴스의 스펙·가격을 수집해 동일 스키마 JSON으로 생성한다.

### 2.2 상세 구현

1. 데이터 소스 우선순위
   - 1순위: AWS Price List Bulk API(공개, 인증 불필요)
     `https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-northeast-2/index.json` 또는 region index.
   - 2순위: AWS EC2 Instance Types 공식 문서 — vCPU/메모리/네트워크/스토리지.
   - 보조: `https://instances.vantage.sh/` 형식의 공개 사양 표(출처 명시).
2. 수집 대상 인스턴스(Azure 매핑 기준)
   - 범용: `m6i.large`, `m6i.xlarge`, `m6i.2xlarge`, `m6i.4xlarge`
   - 컴퓨팅: `c6i.large`, `c6i.xlarge`, `c6i.2xlarge`, `c6i.4xlarge`
   - 메모리: `r6i.large`, `r6i.xlarge`, `r6i.2xlarge`, `r6i.4xlarge`
3. 각 인스턴스별 수집 필드(Azure JSON과 동일 스키마 정렬)
   - `name`, `family`, `category`, `vcpus`, `memory_gib`, `processor`,
     `instance_storage`, `ebs_optimized`, `max_ebs_iops`,
     `network_bandwidth_gbps`, `enhanced_networking`,
     `linux_ondemand_usd_per_hour`, `region`, `os`, `source_url`, `captured_at`
4. OS 지원 메타: Ubuntu/RHEL AMI 지원 및 RHEL 과금 방식(시간당 추가 요금 vs Azure 모델) 비교용 메모.
5. 결측치 처리: 항목 1과 동일 규칙.

### 2.3 산출물 (doneWhen)

- `plan/update/20260615-1/data/aws-ec2-specs.json` 생성.
- Azure 12개 크기와 1:1 매핑 가능한 12개 인스턴스 포함.
- 각 항목 `source_url`·`captured_at` 존재, JSON 유효성 검증 통과.

---

## 3. 항목 3 — 비교 테이블 MD 작성

### 3.1 목표

항목 1·2 JSON을 입력으로 성능·가격 비교 테이블과 해설을 담은 마크다운 문서를 생성한다.

### 3.2 상세 구현

1. 매핑 테이블: Azure 크기 ↔ AWS 인스턴스를 (vCPU, 메모리) 동급 기준으로 페어링.
2. 성능 비교 섹션(제품군별 테이블)
   - 컬럼: vCPU / 메모리(GiB) / 프로세서 / 네트워크(Gbps) / 최대 IOPS / 가속 네트워킹.
3. 가격 비교 섹션(제품군별 테이블)
   - 컬럼: Linux On-Demand($/h) / 월 환산(730h, $) / 동급 대비 차이(%).
   - 1yr/3yr 약정(Azure Reserved / Savings Plan vs AWS RI / Savings Plans) 개념 비교 행 포함.
4. Linux/OS 비교 섹션
   - Ubuntu 지원, RHEL 이미지·구독 모델, Azure Hybrid Benefit for Linux(RHEL/SUSE) 적용 조건.
5. Azure 도입 특장점 요약 섹션
   - Microsoft 생태계 통합, 하이브리드(Arc/Hybrid Benefit), 보안·컴플라이언스, 글로벌 인프라, 비용 관리, 마이그레이션 지원.
6. 고지/출처 섹션: `captured_at`, 리전, 과금 가정, 참조 URL 목록.

### 3.3 산출물 (doneWhen)

- `plan/update/20260615-1/comparison.md` 생성.
- 성능·가격·OS·특장점 섹션 모두 포함, 모든 표 셀이 JSON 데이터와 일치.
- 출처 URL 및 수집 시점 명시.

---

## 4. 항목 4 — 비교 PPTX 생성

### 4.1 목표

비교 테이블 MD를 기반으로 고객 브리핑용 PPTX를 생성한다.

### 4.2 상세 구현

1. 도구: Python `python-pptx` (워크스페이스 `Sandbox/`에 기존 스크립트 패턴 존재).
2. 슬라이드 구성(안)
   1. 표지: "AWS EC2 vs Azure VM 비교" + 고객/날짜.
   2. Executive Summary: 핵심 메시지 3~4개.
   3. 비교 범위·기준: 리전, 제품군, 과금 가정.
   4. 범용 제품군 성능/가격 비교 표.
   5. 컴퓨팅 최적화 비교 표.
   6. 메모리 최적화 비교 표.
   7. Linux(Ubuntu/RHEL) 지원 및 Azure Hybrid Benefit.
   8. Azure 도입 특장점.
   9. 출처·고지·다음 단계(Next Steps).
3. 스타일: 한국어 본문, 제품/서비스명은 영문 유지, 표는 가독성 위주.
4. 생성 스크립트는 `plan/update/20260615-1/build_pptx.py`로 저장(재현 가능).

### 4.3 산출물 (doneWhen)

- `plan/update/20260615-1/build_pptx.py` 및 결과 `AWS EC2 vs Azure VM 비교.pptx` 생성.
- 슬라이드가 비교 MD 내용과 일치하고 파일이 정상 열림.

---

## 5. 실행 순서 및 다음 단계

1. 본 `master_plan.md` 확인.
2. `2_json_prompt.md` 실행 → `plan/update/20260615-1/*.json` 항목별 분할(00-index 포함).
3. `3_implementation-checklist_prompt.md` 실행 → `implementation-checklist.md`.
4. `4_excute_prompt.md` 실행 → `excute.md`.
5. `5_validation_prompt.md` 실행 → 실제 구현·검증 후 `validation.md`.

### 위험 / 확인 필요

- AWS/Azure 가격 API는 외부 네트워크 호출이 필요하며, 수집량에 따라 시간이 소요될 수 있다(실행 전 확인).
- 가격은 변동되므로 수집 시점 기준 "참고용"으로 표기한다.
- RHEL 과금/Hybrid Benefit 적용 조건은 고객 구독 상태에 따라 달라지므로 일반 가이드로 한정한다.
- 본 자료는 플랫폼·기술 비교 중심이며, 정식 TCO/상용 제안은 범위 외(note.md Out of scope 일치).

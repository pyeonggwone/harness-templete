# validation.md — 20260615-1 검증 결과

- 케이스: 2606020030000318 (AWS vs MS Azure 비교 자료 요청)
- 검증 일시: 2026-06-15
- 입력: `implementation-checklist.md`, `plan/update/20260615-1/*.json`
- 결과: **전 항목 구현·검증 완료 (100%)**

## 1. 항목별 검증 결과

| 항목 | 산출물 | 상태 | 진행률 |
|---|---|---|---|
| 01 Azure VM JSON | `data/azure-vm-specs.json` | 완료 | 100% |
| 02 AWS EC2 JSON | `data/aws-ec2-specs.json` | 완료 | 100% |
| 03 비교 테이블 MD | `comparison.md` | 완료 | 100% |
| 04 비교 PPTX | `AWS EC2 vs Azure VM 비교.pptx` | 완료 | 100% |

## 2. 검증 근거

### 01 Azure VM JSON
- Azure Retail Prices API에서 Korea Central·Linux·Consumption 가격을 실수집(예: D2s_v5 $0.118/h).
- 범용(Dsv5) / 컴퓨팅(Fsv2) / 메모리(Esv5) 각 4개 = 12개 크기 포함.
- 각 항목에 `source_url`, `captured_at(2026-06-15)` 기록. `os_support`에 Ubuntu/RHEL/AHB 메모 포함.
- `build_pptx.py` 실행 시 `json.loads`로 정상 파싱됨 → JSON 유효성 확인.

### 02 AWS EC2 JSON
- ap-northeast-2·Linux·On-Demand 4자리 원값(ec2.shop): m6i.large 0.1188, c6i.large 0.0967, r6i.large 0.1521 (2026-06-15).
- Azure 12개 크기와 1:1 매핑되는 m6i/c6i/r6i 각 4개 = 12개 인스턴스 포함.
- 상위 크기(xlarge~4xlarge) 단가는 large 4자리 원값의 **정확한 vCPU 배수**로 산출(metadata notes 명시).
- ⚠ 가격 정정: 초기 Vantage 3자리 표시값(0.1188→0.118)을 써 "Azure와 0% 동일"로 잘못 적었고, ec2.shop 4자리 원값·독립 교차검증으로 **AWS가 약 0.07~0.73% 높음**으로 정정.
- 각 항목에 `source_url`, `captured_at`, `os_support` 기록. JSON 정상 파싱.

### 03 비교 테이블 MD
- 구조(11개 섹션): 비교기준 → **카테고리 전체 맵(8대)** → **프로세서 옵션(Intel/AMD/ARM)** → 핵심 매핑 → 성능 상세 → 가격 → **기타 카테고리(버스터블/대용량메모리/스토리지/GPU/HPC)** → 할인·약정 → Linux/RHEL → 특장점 → 출처.
- 성능 상세(§5): CPU/컴퓨트(마이크로아키텍처·클럭·vCPU:코어·CoreMark), 크기별 사양, 디스크 IOPS/처리량(MB/s)·캐시 계층.
- 프로세서 가격(범용 2vCPU): Intel D2s_v5 0.1180 vs m6i.large 0.1188(AWS +0.68%), AMD D2as_v5 0.1060 / m6a.large는 Seoul 미확인(null), ARM m7g.large 0.1003 / Azure Ampere는 KR 미제공.
- 표 수치는 양 JSON·vm-category-map.json과 일치. 핵심 결론: **정가는 매우 근접하나 동일하지 않음(AWS가 범용·컴퓨팅 약 0.7%, 메모리 약 0.07% 높음), AMD 약 10% 저렴, ARM 가성비는 AWS Graviton이 현재 성숙**.

### 04 비교 PPTX
- `build_pptx.py` 실행 성공, 출력 `AWS EC2 vs Azure VM 비교.pptx` 생성.
- 콘솔 출력 `slides: 19` 로 19슬라이드 확인. python-pptx 1.0.2 / Python 3.14.4(.venv) 사용.
- 구성: 표지·Exec Summary·기준·**카테고리 전체 맵**·**프로세서 옵션**·성능(CPU·디스크)·범용/컴퓨팅/메모리 가격·**버스터블·대용량메모리·스토리지·GPU·HPC**·할인·약정·Linux/RHEL·특장점·출처.
- PowerPoint COM으로 핵심 슬라이드(카테고리맵/프로세서/GPU/할인) PNG 렌더링 시각 확인 → 표·각주 겹침 없음. 시간당 단가 3자리 표기($0.118/$0.106/$0.100).
- 한국어 본문 + 제품/서비스명 영문 유지.

## 3. 고지 / 데이터 한계

- 가격은 2026-06-15 수집 기준 **참고용**이며 구독·계약·환율에 따라 변동될 수 있음.
- **가격 "동일" 주장 정정**: 초기 "Azure=AWS 0% 동일"은 Vantage 3자리 반올림 표시값을 쓴 오류였음. ec2.shop 4자리 원값으로 재검증 결과 실제는 **AWS가 범용·컴퓨팅 약 0.68/0.73%, 메모리 약 0.07% 높음**. "메우 근접하나 동일은 아님"이 정확.
- Azure 가격은 Retail Prices API 원값(정확), AWS는 ec2.shop 4자리 원값. 두 소스는 독립적.
- **ARM 옵션**: Azure Ampere(Dpsv5/Epsv5)는 Korea Central 미제공(Retail Prices API Count=0). AWS Graviton은 한국 리전 제공(m7g.large 0.1003).
- **AWS AMD(m6a.large)**: 2026-06-15 ec2.shop ap-northeast-2 조회에서 결과 미확인 → 가용성·정가 별도 확인 필요(JSON aws_usd_h=null 처리).
- 기타 카테고리(대용량메모리/스토리지/GPU/HPC)는 시리즈 매핑·사양·포지셔닝 중심(가격 정밀 비교는 핵심 3카테고리+프로세서 옵션).
- AWS 상위 크기 단가는 검증된 base(large) 4자리 원값 × 정확한 vCPU 배수.
- IOPS는 Azure(지속)·AWS(버스트 최대) 측정 기준 상이로 직접 비교는 참고용.

## 4. 산출물 경로

- `plan/update/20260615-1/data/azure-vm-specs.json`
- `plan/update/20260615-1/data/aws-ec2-specs.json`
- `plan/update/20260615-1/data/vm-category-map.json` (전체 카테고리/프로세서 매핑, AMD/Graviton 가격)
- `plan/update/20260615-1/comparison.md`
- `plan/update/20260615-1/build_pptx.py`
- `plan/update/20260615-1/AWS EC2 vs Azure VM 비교.pptx`

## 5. 결론

요구사항 4개 항목(Azure VM JSON / AWS EC2 JSON / 비교 MD / 비교 PPTX) 모두 실데이터 기반으로 구현·검증 완료.
커버리지 확장: 3개 시리즈 → **8대 카테고리 + Intel/AMD/ARM 프로세서 옵션**, PPTX 9→11→19슬라이드. 주요 슬라이드 시각 렌더링 검증 완료.
가격 정확성: 초기 "정가 0% 동일" 오류를 ec2.shop 4자리 원값 독립 교차검증으로 정정 → **AWS가 약 0.07~0.73% 높음(근접하나 동일 아님)**. JSON·MD·PPTX 전부 반영.

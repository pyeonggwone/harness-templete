# AWS EC2 vs Azure VM 비교 (Linux)

> 케이스 2606020030000318 · 고객사 삼양식품 · 작성일 2026-06-15
> 대상 OS: Ubuntu / RHEL (Linux) · 통화: USD

## 1. 비교 기준

- Azure 리전: **Korea Central** / AWS 리전: **Asia Pacific (Seoul) ap-northeast-2**
- 과금 모델: Azure 종량제(Consumption) vs AWS On-Demand, **Linux** OS 기준
- 가격 수집 시점: **2026-06-15** (참고용, 변동 가능)
- 가격 출처: Azure Retail Prices API / AWS Price List(EC2Instances.info 경유)
- 커버리지: AWS EC2·Azure VM의 **전체 카테고리**(버스터블·범용·컴퓨팅·메모리·대용량메모리·스토리지·GPU·HPC) 포괄. 가격 정밀 비교는 고객 Linux 핵심 카테고리(범용·컴퓨팅·메모리) 중심

## 2. VM 카테고리 전체 맵

AWS EC2와 Azure VM의 주요 카테고리·시리즈 매핑입니다.

| 카테고리 | Azure 시리즈 | AWS 패밀리 | 프로세서 | 주요 용도 |
|---|---|---|---|---|
| 버스터블 | B-series (Bs, Bsv2) | T-series (t3, t3a, t4g) | Intel/AMD/ARM | 가변 부하, 개발/테스트, 소규모 웹 |
| 범용 | Dsv5, Dasv5, Dpsv5¹ | M6i/M7i, M6a/M7a, M6g/M7g | Intel/AMD/ARM | 웹·앱 서버, 중소 DB, 컨테이너 |
| 컴퓨팅 최적화 | Fsv2, FX | C6i/C7i, C6a/C7a, C6g/C7g | Intel/AMD/ARM | 배치, 게임 서버, 고트래픽 웹 |
| 메모리 최적화 | Esv5, Easv5, Epsv5¹ | R6i/R7i, R6a/R7a, R6g/R7g | Intel/AMD/ARM | 대형 DB, 인메모리 캐시, 분석 |
| 대용량 메모리 | M, Mv2, Msv3 | X2idn/X2iedn, u-series | Intel | SAP HANA, 초대형 인메모리 DB |
| 스토리지 최적화 | Lsv3, Lasv3 | I3/I4i, Im4gn, D3 | Intel/AMD/ARM | NoSQL, DW, 대용량 로컬 NVMe |
| GPU/가속 | NC, ND, NV, NG | P4/P5, G5/G6, Inf, Trn | NVIDIA(+AWS 자체) | AI 학습/추론, 렌더링, HPC |
| HPC | HB/HBv3/HBv4, HC, HX | Hpc6a, Hpc7g, Hpc7a | AMD/Intel/ARM | CFD, 기상, 분자동역학, EDA |

> ¹ Azure Ampere ARM(Dpsv5/Epsv5)은 2026-06-15 기준 Korea Central 미제공(일부 리전 한정). ARM 옵션은 현재 AWS Graviton이 한국 리전에서 더 성숙합니다.

## 3. 프로세서 옵션 비교 (Intel / AMD / ARM)

| 프로세서 | Azure | AWS | 포지셔닝 |
|---|---|---|---|
| Intel | Dsv5/Esv5/Fsv2 (Xeon Ice Lake) | M6i/C6i/R6i (Xeon Ice Lake) | 양사 광범위, 정가 근접(AWS 약 0.7%↑, 동일 아님), 검증 워크로드 호환 |
| AMD | Dasv5/Easv5 (EPYC Milan) | M6a/C6a/R6a (EPYC Milan) | 양사 제공, Intel 대비 약 10% 저렴(가성비) |
| ARM | Cobalt 100 / Dpsv5 — Korea Central 미제공 | Graviton2/3 (M6g/M7g) — 한국 리전 제공 | ARM 가성비는 현재 AWS Graviton이 성숙 |

### 3.1 프로세서별 가격 (범용 2 vCPU / 8 GiB, Linux On-Demand)

| 프로세서 | Azure VM | Azure $/h | AWS 인스턴스 | AWS $/h |
|---|---|---|---|---|
| Intel | Standard_D2s_v5 | 0.1180 | m6i.large | 0.1188 |
| AMD | Standard_D2as_v5 | 0.1060 | m6a.large | 별도 확인² |
| ARM | (Korea Central 미제공) | — | m7g.large (Graviton3) | 0.1003 |

> Intel: Azure 0.1180 vs AWS 0.1188 → AWS 약 **+0.68%**(근접하나 동일 아님). Azure=Retail Prices API 원값, AWS=ec2.shop 4자리 원값.
> ² m6a.large(AMD)는 2026-06-15 ec2.shop ap-northeast-2 조회에서 결과 미확인 → 가용성·정가 별도 확인 필요. Azure AMD(D2as_v5 0.106)는 API 원값로 Intel 대비 약 10% 저렴.
> AWS Graviton3(m7g.large 0.1003)는 CoreMark 51,659로 Intel(m6i 약 35,055) 대비 높고 정가도 저렴 → ARM 가성비는 AWS의 현재 강점. Azure는 Cobalt 100 ARM을 확대 중이며 Intel/AMD 옵션이 풍부.

## 4. 핵심 카테고리 크기 매핑 (동급 사양)

범용·컴퓨팅·메모리 최적화를 동일 vCPU·메모리 기준으로 1:1 매핑했습니다(Intel 기준).

| 구분 | Azure VM | AWS EC2 | vCPU | 메모리(GiB) |
|---|---|---|---|---|
| 범용 | Standard_D2s_v5 | m6i.large | 2 | 8 |
| 범용 | Standard_D4s_v5 | m6i.xlarge | 4 | 16 |
| 범용 | Standard_D8s_v5 | m6i.2xlarge | 8 | 32 |
| 범용 | Standard_D16s_v5 | m6i.4xlarge | 16 | 64 |
| 컴퓨팅 | Standard_F2s_v2 | c6i.large | 2 | 4 |
| 컴퓨팅 | Standard_F4s_v2 | c6i.xlarge | 4 | 8 |
| 컴퓨팅 | Standard_F8s_v2 | c6i.2xlarge | 8 | 16 |
| 컴퓨팅 | Standard_F16s_v2 | c6i.4xlarge | 16 | 32 |
| 메모리 | Standard_E2s_v5 | r6i.large | 2 | 16 |
| 메모리 | Standard_E4s_v5 | r6i.xlarge | 4 | 32 |
| 메모리 | Standard_E8s_v5 | r6i.2xlarge | 8 | 64 |
| 메모리 | Standard_E16s_v5 | r6i.4xlarge | 16 | 128 |

## 5. 성능 비교 (상세)

### 5.1 CPU / 컴퓨트 성능

| 항목 | Azure (Dsv5 / Esv5 / Fsv2) | AWS (m6i / c6i / r6i) |
|---|---|---|
| 마이크로아키텍처 | Intel Ice Lake | Intel Ice Lake |
| 프로세서 | Xeon Platinum 8370C (Dsv5/Esv5), Xeon Ice Lake/Cascade Lake (Fsv2) | Xeon 8375C |
| 올코어 터보 | 최대 약 3.5 GHz | 3.5 GHz |
| vCPU : 물리코어 | 2 : 1 (하이퍼스레딩) | 2 : 1 (하이퍼스레딩) |
| 가속 네트워킹 | 지원 (Accelerated Networking) | 지원 (Enhanced Networking / ENA) |
| CPU 벤치마크 (CoreMark, 2 vCPU, 참고) | 동일 Ice Lake 실리콘으로 동급 성능 기대* | m6i.large 35,055 / c6i.large 35,321 / r6i.large 36,253 |

> *CoreMark 출처: EC2Instances.info(Vantage). Azure 동급 크기의 CoreMark는 공개 소스에 미제공이나, 양사 모두 동일 Intel Ice Lake 세대·동일 vCPU:코어 비율(2:1)이므로 vCPU당 연산 성능은 사실상 동급으로 평가됩니다.

### 5.2 크기별 사양 (vCPU / 메모리 / 네트워크)

| 사양 | Azure VM | 네트워크 | AWS EC2 | 네트워크 |
|---|---|---|---|---|
| 2 vCPU | D2s_v5 / E2s_v5 / F2s_v2 | 최대 12.5 Gbps | m6i/r6i/c6i.large | 최대 12.5 Gbps |
| 4 vCPU | D4s_v5 / E4s_v5 / F4s_v2 | 최대 12.5 Gbps | *.xlarge | 최대 12.5 Gbps |
| 8 vCPU | D8s_v5 / E8s_v5 / F8s_v2 | 최대 12.5 Gbps | *.2xlarge | 최대 12.5 Gbps |
| 16 vCPU | D16s_v5 / E16s_v5 / F16s_v2 | 최대 12.5 Gbps | *.4xlarge | 최대 12.5 Gbps |

> 양사 모두 해당 크기 구간에서 "최대 12.5 Gbps" 등급이며, 소형 크기는 버스트(공유) 기반, 상위 크기로 갈수록 지속 대역폭이 보장됩니다.

### 5.3 디스크(스토리지) 성능 — 기준 크기(2 vCPU) 상세

| 항목 | Azure D2s_v5 / E2s_v5 | Azure F2s_v2 | AWS *.large (m6i/c6i/r6i) |
|---|---|---|---|
| 로컬 임시 디스크 | 없음 | 16 GiB (캐시 디스크 32 GiB) | 없음 (EBS 전용) |
| 비캐시(원격) 디스크 IOPS | 3,750 | 3,200 | 기준 3,600 / 최대 40,000 |
| 비캐시 디스크 처리량 | 85 MB/s | 48 MB/s | 기준 81 MB/s / 최대 1,250 MB/s |
| 캐시 디스크 IOPS | 9,000 | 4,000 | (해당 없음, EBS 단일 계층) |
| 캐시 디스크 처리량 | 125 MB/s | 32 MB/s | (해당 없음) |

> 기준 크기(2 vCPU)에서 **지속(보장) 디스크 성능은 양사 동급**입니다(Azure 비캐시 3,750 IOPS·85 MB/s ↔ AWS 기준 3,600 IOPS·81 MB/s).
> AWS의 "최대 40,000 IOPS / 1,250 MB/s"는 인스턴스의 EBS 상한값으로, 프로비저닝된 IOPS 볼륨을 다수 연결할 때 도달하는 버스트 한도입니다.
> Azure는 호스트 캐싱(Premium SSD) 사용 시 캐시 계층에서 추가 IOPS(9,000)를 제공해 읽기 위주 워크로드에 유리합니다.

### 5.4 크기별 비캐시 디스크 IOPS (지속 한도)

| 사양 | Azure Dsv5 | Azure Esv5 | Azure Fsv2 | AWS *.large~4xlarge |
|---|---|---|---|---|
| 2 vCPU | 3,750 | 3,750 | 3,200 | 기준 3,600 / 최대 40,000 |
| 4 vCPU | 6,400 | 6,400 | 6,400 | 크기 비례 증가 / 최대 40,000 |
| 8 vCPU | 12,800 | 12,800 | 12,800 | 크기 비례 증가 / 최대 40,000 |
| 16 vCPU | 25,600 | 25,600 | 25,600 | 크기 비례 증가 / 최대 40,000 |

> Azure 수치는 VM 크기별 비캐시 디스크 IOPS 상한(공식 문서). AWS는 인스턴스가 EBS에서 낼 수 있는 IOPS로, 상위 크기일수록 기준선이 높아지고 상한은 40,000입니다.
> IOPS는 Azure(VM별 지속 한도)와 AWS(기준선~버스트 상한) 측정 기준이 달라 직접 수치 비교는 참고용이며, **실제 디스크 성능은 연결한 디스크(Azure Managed Disk / AWS EBS)의 종류·크기에 더 크게 좌우**됩니다.

## 6. 가격 비교 (Linux On-Demand)

월 환산 = 시간당 단가 × 730시간.

### 6.1 범용

| vCPU/메모리 | Azure $/h | AWS $/h | Azure $/월 | AWS $/월 | 차이 |
|---|---|---|---|---|---|
| 2 / 8 | 0.1180 | 0.1188 | 86.14 | 86.72 | AWS +0.68% |
| 4 / 16 | 0.2360 | 0.2376 | 172.28 | 173.45 | AWS +0.68% |
| 8 / 32 | 0.4720 | 0.4752 | 344.56 | 346.90 | AWS +0.68% |
| 16 / 64 | 0.9440 | 0.9504 | 689.12 | 693.79 | AWS +0.68% |

### 6.2 컴퓨팅 최적화

| vCPU/메모리 | Azure $/h | AWS $/h | Azure $/월 | AWS $/월 | 차이 |
|---|---|---|---|---|---|
| 2 / 4 | 0.0960 | 0.0967 | 70.08 | 70.59 | AWS +0.73% |
| 4 / 8 | 0.1920 | 0.1934 | 140.16 | 141.18 | AWS +0.73% |
| 8 / 16 | 0.3840 | 0.3868 | 280.32 | 282.36 | AWS +0.73% |
| 16 / 32 | 0.7680 | 0.7736 | 560.64 | 564.73 | AWS +0.73% |

### 6.3 메모리 최적화

| vCPU/메모리 | Azure $/h | AWS $/h | Azure $/월 | AWS $/월 | 차이 |
|---|---|---|---|---|---|
| 2 / 16 | 0.1520 | 0.1521 | 110.96 | 111.03 | AWS +0.07% |
| 4 / 32 | 0.3040 | 0.3042 | 221.92 | 222.07 | AWS +0.07% |
| 8 / 64 | 0.6080 | 0.6084 | 443.84 | 444.13 | AWS +0.07% |
| 16 / 128 | 1.2160 | 1.2168 | 887.68 | 888.26 | AWS +0.07% |

> 출처: Azure = Retail Prices API 원값(정확), AWS = ec2.shop 4자리 원값. 월 환산 = 시간당 × 730h.

> 핵심: 동급 사양 기준 양사 정가는 **매우 근접하나 정확히 동일하지는 않습니다**. 2026-06-15 원값 기준 AWS Seoul이 Azure Korea Central 대비 범용·컴퓨팅 약 **+0.7%**, 메모리 약 **+0.07%** 높습니다(경쟁적 근접).
> 앞서 "정가 동일(0%)"로 보였던 것은 Vantage 표시값이 3자리 반올림(0.1188→0.118)되었기 때문이며, ec2.shop 4자리 원값으로 재검증해 정정했습니다.
> 이 차이(0.1~0.7%)는 환율·시점에 따라 무시할 수준이며, 실질 비용 격차는 여전히 **할인 프로그램·라이선스 혜택·운영 효율**에서 크게 발생합니다.

## 7. 카테고리별 비교 (버스터블 · 대용량메모리 · 스토리지 · GPU · HPC)

핵심 3개 카테고리(범용·컴퓨팅·메모리) 외 나머지 카테고리는 시리즈 매핑·사양·포지셔닝 중심으로 정리합니다.

### 7.1 버스터블 (Burstable)

| 항목 | Azure B-series | AWS T-series |
|---|---|---|
| 시리즈 | Bs, Bsv2 | t3, t3a(AMD), t4g(Graviton) |
| 모델 | CPU 크레딧 누적/소진 | CPU 크레딧 누적/소진 |
| 프로세서 | Intel / AMD | Intel / AMD / ARM(t4g) |
| 용도 | 개발/테스트, 소규모 웹, 간헐 부하 | 동일 |

> 평시 저부하 + 순간 버스트 워크로드에 비용 효율적. 양사 모두 크레딧 기반으로 동작 방식이 유사합니다.

### 7.2 대용량 메모리 (Large Memory / SAP)

| 항목 | Azure | AWS |
|---|---|---|
| 시리즈 | M, Mv2, Msv3/Mdsv3 | X2idn/X2iedn, u-series (High Memory) |
| 최대 메모리 | 약 4 TiB(Mv2 최대 ~16 TiB) | u-series 최대 24~32 TiB |
| 프로세서 | Intel | Intel |
| 인증 | SAP HANA 인증 | SAP HANA 인증 |
| 용도 | 대형 SAP HANA, 대규모 인메모리 DB, ERP | 동일 |

> 양사 모두 TB급 단일 인스턴스 스케일업과 SAP 인증을 제공합니다.

### 7.3 스토리지 최적화 (Storage Optimized)

| 항목 | Azure | AWS |
|---|---|---|
| 시리즈 | Lsv3(Intel), Lasv3(AMD) | I3/I4i(Intel), Im4gn/Is4gen(Graviton), D3(HDD) |
| 로컬 디스크 | 로컬 NVMe SSD | 로컬 NVMe SSD (D3는 HDD) |
| 용도 | NoSQL(Cassandra/MongoDB), DW, 로그/검색 인덱스 | 동일 |

> 고IOPS 로컬 NVMe 제공. 데이터 영속성은 관리 디스크/EBS 등 별도 계층으로 보완하는 것이 권장됩니다.

### 7.4 GPU / 가속 (Accelerated)

| 워크로드 | Azure | AWS |
|---|---|---|
| 대규모 학습 | ND (A100/H100/H200, 8 GPU) | P4/P5 (A100/H100) |
| 일반 학습/추론 | NC (A100/H100/T4) | G5/G6 (A10G/L4) |
| 시각화/렌더링 | NV | G5/G4dn |
| 자체 가속기 | — | Inf(Inferentia), Trn(Trainium) |

> Azure는 NVIDIA A100/H100/H200을 폭넓게 제공하며 대규모 분산 학습(InfiniBand)에 강합니다. AWS는 자체 실리콘(Inferentia/Trainium)으로 추론·학습 비용 옵션을 추가 제공합니다.
> Azure GPU 시리즈 상세 사양은 별도 데이터(`10. VM별상세스펙.json`)에 수집되어 있습니다.

### 7.5 HPC (High Performance Computing)

| 항목 | Azure | AWS |
|---|---|---|
| 시리즈 | HB/HBv3/HBv4(AMD EPYC), HC(Intel), HX | Hpc6a(AMD), Hpc7g(Graviton), Hpc7a(AMD) |
| 인터커넥트 | InfiniBand (NDR/HDR) | EFA (Elastic Fabric Adapter) |
| 용도 | CFD, 기상예측, 분자동역학, EDA, 크래시 시뮬레이션 | 동일 |

> 양사 모두 고속 RDMA 인터커넥트로 MPI 기반 대규모 병렬 워크로드를 스케일아웃합니다.

## 8. 할인·약정 프로그램 비교

| 레버 | AWS | Azure |
|---|---|---|
| 약정 할인 | Reserved Instances (1·3년), Savings Plans | Reserved VM Instances (1·3년), Savings Plans |
| 유휴 용량 할인 | Spot Instances | Spot VM |
| 라이선스 혜택 | (RHEL은 시간당 라이선스 가산) | **Azure Hybrid Benefit** (적격 RHEL/SUSE 구독 재사용, Windows Server/SQL 포함) |
| 1년 약정 예시(범용 2vCPU) | m6i.large 약 $0.077/h | Reserved VM Instance 동급 제공(별도 견적) |
| 3년 약정 예시(범용 2vCPU) | m6i.large 약 $0.053/h | Reserved VM Instance 동급 제공(별도 견적) |

> AWS RI 단가는 수집값(참고용). Azure Reserved/Savings 단가는 구독·기간에 따라 산정되므로 별도 견적이 필요합니다.
> **Azure Hybrid Benefit for Linux**는 적격 RHEL/SUSE 구독 보유 고객이 컴퓨팅 비용을 절감할 수 있는 Azure 고유 레버입니다.

## 9. Linux (Ubuntu / RHEL) 지원

| 항목 | AWS EC2 | Azure VM |
|---|---|---|
| Ubuntu | Canonical Ubuntu Server AMI (LTS) | Canonical Ubuntu Server 엔도스 이미지 (LTS) |
| RHEL | RHEL AMI 제공, 시간당 라이선스 가산 모델 | RHEL 엔도스 이미지(PAYG/BYOS), Red Hat Cloud Access |
| RHEL 비용 최적화 | 별도 약정/Savings 적용 | **Azure Hybrid Benefit for Linux**로 적격 구독 재사용 가능 |
| 통합 관리 | Systems Manager | Azure Arc, Update Manager, RHEL 통합 가이드 |

- Azure는 Red Hat과의 통합 지원(공동 지원, RHEL 워크로드 가이드)과 Hybrid Benefit을 제공합니다.
- 참조: https://learn.microsoft.com/azure/virtual-machines/workloads/redhat/overview

## 10. Azure 도입 특장점 요약

1. **가격 근접 + 추가 절감 레버**: 동급 정가는 AWS와 매우 근접(AWS가 약 0.1~0.7% 높음, 동일은 아님)하면서, Azure Hybrid Benefit(RHEL/SUSE/Windows) 등으로 추가 절감 여지.
2. **Microsoft 생태계 통합**: Entra ID, Microsoft 365, Defender for Cloud, Sentinel 등과 native 연계.
3. **하이브리드/멀티클라우드**: Azure Arc로 온프레미스·타 클라우드 VM까지 단일 거버넌스.
4. **보안·컴플라이언스**: Defender for Cloud 기본 통합, 광범위한 규정 준수 인증.
5. **글로벌 인프라 + 한국 리전**: Korea Central/South 이중 리전, 가용성 영역 제공.
6. **마이그레이션 지원**: Azure Migrate, Cloud Adoption Framework, Well-Architected Framework.

## 11. 출처 및 고지

- 가격 수집 시점: 2026-06-15 (참고용, 실제 청구가는 구독/계약/환율에 따라 달라질 수 있음)
- Azure 가격: Azure Retail Prices API (Korea Central, Linux, Consumption) — 원값 정확
- AWS 가격: **ec2.shop** (AWS Price List 기반, 4자리 원값, ap-northeast-2, Linux, On-Demand). Vantage는 3자리 반올림 표시라 교차검증용으로만 참고
- ⚠ 가격 "동일(0%)" 정정: 초기에 Vantage 3자리 표시값(0.1188→0.118)을 그대로 써 "0% 동일"로 잘못 적었으며, ec2.shop 4자리 원값으로 재검증 결과 AWS가 범용·컴퓨팅 약 0.7%, 메모리 약 0.07% 높음으로 정정함
- 스펙: Azure VM sizes 문서 / AWS EC2 Instance Types 문서
- 카테고리/프로세서 매핑: `data/vm-category-map.json` (Graviton m7g 0.1003 포함, AWS AMD m6a는 Seoul 미확인)
- ARM 참고: Azure Ampere(Dpsv5)는 2026-06-15 기준 Korea Central 미제공으로 확인됨(Retail Prices API Count=0)
- 본 자료는 플랫폼·기술·정가 비교 중심이며, 정식 TCO·상용 제안은 범위 외입니다.

### 참조 링크

- https://learn.microsoft.com/azure/virtual-machines/sizes/
- https://aws.amazon.com/ec2/instance-types/
- https://learn.microsoft.com/azure/virtual-machines/linux/endorsed-distros
- https://learn.microsoft.com/azure/virtual-machines/workloads/redhat/overview
- https://learn.microsoft.com/azure/virtual-machines/linux/azure-hybrid-benefit-linux
- https://learn.microsoft.com/azure/architecture/aws-professional/services

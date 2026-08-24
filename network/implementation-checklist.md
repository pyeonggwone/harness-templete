# 20260821-1 구현 검증 체크리스트

이 체크리스트는 `.plan/network/plan/update/20260821-1/*.json`의 구현 계획을 하나의 파일에서 검증하기 위한 작업표다.
대상: network 프로덕션 하드닝(edge:443 단일 인바운드 · dev 호스트 포트 제거). 변경 범위 = `network/` 한정.

## 전체 기준

- [x] `00-index.json`의 `globalRules`·`decisions`를 확인한다.
- [x] 기존 사용자 변경 파일(verify.ps1/finalize.ps1/external.md/registry.md)을 덮어쓰지 않도록 현재 내용을 먼저 확인한다.
- [x] 항목별 JSON 계획 파일(01~04)이 모두 존재하는지 확인한다.
- [x] 구현 순서(01→02→03→04)와 의존성을 확인한다.
- [x] 변경이 `network/`로 한정되는지(모듈 compose 미편집) 확인한다.

## 01 verify.ps1 하드닝 게이트 (-Hardened)

계획 파일: `01-verify-hardened-gate.json`

- [x] `verify.ps1` 현재 6번 항목(단일 인바운드(443)) 로직을 확인한다.
- [x] `param` 블록에 `[switch]$Hardened`를 추가한다(기본 off=dev).
- [x] DryRun 점검 목록에 하드닝 항목(게시 호스트 포트=edge:443 단독)을 조건부로 추가한다.
- [x] 단일 인바운드 항목을 모드 분기한다(dev=현행 443-단독 / hardened=모든 게시 포트 열거).
- [x] hardened 판정 로직(host-published 매핑 정규식 추출, edge:443만 허용, 그 외 offender FAIL)을 구현한다.
- [x] 게시 매핑 0(전부 expose-only) 시 PASS, edge:443 부재 시 Detail 경고를 구현한다.
- [x] docker 미기동 시 전체 SKIP·exit 0(hardened 포함)을 유지한다.
- [x] doneWhen: `-Hardened -DryRun` exit 0, 하드닝 스택 PASS, dev 포트 게시 시 FAIL(offender), dev 모드 회귀 없음.

## 02 finalize.ps1 하드닝 reachability (-Hardened)

계획 파일: `02-finalize-hardened-reachability.json`

- [x] `finalize.ps1` 현재 reachability map 섹션을 확인한다.
- [x] `param` 블록에 `[switch]$Hardened`를 추가한다(기본 off).
- [x] reachability map 섹션을 모드 분기한다(dev=현행 / hardened=인바운드 edge:443 단일).
- [x] 하드닝 map에서 web:3000/grafana:3001/main-platform:3003/validation-pptx:4010/postgres:5432/typesense:8108을 내부망 전용으로 명시한다.
- [x] 하드닝 모드에서 map 출력 직후 `verify.ps1 -Hardened` 호출(DryRun이면 실행 예정 안내)을 구현한다.
- [x] 기존 1)~3) 단계(6망·edge 가입·hosts)를 모드 무관 공통 유지한다.
- [x] doneWhen: `-Hardened -DryRun` 하드닝 계획+verify 예정 출력, docker 有 시 verify 요약, dev map 회귀 없음.

## 03 external.md 하드닝 절차

계획 파일: `03-external-hardening-procedure.json`

- [x] `external.md` §1.1 dev 예외표·§4 점검 현재 내용을 확인한다.
- [x] §1.2 '프로덕션 하드닝 절차'(절차 A: 모듈 ports 제거 위임 / 절차 B: network verify·finalize 게이트)를 추가한다.
- [x] 하드닝 후 reachability(Internet—443/TLS→edge→web:3000|app-shell:4000, 그 외 내부망)를 명시한다.
- [x] §4 점검에 `verify.ps1 -Hardened → edge:443 외 게시 0(FAIL=0)` 항목을 추가한다.
- [x] dev 예외표 '하드닝 시' 열/각주를 verify 게이트와 일치하도록 정정하고 링크를 추가한다.
- [x] doneWhen: 절차 A/B 명시, §4 게이트 항목, dev 포트 목록 3파일 일치(끊긴 링크 0).

## 04 registry.md SoT 동기화

계획 파일: `04-registry-sot-sync.json`

- [x] `registry.md` §0 globalRules·§1 표·§4 현재 내용을 확인한다.
- [x] 하드닝 프로파일 문단(dev 포트 6종 → edge:443 단독, 강제=verify.ps1 -Hardened, 절차=external.md §1.2)을 추가한다.
- [x] §1 표 외부노출 정의(edge만 443)는 유지하고 각주 참조(external.md §1.1/§1.2)를 추가한다.
- [x] §4 마무리 검증 문구에 `(하드닝: -Hardened)`를 반영한다.
- [x] `_canonical.ps1` 망 데이터 불변(registry ↔ _canonical 일치)을 확인한다.
- [x] doneWhen: 하드닝 참조 추가, 외부노출 정의 불변, registry↔external↔verify 문구 일치.

## 최종 완료 기준

- [x] 모든 JSON 계획 파일(01~04)의 구현 항목을 처리한다.
- [x] 구현이 끝난 항목만 `- [x]`로 변경한다.
- [x] 검증이 끝난 항목만 `- [x]`로 변경한다.
- [x] `pwsh -NoProfile -File network/verify.ps1 -DryRun` 및 `-Hardened -DryRun` 정상 종료를 확인한다.
- [x] `pwsh -NoProfile -File network/finalize.ps1 -DryRun` 및 `-Hardened -DryRun` 정상 종료를 확인한다.
- [x] 실패 또는 미실행 검증 항목은 `validation.md`에 사유를 작성한다.

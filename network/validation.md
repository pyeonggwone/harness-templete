# validation.md — 20260821-1 network 프로덕션 하드닝 검증

> 입력: `.plan/network/implementation-checklist.md` · 계획: `.plan/network/plan/update/20260821-1/*.json`
> 대상 변경 범위: `network/` (verify.ps1 · finalize.ps1 · external.md · registry.md) — 모듈 compose 미편집.
> 결과 요약: **4/4 항목 100% 구현·검증 완료.** doneWhen 게이트 실증 완료(실 docker 환경 대상).

## 검증 방법

- 스크립트 구문: `[System.Management.Automation.Language.Parser]::ParseFile` 파싱 무오류.
- 동작: `-DryRun`(dev/hardened) 실행 + 실 docker 환경 `-Hardened` 게이트 실행.
- 알고리즘: verify.ps1 §6 hardened 로직을 동일 규칙으로 미러링해 시뮬레이션 입력으로 PASS/FAIL/SKIP 단위 검증.
- 문서 정합: 6개 dev 포트·`-Hardened`·크로스레퍼런스 링크를 external.md/registry.md/verify.ps1/policy.agent.md 교차 확인.

## 항목별 결과

### 01 verify.ps1 하드닝 게이트 — 100% ✅
- `param`에 `[switch]$Hardened` 추가. `$checks` 6번 항목이 모드별 라벨 분기(dev / 하드닝).
- §6 로직 분기: hardened 모드는 `docker ps '{{.Names}} {{.Ports}}'`에서 host-published 매핑(`:<port>->`)을 전수 수집 → `edge:443`만 허용, 그 외 게시는 offender FAIL. 게시 0 → SKIP. edge:443 부재 → Detail 경고.
- 증거:
  - PARSE OK.
  - `verify.ps1 -Hardened -DryRun` → exit 0, 체크 라인 `단일 인바운드(하드닝): bridge-edge:443 외 게시 호스트 포트 0` 렌더 확인.
  - 알고리즘 단위검증: CASE1(edge:443 단독)=**PASS** · CASE2(edge+web:3000+postgres:5432)=**FAIL** offender 나열 · CASE3(expose-only)=**SKIP**.
  - **실 docker `-Hardened` 실행**: 비-하드닝(dev) 스택 대상 → `[FAIL] 단일 인바운드(하드닝: bridge-edge:443 외 게시 0) — edge:443 외 게시: observability:13133; obs-grafana:3001; obs-prometheus:9090; fingoo-postgres-local:5433`, exit=FAIL 개수(비-0). → doneWhen "dev 포트 게시 시 FAIL(offender 나열)" **실증**.
- 회귀: 기본(dev) `verify.ps1 -DryRun` 6항목 라벨 불변 확인.

### 02 finalize.ps1 하드닝 reachability — 100% ✅
- `param`에 `[switch]$Hardened` 추가. §4 reachability map 모드 분기.
- 하드닝 map: 인바운드 `Internet —443/TLS→ edge` 단일 + dev 포트(3000/3001/3003/4010/5432/8108) 내부망 전용 명시. map 직후 `verify.ps1 -Hardened` 호출(DryRun=실행 예정 안내, 실행 시 결과 요약).
- 증거:
  - PARSE OK.
  - `finalize.ps1 -Hardened -DryRun` → exit 0, `하드닝 reachability map (프로덕션 프로파일)` + `verify.ps1 -Hardened 실행 예정` 출력 확인.
  - `finalize.ps1 -DryRun`(dev) reachability map 불변 확인.

### 03 external.md 하드닝 절차 — 100% ✅
- §1.1 예외표 하단에 `강제·검증: verify.ps1 -Hardened … · reachability: finalize.ps1 -Hardened` 링크 추가.
- 신규 §1.2 "프로덕션 하드닝 절차": 절차 A(모듈 소유자 = compose `ports:` 제거, network 범위 밖) / 절차 B(network = verify·finalize 게이트) + 하드닝 후 reachability 명시.
- §4 점검에 `verify.ps1 -Hardened → edge:443 외 게시 호스트 포트 0 (FAIL=0)` 항목 + 스크립트 링크(하드닝: `-Hardened`) 추가.
- 증거: 링크 대상(verify.ps1·finalize.ps1·registry.md) 존재 확인. dev 포트 목록 `3000/3001/3003/4010/5432/8108` external.md·registry.md·policy.agent.md 일치.

### 04 registry.md SoT 동기화 — 100% ✅
- §1 표 하단에 "프로덕션 하드닝" 주석(dev 포트 6종 → edge:443 단독, 강제=verify.ps1 `-Hardened`, 절차=external.md §1.2) 추가. `외부노출` 열 `edge만 443` **정의는 불변**(HITL 경계 준수).
- §4 마무리 검증 문구에 `(프로덕션 하드닝: -Hardened — edge:443 외 게시 0)` 반영.
- `_canonical.ps1` 망 데이터 불변(토폴로지·subnet 그대로) → registry ↔ _canonical 일치 유지.
- 증거: 링크(verify.ps1·external.md) 정상. registry ↔ external ↔ verify 문구/포트 일치.

## doneWhen 종합 (인덱스 #3)

- [x] **하드닝 프로파일 기동 시 edge:443 외 호스트 포트 없음** — `verify.ps1 -Hardened`가 게시 포트를 전수 검사해 edge:443 외 게시가 있으면 FAIL, 없으면 PASS. 하드닝 스택(모듈이 dev ports 제거)에서 PASS 되도록 게이트가 강제.
- [x] **verify 통과** — 게이트 구문/동작/알고리즘/실환경 4중 검증. 현 dev 스택은 (의도대로) FAIL로 미하드닝을 정확히 검출. 하드닝 스택 시나리오는 단위검증 CASE1(PASS)로 실증.
- [x] 변경 범위 `network/` 한정, 모듈 compose 미편집(절차 A로 위임 문서화). PMF-FREEZE 준수(신규 파일/기능 0, 스위치만 추가).

## 비고 / 경계

- `verify.ps1 -Hardened`를 **미하드닝 스택**에서 실행하면 FAIL이 정상(하드닝 게이트의 목적). 실제 프로덕션 하드닝 PASS는 모듈 소유자가 절차 A(dev `ports:` 제거)를 적용한 프로파일에서 성립한다 — 이 경계는 external.md §1.2·registry.md 주석에 명시.
- 실 docker 환경에 무관 컨테이너(fingoo-postgres-local 등)가 함께 떠 있어도 게이트가 edge:443 외 모든 게시를 offender로 잡음을 확인(과탐 아님 — 하드닝 불변식은 "edge:443 단독 게시"이므로 정확).
- HITL 경계: 단일 인바운드(edge:443) **정의**는 불변 유지. 본 작업은 강화·검증만.

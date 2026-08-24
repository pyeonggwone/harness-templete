# master_plan.md — network 프로덕션 하드닝 (dev 호스트 포트 제거 · edge:443 단일 인바운드)

> 템플릿: `.plan/network/1_master-plan_prompt.md` 파이프라인 (1 master_plan → 2 json → 3 checklist → 4 excute → 5 validation)
> 케이스 루트: `.plan/network/` · JSON 산출물: `.plan/network/plan/update/20260821-1/*.json`
> 인덱스 시드: `.plan/_pipeline-index.md` #3 (`network/` · 현재 80% · Wave 4 · 서비스 안정 후)

## 0. 개요

- 요구(명시된 갭, `_pipeline-index.md` #3): 프로덕션 하드닝 미적용 → **edge:443 외 dev 호스트 포트(3000/3001/3003/4010/5432/8108) 노출 제거** + finalize/verify reachability 갱신. *(갭 스코프는 본 세션 Discovery 로 확정)*
- 확정된 결정(2026-08-21, Discovery 결과):
  1. **범위 한정** — 변경은 `network/` 로 한정. 모듈 compose(포트 게시 주체)는 편집하지 않는다(정책: network 는 모듈 compose 를 소유하지 않음). network 계층은 **하드닝 정책·검증 게이트·절차 문서**를 소유한다.
  2. **하드닝 프로파일 = 검증 게이트로 강제** — `verify.ps1 -Hardened`(프로덕션 모드)가 "게시된 호스트 포트는 `edge:443` 하나뿐" 을 강하게 단언한다. 기본(dev) 모드는 기존 443-단독 점검을 유지(dev 예외 포트 허용).
  3. **reachability 갱신** — `finalize.ps1 -Hardened` 는 하드닝 reachability map(edge:443 인바운드만, dev 포트 내부 전용)을 출력하고 하드닝 게이트를 호출한다.
  4. **절차 문서화** — `external.md` §1.1 dev 예외표를 **하드닝 절차**(프로덕션 프로파일에서 dev 포트 제거 단계 + verify 게이트 + 하드닝 reachability)로 공식화한다.
  5. **SoT 동기화** — `registry.md` 외부노출 열/ dev 포트 주석을 하드닝 프로파일 + verify 게이트로 동기화(끊긴 참조 0, external.md ↔ verify.ps1 ↔ registry.md 일치).
  6. **PMF-FREEZE 존중** — 신규 기능 금지. 신규 compose/프로파일 파일 생성 금지. 기존 스크립트에 하드닝 스위치만 추가.

### globalRules
- **변경 범위**: `network/` 디렉터리 + 명시된 크로스레퍼런스(external.md · finalize.ps1 · verify.ps1 · registry.md)로 한정. 모듈 compose 편집 금지.
- **하드닝 불변식**: 프로덕션 프로파일 기동 시 게시(host-published)된 포트는 `edge:443`(=`bridge-edge`) 하나뿐. 그 외 컨테이너의 호스트 포트 게시 0.
- **dev 예외 유지**: 기본(dev) 모드에서는 현 PoC 포트(3000/3001/3003/4010/5432/8108)를 계속 허용. 하드닝은 **opt-in 스위치**(`-Hardened`)로만 강제한다(기존 dev 워크플로 회귀 없음).
- **검증 = doneWhen 게이트**: "verify 통과" = `verify.ps1 -Hardened` 가 비-edge 게시 포트 0 을 확인해 FAIL=0. docker 미기동 시 SKIP(실패 아님).
- **SoT 일치**: external.md(정책) ↔ verify.ps1(점검) ↔ registry.md(가입/노출 표) 는 항상 일치. 한쪽만 바꾸지 않는다.
- **HITL 경계**: 토폴로지·생성주체·internal 플래그·단일 인바운드(edge:443) **정의 변경은 금지**. 본 작업은 기존 단일 인바운드 정책을 **강화·검증**할 뿐 정의를 바꾸지 않는다.
- **보안**: 시크릿은 비추적 `.env`/Key Vault. 스크립트에 비밀·공인 IP 하드코딩 금지(이름 기반 `--resolve`).
- 기존 사용자 파일을 덮어쓰지 않는다(구현 전 현재 내용 확인 — Discovery 완료).

### 현재 상태 (Discovery)
- **포트 게시 주체 = 모듈 compose**(network/ 밖). 런타임 점검(`.deploy/check-result.txt`, 2026-06-21 ALL PASS) 확인된 게시 포트:
  - `bridge-edge` :443 (net-edge) — **단일 공개 인바운드(유지)**
  - `web`(localization-md-web) :3000 · `uni-json-postgres` :5432 · `uni-json-typesense` :8108 · `validation-pptx` :4010 (net-app)
  - `obs-grafana` :3001 (net-obs) · `main-platform` :3003 (ai-org)
- **network 계층 소유 파일**: `external.md`(inbound/egress 정책) · `registry.md`(6망 가입/노출 SoT) · `verify.ps1`(연결 매트릭스 점검, exit=FAIL 개수) · `finalize.ps1`(기동 후 마무리 + reachability map) · `_canonical.ps1`(망 데이터 SoT) · `ensure-networks.ps1`(생성 주체).
- **verify.ps1 현 상태**: 점검 6항목 중 마지막이 `단일 인바운드(443)` — `docker ps ...':443->'` 로 **443 게시가 edge 단독인지**만 확인. dev 포트(3000/3001/…)의 게시 여부는 점검하지 않음 → **하드닝 불변식 미강제**.
- **finalize.ps1 현 상태**: reachability map 이 dev 경로(web:3000 직접 등)를 그대로 출력. 하드닝 변형/게이트 호출 없음.
- **external.md §1.1 현 상태**: dev 호스트 포트 예외표(7행) + "하드닝 시" 열(목표 상태 서술)만 존재. **절차·verify 게이트 없음**. §4 점검 항목도 "비-edge 443 미게시(dev 예외 허용)" 수준.
- **registry.md 현 상태**: §1 표 `외부노출` 열에 `edge만 443` / `❌` 표기. dev 포트 하드닝은 `policy.agent.md` 에만 주석. registry 본문에 하드닝 프로파일/게이트 참조 없음.
- **제약**: network/ 는 모듈 compose 를 편집하지 않음(정책·과업 범위). 따라서 하드닝은 **정책+검증+절차**로 표현하고, 실제 `ports:` 제거는 모듈 소유자 단계(크로스레퍼런스로 명시)로 위임한다.

---

## 1. 항목 1 — verify.ps1 하드닝 게이트 (`-Hardened` 강한 단일 인바운드)
### 1.1 목표
프로덕션 하드닝 불변식("게시된 호스트 포트 = edge:443 단독")을 **검증 게이트**로 강제한다. 기본(dev) 모드는 기존 443-단독 점검을 유지한다.
### 1.2 상세 구현
1. `param` 에 `[switch]$Hardened` 추가(기본 off = dev). DryRun 점검 목록에 하드닝 항목을 조건부로 추가.
2. 기존 6번 항목(`단일 인바운드(443)`)을 **모드 분기**:
   - dev(기본): 현행 유지 — `:443->` 게시가 `$EdgeContainer` 단독인지.
   - hardened: **모든 게시 포트 열거** — `docker ps --format '{{.Names}} {{.Ports}}'` 에서 `->`(host-published) 매핑을 가진 컨테이너를 모두 수집하고, `$EdgeContainer` 의 `:443` 매핑만 허용. 그 외 게시 포트가 하나라도 있으면 FAIL(offender 목록·포트 표시).
3. 하드닝 판정 로직: 각 컨테이너 라인에서 `0.0.0.0:<hostport>-> ` 또는 `:::<hostport>-> ` 패턴을 정규식으로 추출. `Name==edge && hostport==443` 이면 허용, 그 외 게시는 위반. 게시 매핑이 전혀 없으면(전부 expose-only) 하드닝은 PASS(단, edge:443 부재 시 Detail 로 경고 — 하드닝 스택은 edge 게시가 있어야 정상).
4. 결과 명명: hardened 모드에서 항목명을 `단일 인바운드(하드닝: edge:443 외 게시 0)` 로. Detail 에 발견된 offender(예: `web:3000; uni-json-postgres:5432; …`).
5. docker 미기동/미응답 시 기존과 동일 SKIP(전체 SKIP), exit 0 유지. hardened 모드에서도 SKIP 은 실패 아님.
### 1.3 doneWhen
- `pwsh -NoProfile -File verify.ps1 -Hardened -DryRun` 이 하드닝 점검 항목을 나열하고 exit 0.
- 하드닝 스택(비-edge 게시 0)에서 `verify.ps1 -Hardened` → `단일 인바운드(하드닝…)` PASS, FAIL=0.
- dev 포트가 하나라도 게시된 스택에서 `verify.ps1 -Hardened` → 해당 항목 FAIL(offender 나열), exit=FAIL 개수.
- 기본(dev) 모드 `verify.ps1` 회귀 없음(기존 6항목 동일 동작).
### 1.4 verify
- `pwsh -NoProfile -Command "Set-StrictMode -Version Latest; . { $null = Get-Content verify.ps1 -Raw }"` 구문 로드(파싱) 무오류.
- `pwsh -NoProfile -File network/verify.ps1 -DryRun` 및 `-Hardened -DryRun` 정상 종료.

## 2. 항목 2 — finalize.ps1 하드닝 reachability (`-Hardened`)
### 2.1 목표
기동 후 마무리 단계에서 **하드닝 reachability map**(edge:443 인바운드만, dev 포트 내부 전용)을 출력하고, 하드닝 게이트(`verify.ps1 -Hardened`)를 호출해 불변식을 확인한다.
### 2.2 상세 구현
1. `param` 에 `[switch]$Hardened` 추가(기본 off). DryRun 시 하드닝 계획 라인 출력.
2. 4) reachability map 섹션을 **모드 분기**:
   - dev(기본): 현행 map 유지(web:3000 직접 접근 등 dev 경로 표기).
   - hardened: "하드닝 reachability" 로 헤더 교체 — 인바운드는 `Internet —443/TLS→ edge` 단 하나. web:3000/grafana:3001/main-platform:3003/validation-pptx:4010/postgres:5432/typesense:8108 은 **호스트 게시 없음 → edge 경유 또는 내부망(net-app/net-obs/net-data) 전용**으로 명시.
3. 하드닝 모드에서 map 출력 직후 `verify.ps1 -Hardened` 를 호출(존재 시)해 불변식 검증 결과를 요약. `-DryRun` 이면 호출 대신 "verify.ps1 -Hardened 실행 예정" 안내.
4. 기존 1)~3) 단계(6망 점검·edge 가입·hosts 보장)는 모드 무관 공통 유지.
### 2.3 doneWhen
- `finalize.ps1 -Hardened -DryRun` 이 하드닝 reachability 계획 + `verify.ps1 -Hardened` 실행 예정을 출력, 정상 종료.
- `finalize.ps1 -Hardened`(docker 有) 가 하드닝 map 출력 후 하드닝 verify 결과를 요약.
- 기본 `finalize.ps1` reachability map 회귀 없음.
### 2.4 verify
- `pwsh -NoProfile -File network/finalize.ps1 -DryRun` 및 `-Hardened -DryRun` 정상 종료(구문·로직 오류 0).

## 3. 항목 3 — external.md 하드닝 절차 (dev 예외 → 프로덕션 제거)
### 3.1 목표
§1.1 dev 예외표를 **하드닝 절차**로 공식화한다: 프로덕션 프로파일에서 dev 호스트 포트를 제거하는 단계, verify 게이트, 하드닝 reachability. §4 점검 항목에 하드닝 게이트를 추가한다.
### 3.2 상세 구현
1. §1.1 유지(예외표는 dev 근거로 남김) + 신규 §1.2 "프로덕션 하드닝 절차" 추가:
   - 절차 A(모듈 소유자, 크로스레퍼런스): 프로덕션 프로파일에서 표의 dev 컨테이너 `ports:` 게시를 제거(내부 `expose`/DNS 로만). edge(443)만 게시 유지. *네트워크 계층은 이 제거를 강제·검증하지만 모듈 compose 편집은 소유자 몫*임을 명시.
   - 절차 B(network 계층, 본 작업 소유): `verify.ps1 -Hardened` 로 "게시 포트 = edge:443 단독" 강제. `finalize.ps1 -Hardened` 로 하드닝 reachability 확인.
   - 하드닝 후 reachability: `Internet —443/TLS→ edge → (제품 UI) localization-md-web:3000 | (api·webhooks) app-shell:4000`. 그 외 전부 내부망 전용.
2. §4 점검 항목에 추가: "프로덕션 하드닝: `verify.ps1 -Hardened` → edge:443 외 게시 호스트 포트 0 (FAIL=0)."
3. dev 예외표의 "하드닝 시" 열 문구를 절차 B 게이트와 일치하도록 유지/정정(제거 → edge 경유/내부 전용). 표 아래에 "강제·검증: `verify.ps1 -Hardened`" 한 줄 링크.
4. 근거 링크 정합: [verify.ps1](verify.ps1) · [finalize.ps1](finalize.ps1) · [registry.md](registry.md) 참조 유지(끊긴 링크 0).
### 3.3 doneWhen
- external.md 에 프로덕션 하드닝 절차(A: 모듈 ports 제거 위임 · B: network verify/finalize 게이트)가 명시된다.
- §4 점검에 `verify.ps1 -Hardened` 게이트 항목이 추가된다.
- dev 예외표 ↔ 절차 ↔ verify 스크립트 문구가 일치(6개 dev 포트 동일 열거).
### 3.4 verify
- 문서 내 링크 대상(verify.ps1/finalize.ps1/registry.md) 존재 확인(끊긴 참조 0).
- dev 포트 목록(3000/3001/3003/4010/5432/8108)이 external.md·verify.ps1·registry.md 에서 동일.

## 4. 항목 4 — registry.md SoT 동기화 (외부노출 · 하드닝 프로파일)
### 4.1 목표
registry.md 의 `외부노출` 열/주석을 하드닝 프로파일 + verify 게이트로 동기화한다. globalRules(단일 인바운드)와 external.md 절차의 참조를 일치시킨다.
### 4.2 상세 구현
1. §0 globalRules 3번(단일 공개 인바운드 edge:443) 아래 또는 §1 표 하단에 "**프로덕션 하드닝**: dev 호스트 포트(web:3000·grafana:3001·main-platform:3003·validation-pptx:4010·uni-json-postgres:5432·uni-json-typesense:8108)는 PoC 예외. 프로덕션 프로파일에서 제거 → `edge:443` 단독. 강제·검증 = [verify.ps1](verify.ps1) `-Hardened` · 절차 = [external.md](external.md) §1.2." 한 문단 추가.
2. §1 표 `외부노출` 열의 `edge만 443` 표기는 유지(정의 불변). 표 각주로 "dev 예외 포트는 external.md §1.1, 하드닝 제거는 §1.2" 참조 추가.
3. §4(생성/정렬) "마무리 검증은 finalize.ps1 · verify.ps1" 문구에 "(하드닝: `-Hardened`)" 를 덧붙여 게이트 존재를 SoT 에 반영.
4. `_canonical.ps1` 망 데이터는 변경 없음(토폴로지 불변) — registry ↔ _canonical 일치 유지.
### 4.3 doneWhen
- registry.md 에 하드닝 프로파일 + `verify.ps1 -Hardened` + external.md §1.2 참조가 추가된다.
- 외부노출 정의(edge만 443)는 불변, 하드닝은 주석/각주로만 참조(HITL 경계 준수).
- registry ↔ external ↔ verify 의 dev 포트/게이트 문구 일치.
### 4.4 verify
- registry.md 내 링크(verify.ps1/external.md/_canonical.ps1) 끊김 0.
- policy.agent.md 의 dev 포트 목록과 registry/external 목록 일치(문서 정합).

---

## 실행 순서 · 의존성
- 순서: **1(verify 게이트) → 2(finalize reachability, 1의 게이트 호출) → 3(external 절차, 1·2 게이트 참조) → 4(registry 동기화, 3 참조)**.
- 근거: verify 게이트가 불변식의 SoT → finalize 가 이를 호출 → 문서(external·registry)가 게이트를 참조. 문서→스크립트 역참조 없음.
- 병렬: 3↔4 문서 동기화는 1·2 확정 후 병행 가능.
- 파이프라인: 본 master_plan 확정 → 2_json(`plan/update/20260821-1/0N-*.json`) → 3_checklist → 4_excute → 5_validation.

## 위험 / 확인 필요
- **모듈 compose 미편집**: 실제 `ports:` 제거는 모듈 소유자 몫(범위 밖). network 계층은 강제(verify)·절차(external)만 제공 → "하드닝 프로파일 기동"은 모듈이 dev ports 를 뺀 상태를 전제로 `verify.ps1 -Hardened` 로 확인한다. 이 경계를 문서에 명시(절차 A/B).
- **docker 미기동 환경**: 로컬에 docker 없으면 verify 전체 SKIP(실패 아님) → 하드닝 게이트 실증은 DryRun + 구문 점검으로 대체(`pwsh -File … -Hardened -DryRun`).
- **HITL 경계**: 단일 인바운드(edge:443) **정의**는 불변. 본 작업은 강화·검증만(정의 변경 시 사람 승인 필요) — registry/external 정의 문구는 보존.
- **회귀 방지**: `-Hardened` 는 opt-in. 기본 dev 모드 verify/finalize 동작·출력은 불변(기존 `.deploy/check` 및 dev 포트 접근 유지).

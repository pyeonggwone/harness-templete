# .plan 파이프라인 인덱스 — 엔지니어링 골격 9개 도메인 갭 보수

localization 엔지니어링 골격의 **9개 항목**을 각각 **독립 세션**에서 `template` 5단계 파이프라인으로 진행한다.
각 항목 폴더 = `template` 복사본(프롬프트 5종 + README + 예시). **각 항목은 아래 "명시된 갭"만 보수**한다 — PMF-FREEZE 존중, 지정 갭 외 신규 기능 금지.

> 확정(2026-08-21): ① 9개 분할(app 하위 전개) ② 명시된 갭만 보수 ③ login 선례(프롬프트 동봉 자립 실행) · 플랫 네이밍 · 날짜 스탬프 `YYYYMMDD-1`.

## 파이프라인 5단계 (각 폴더 내 프롬프트로 실행)

| 단계 | 프롬프트 | 산출물 |
|---|---|---|
| 1 | `1_master-plan_prompt.md` | `master_plan.md` (본 인덱스의 갭 시드 + 폴더 대상 Discovery) |
| 2 | `2_json_prompt.md` | `plan/update/YYYYMMDD-1/*.json` (JSON 1개 = 작업 1개) |
| 3 | `3_implementation-checklist_prompt.md` | `implementation-checklist.md` (처음엔 전부 `- [ ]`) |
| 4 | `4_excute_prompt.md` | `excute.md` |
| 5 | `5_validation_prompt.md` | `validation.md` (검증 실패 시 1단계 회귀) |

> 각 폴더의 `master_plan.md` / `validation.md` 는 template 예시(AWS vs Azure)다 — **스테이지 1·5에서 실제 내용으로 덮어쓴다**. `excute-example.md` · `implementation-checklist-example.md` 는 형식 참고용.

## 9개 항목 · 명시된 갭 (master_plan 시드)

| # | 인스턴스 폴더 | 소스 | 현재% | 명시된 갭 | Wave | 선행 |
|---|---|---|---|---|---|---|
| 1 | `.plan/bridge/` | `bridge/` | 75 | edge가 배포서 mock app-shell(`bridge-edge-mock-appshell`)로 뜬다 → **실 `bridge/app-shell` 배선**(edge:443 → routes/orchestration → ai·worker·billing) | 1 | — |
| 2 | `.plan/db/` | `db/` | 80 | `mart` 스키마 **placeholder 미구현** → user·app·admin·billing 원본에서 익명·집계 뷰 파생(ai-org read-only 대상) | 1 | — |
| 3 | `.plan/network/` | `network/` | 80 | 프로덕션 하드닝 미적용 → edge:443 외 dev 호스트 포트(3000/3001/3003/4010/5432/8108) 노출 제거 + finalize/verify reachability *(갭 스코프는 세션 Discovery로 확정)* | 4 | 서비스 안정 후 |
| 4 | `.plan/ai-organization/` | `ai-organization/` | 52 | 배포에 finance·strategy **2/10 부서만** 배선 → 나머지 8부서 `compose.ai-org.yml` 배선 + db-read→report→platform-write 실효 검증 | 2 | 2(db mart) |
| 5 | `.plan/app-platform/` | `app/localization.md-platform` | 78 | validation-pptx user job의 source-code `autoCorrect` 비활성 + **실 worker job API 연결**(TODO P2 통합) | 2 | 6(engine SoT) |
| 6 | `.plan/app-engine/` | `app/localization.md-engine` | 68 | PPTX 엔진 **SoT=`ppt-translate-v3` 단일 지정**, 없는 `ppt-translate-v4` 참조 정리, v3 ↔ v3-oxml 역할 문서화(TODO P0 SoT) | 1 | — |
| 7 | `.plan/translation-gateway/` | `app/translation-gateway` | 15 | **stub → Windows Pilot worker job API 연결**. 업로드→job 상태→QA→Repair→다운로드 E2E(TODO P2) — **임계경로** | 3 | 6·5 |
| 8 | `.plan/uni-json/` | `app/uni-json` | 60 | converter/editor/viewer ↔ engine `unijson` 계약·뷰어 parity 완성 *(갭 스코프는 세션 Discovery로 확정)* | 1 | — |
| 9 | `.plan/cowork-space/` | `app/cowork-space` | 5 | PMF 전 **동결** — README만 존재, 활성 갭 없음. 스캐폴드만 유지, master_plan scope = **"동결 유지 — 해제 지시 전 no-op"** | 4(opt) | 동결 해제 지시 |

## 실행 웨이브 / 의존

```
Wave 1 (병렬 독립):  6 app-engine · 2 db · 1 bridge · 8 uni-json
Wave 2 (선행 후):    5 app-platform (←6) · 4 ai-organization (←2)
Wave 3 (임계 E2E):   7 translation-gateway (←6, 5)
Wave 4 (late/opt):   3 network 하드닝 · 9 cowork-space(동결)
```

## 공통 globalRules 시드 (9개 공통)

- **PMF-FREEZE 존중** — 지정 갭 외 신규 기능 금지(근거: `../TODO.md`).
- **기존 사용자 파일 덮어쓰기 금지** — 구현 전 현재 내용 확인.
- **보안** — 시크릿은 비추적 `.env`/Key Vault, 노출 금지.
- **변경 범위** — 해당 도메인 dir + 명시된 크로스레퍼런스로 한정.
- 각 `master_plan.md`는 자체 Discovery(현재 상태) 섹션 포함.

## 규칙 / 컨벤션

- **네이밍**: 플랫 `.plan/<item>/`. app 하위는 `app-platform` · `app-engine`.
- **날짜 스탬프**: 각 세션 첫 실행일 `YYYYMMDD-1` (예: `20260821-1`).
- **독립 세션 실행 레시피**: 해당 폴더 열기 → 본 인덱스의 항목 행(갭·선행) 확인 → `1_master-plan_prompt.md`로 stage 1 → 2→3→4→5.

## 갭 근거 (구현 전 읽기)

- `../TODO.md` — P0(SoT 정리) · P2(통합: gateway·validation-pptx worker 연결)
- `../db/plan.md` — `mart` placeholder 미구현 명시
- `../.deploy/check-result.txt` — edge mock(`bridge-edge-mock-appshell`) · ai-org 2/10 부서 기동
- 참조 인스턴스: `login/master_plan.md` + `login/plan/update/20260820-1/*.json` (구조 미러 대상)

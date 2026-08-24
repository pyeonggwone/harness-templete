[input]
Plan 모드
1.
2.
3.
4.

[task]
- 요구사항을 항목별로 나눈다.
- 항목별로 상세 구현을 작성한다
- master_plan.md 생성된것 확인 후 아래 항목 순차적으로 실행
2. json_prompt.md,
3. implementation-checklist_prompt.md,
4. excute_prompt.md,
5. validation_prompt.md 순차적으로 실행

[output]
1. master_plan.md

# GitHub Deploy Master Plan

## 1. Goal and invariants

`localization/.deploy/github-deploy.sh` is the single deployment entrypoint. It only loads and invokes the modules under `.deploy/github-deploy/`.
The pipeline must:

1. Commit and push all non-secret changes from the root repository and its four Git submodules.
2. Keep the same environment variable names locally and on the VM; only the values are environment-specific.
3. Update the VM source with `git fetch` plus `reset --hard origin/main`.
4. Detect changed paths from the exact pre-update root SHA and submodule SHAs.
5. Restart only affected stateless services.
6. Leave stateful data services running and print an explicit operator warning.
7. Verify the public web session endpoint after deployment.

The script is idempotent and keeps the existing argument handling, logging, `die`, dry-run, and Azure Run Command shape.

## 2. Verified environment facts

### Local Git layout

- Root repository: `https://github.com/pyeonggwone/localization`, branch `main`.
- Git submodules: `app`, `bridge`, `db`, and `ai-organization`.
- The deployment command commits and pushes each dirty submodule first, then commits the updated gitlink in the root repository.
- Root `.gitignore` excludes `.env*`, `.deploy/`, and `.plan/`. The pipeline force-adds only the two requested deliverables, `.deploy/github-deploy.sh` and `.plan/github-deploy/1_master-plan_prompt.md`; it never force-adds a directory or a secret file.

### VM runtime

- Target: Azure VM `local1` in resource group `TRANSLATE`, Windows Server 2025, public IP `52.229.224.46`.
- Existing native deployment root: `C:\app`.
- Existing native task names: `webboot`, `accountboot`, `billingboot`, `gatewayboot`, `caddyboot`, and `servicewatchdog`.
- Existing native ports: web `3000`, account `4003`, billing `4110`, translation gateway `4001`; Caddy terminates public HTTP/HTTPS.
- Docker and Git are not installed on the current VM. The script therefore creates the Git clone at `C:\app\localization` and uses native task deployment by default. If Docker is later installed and `docker info` succeeds, the same changed-path map selects Docker Compose services instead.
- Native runtime data and environment files remain under `C:\app`; they are never copied from GitHub. Source code is synchronized from `C:\app\localization` into the native runtime directories while excluding `.env*`, keys, certificates, and runtime data.

### Public verification

- Stable health contract: `GET https://localization.md/api/session` returns HTTP `200` and an unauthenticated session JSON response.
- OAuth is not used as the deployment health gate because its status depends on configured provider credentials and redirect state.

## 3. Actual compose files and service names

| Domain | Compose file | Exact services |
|---|---|---|
| Platform | `app/localization.md-platform/docker-compose.yml` | `web`, `account`, `validation-pptx`, `library-service`, `practice-service`, `postgres`, `typesense` |
| Admin home | `app/localization.md-platform/apps/admin-home/compose.admin-home.yml` | `admin-home` |
| uni-json | `app/uni-json/docker-compose.yml` | `uni-json-converter`, `uni-json-editor`, `uni-json-viewer` |
| Translation gateway | `app/translation-gateway/docker-compose.yml` | `translation-gateway` |
| Billing | `bridge/billing/compose.billing.yml` | `billing` |
| Third-party billing | `bridge/billing-thirdparty/compose.billing-thirdparty.yml` | `billing-thirdparty`, `webhook-tunnel` |
| Inference | `bridge/inference/compose.inference.yml` | `inference`, `ollama`, `vllm` |
| Observability | `bridge/observability/compose.obs.yml` | `observability`, `tempo`, `prometheus`, `loki`, `grafana` |
| Bridge data | `bridge/data/compose.data.yml` | `bridge-postgres`, `bridge-redis`, `postgres-exporter`, `redis-exporter` |
| Database | `db/compose.db.yml` | `user-db`, `app-db`, `admin-db`, `mart-db`, `billing-db` |
| Edge | `bridge/edge/compose.edge.yml` | `edge`, `edge-auth`, `app-shell-mock` |
| App shell | `bridge/app-shell/compose.app-shell.yml` | `app-shell` |
| AI | `bridge/ai/compose.ai.yml` | `ai` |
| Worker | `bridge/worker/compose.worker.yml` | `worker` |
| Automation | `bridge/vscode/docker-compose.yml` | `automation-server` |
| Login | `bridge/login/compose.login.yml` | `login` |
| MCP | `bridge/mcp/compose.mcp.yml` | `mcp` |
| Sign-up | `bridge/sign-up/compose.sign-up.yml` | `sign-up` |
| AI organization | `ai-organization/compose.ai-org.yml` | `main-platform`, `finance`, `strategy`, `technology`, `experiences`, `product-commercial`, `ai-human-resources`, `cloud-ai`, `devices`, `microsoft-ai`, `legal-compliance` |

`app/localization.md-engine` is an on-demand engine job and is excluded from automatic service restart. `app/translation-gateway` is resident in the current VM and maps to `gatewayboot` in native mode.

## 4. Changed-path mapping

### Native VM mode

- `app/localization.md-platform/apps/web-lite/**` or `packages/platform/**` -> sync native web files and restart `webboot`.
- `app/localization.md-platform/packages/platform/**` also affects the account package; sync and restart `accountboot`.
- `app/localization.md-platform/services/account/**` -> `accountboot`.
- `app/translation-gateway/**` or `bridge/billing-thirdparty/**` -> `gatewayboot` or `billingboot` respectively.
- `app/localization.md-engine/**` -> warning only; it is an on-demand job.
- `db/**`, `bridge/data/**`, and database-related platform files -> warning only; no native local database or Redis restart.
- `bridge/edge/**`, `network/**`, and `ai-organization/**` -> warning when the corresponding Docker/native runtime is unavailable.

### Docker mode

- Platform app code maps to `web`, `account`, `validation-pptx`, `library-service`, or `practice-service` according to its directory. A platform compose change maps all stateless platform services and warns about `postgres` and `typesense`.
- `app/uni-json/**` maps to all three uni-json services. The project is not currently resident on the native VM, so native mode warns instead of pretending to restart it.
- `bridge/edge/**` maps to `edge` and `edge-auth`; `bridge/billing/**` maps to `billing`; `bridge/billing-thirdparty/**` maps to `billing-thirdparty` and `webhook-tunnel`; `bridge/inference/**` maps to `inference`; `bridge/observability/**` maps to its five observability services; `bridge/vscode/**` maps to `automation-server`; `bridge/app-shell/**`, `bridge/ai/**`, and `bridge/worker/**` map to their exact service names.
- `ai-organization/**` maps a changed service directory to the matching service, or maps the whole compose file to all AI organization services.
- `network/**` changes never restart application containers; they print the network verification command.

### Stateful policy

The following are never automatically recreated by this script: platform `postgres` and `typesense`, bridge `bridge-postgres` and `bridge-redis`, and all services in `db/compose.db.yml`. A warning includes the changed path and the affected stateful service. This avoids accidental data loss or migration ordering problems; schema/migration changes require the existing database migration procedure.

## 5. Deployment stages

### Stage A: local preflight

- Resolve `git`, `curl`, and the Windows Azure CLI (`az.cmd` is accepted at its installed path).
- Confirm the root repository and every initialized submodule has a branch and an `origin` remote.
- Scan staged paths after `git add -A`; reject `.env`, non-example environment files, private keys, certificates, credential files, and secret files.
- In dry-run mode, print the commit/push and remote actions without mutating Git or calling Azure.

### Stage B: commit and push

- Stage all non-ignored changes in each submodule, scan staged paths, commit, and push `main`.
- Stage the root repository after the submodule pushes so the gitlinks point to pushed commits.
- Force-add only the requested deployment script and this plan file because the repository-wide ignore rules intentionally exclude their parent directories.

### Stage C: VM source update

- Use Azure Run Command with `RunPowerShellScript`.
- Ensure a portable Git executable is available on Windows; if the current VM lacks Git, download MinGit into `C:\ProgramData\localization-tools`.
- Clone or update `C:\app\localization`, fetch `origin/main`, reset the root and submodules to the pushed commits, and record the old root/submodule SHAs before reset.
- On the first clone, treat the resident native services and all stateless compose domains as changed; stateful database services still remain warning-only.
- For native mode, sync only source trees into `C:\app` and preserve the VM's environment and runtime data.

### Stage D: selective restart

- Detect Docker availability with `docker info`.
- Docker available: run `docker compose -f <verified-compose-file> up -d --force-recreate --no-deps <exact-service>` for each affected stateless service.
- Docker unavailable: restart only mapped Windows Scheduled Tasks with `schtasks.exe`; warn for services that are not deployed in native mode.
- Do not use `restart` because changed image/build/config inputs must be reflected; `--no-deps` prevents unrelated dependency churn.

### Stage E: verification

- Unless `--skip-verify` is supplied, request `https://localization.md/api/session` with curl and require HTTP `200`.
- Log the production status and fail the pipeline for any other status or connection failure.

## 6. Required downstream pipeline artifacts

After this master plan is accepted, the remaining documents are generated and reviewed in this order:

1. `json_prompt.md`: serialize the verified facts, mappings, and invariants as an implementation prompt.
2. `implementation-checklist_prompt.md`: convert the implementation into file-level and command-level checks.
3. `excute_prompt.md`: describe the ordered execution commands and the dry-run gate.
4. `validation_prompt.md`: define shell syntax, Git safety, remote PowerShell, compose service, and public health checks.

The implementation is split into focused modules:

- `github-deploy.sh`: loader only.
- `github-deploy/00-config.sh`: arguments, environment, preflight, and Azure CLI resolution.
- `github-deploy/10-git.sh`: secret scanning, submodule handling, commit, and push.
- `github-deploy/20-remote.sh`: PowerShell module assembly and temporary-file transport preparation.
- `github-deploy/20-remote-functions.ps1`: VM utilities, Git/MinGit, native sync, and task helpers.
- `github-deploy/21-remote-mapping.ps1`: changed-path to service/task mapping.
- `github-deploy/22-remote-main.ps1`: VM checkout, selective restart, and success sentinel.
- `github-deploy/30-verify.sh`: public `/api/session` verification.
- `github-deploy/40-run.sh`: orchestration and Azure Run Command invocation.

Downstream prompt files are separate pipeline stages and are not silently created by this edit.

## 7. Acceptance checks

```text
bash -n .deploy/github-deploy.sh
bash .deploy/github-deploy.sh --dry-run
git diff --check
```

The dry-run must show the recursive repository commit boundary, the exact remote clone path, the native/Docker runtime branch, the stateful warning policy, and the public `/api/session` health gate without staging, committing, pushing, or invoking Azure.


# Lab test D1: can the pipeline identities work without a role at root `/`?

**Question.** The Bicep bootstrap by default gives the `plan` and `apply` managed identities **Landing Zone Management Owner at `/`** (`bicep_tenant_role_assignment_enabled: true`). Our rule is "nothing at Tenant Root". Does a full Phase 1 governance deployment still succeed when that assignment is **off**? Both identities still get their normal roles on the intermediate root: `apply` = Owner, `plan` = Reader + "What If" custom role.

**Answer feeds:** decision D1 (`docs/bootstrap-readiness.md` §7), conflict `BICEP_ROOT_SCOPE_RBAC` and client checklist item 1.3.

**Also tested in this run:** D3 (Identity/Security subscription IDs = Management), single region, GitHub-hosted runners (D2), and the Fabric stand-in staying untouched.

## Why it might fail (from reading the code, 2026-11-30)

- The pipeline creates **management group deployment stacks at the intermediate root** (`New-AzManagementGroupDeploymentStack -ManagementGroupId <int-root>`). That scope is covered by the `apply` identity's Owner.
- The templates also declare **tenant-scope resources**: the management groups themselves (`Microsoft.Management/managementGroups`, `scope: tenant()`) and subscription placements (`managementGroups/subscriptions`, `scope: tenant()`) in AVM `avm/ptn/alz/empty`. The int-root template sets its parent to the **Tenant Root Group**.
- The accelerator docs say Bicep needs root access "due to a bug within ARM". The most likely failure point is the int-root stack (parent = Tenant Root Group) or the subscription placements. Child management groups whose parent is the int-root may be fine.

So the test records **exactly which stack fails and the error text**. A narrow fix may exist: run without the role at `/` after bootstrap, or add a smaller custom role at `/`.

## Fencing rules (from `docs/discovery.md` "Test environment")

- **Personal tenant only.** Never the POC tenant (previews only) and never the client tenant. The scripts refuse to run unless `az account show` returns `LAB_TENANT_ID`.
- Everything prefixed `flz` (`management_group_id_prefix: "flz-"`, `service_name: "flz"`). Never touch existing hierarchies.
- No policy at the Tenant Root Group. The only root-scope roles allowed are the **operator's temporary User Access Administrator at `/` and Owner on the Tenant Root Group** (accelerator prerequisites), both removed at teardown. With option (b) there should be **no** identity assignment at `/`, and `check-d1.sh` verifies that.
- Synthetic only. Results are lab evidence, never client evidence.
- Same day: deploy, test, tear down. Sentinel off between cycles.

## Prerequisites (you)

| # | Item | Notes |
|---|---|---|
| P1 | Personal tenant, you as Global Admin | Elevate access only for the run; turn it off after granting UAA |
| P2 | Two lab subscriptions: **flz-management**, **flz-connectivity** | Connectivity is unused with `network_type: "none"` but the bootstrap requires the ID |
| P3 | One extra subscription at Tenant Root Group as the **Fabric stand-in** (optional) | Proves `move_subscriptions` leaves it alone |
| P4 | A **GitHub organization** for the lab | A free org works, but repos are **public**. That's acceptable because the code is synthetic and auth is OIDC with no secrets. A GitHub Enterprise trial matches the client better (private repos, runner groups) |
| P5 | Two fine-grained tokens? **Only token 1** (D2 = GitHub-hosted) | Permissions as in `bootstrap-readiness.md` §5, expiry next day |
| P6 | Workstation | Done: pwsh 7.7, az 2.90, git, Bicep via az. **To do:** `Install-PSResource -Name ALZ` and `Az.Resources` (≥ 7.10 for `providerNoRbac` what-if) |
| P7 | Budget alert on both lab subscriptions | Logging stack is the only paid part with `network_type: "none"`; expect a few dollars for one day |

## Versions under test (latest releases on 2026-11-30)

| Component | Version |
|---|---|
| ALZ PowerShell module | v7.1.5 |
| `Azure/accelerator-bootstrap-modules` | v7.3.2 |
| `Azure/alz-bicep-accelerator` (starter) | v2.5.0 |

Pin these on the `Deploy-Accelerator` run with `-bootstrap_module_version "v7.3.2" -starter_module_version "v2.5.0"` (parameters confirmed in ALZ 7.1.5). Bootstrap teardown: the same command with `-destroy`. If the run passes, copy the same versions into `AGENTS.md` as the pinned versions for the client.

## Steps

```bash
export LAB_TENANT_ID=<personal-tenant-id>       # never committed
az login --tenant "$LAB_TENANT_ID"
```

1. **Operator access (you, as GA).** Turn on elevate access. Then give yourself UAA at `/`, plus Owner on the Tenant Root Group and both lab subscriptions:

   ```bash
   az role assignment create --assignee <your-object-id> --role "User Access Administrator" --scope "/"
   az role assignment create --assignee <your-object-id> --role "Owner" --scope "/providers/Microsoft.Management/managementGroups/$LAB_TENANT_ID"
   az role assignment create --assignee <your-object-id> --role "Owner" --scope "/subscriptions/<flz-management-id>"
   az role assignment create --assignee <your-object-id> --role "Owner" --scope "/subscriptions/<flz-connectivity-id>"
   ```

   Turn elevate access off afterwards. Keep `root_parent_management_group_id: ""` even though the tenant has other hierarchies. The intermediate root `flz-alz` is created beside them, and only the two listed lab subscriptions move.
2. **Inputs.** Copy `inputs.example.yaml` → `inputs.local.yaml` and `platform-landing-zone.example.yaml` → `platform-landing-zone.local.yaml`, and fill in the placeholders. Both `*.local.*` files are git-ignored. Put token 1 in `TF_VAR_github_personal_access_token`.
3. **Bootstrap.** Run from `pwsh`:

   ```powershell
   Deploy-Accelerator -inputs "./lab/d1/inputs.local.yaml", "./lab/d1/platform-landing-zone.local.yaml" -output "<scratch>/flz-d1-output"
   ```

   Keep the output folder until teardown: it holds the bootstrap's local Terraform state.
4. **Check after bootstrap:** `LAB_TENANT_ID=... ./lab/d1/check-d1.sh`. Expect **zero** identity role assignments at `/` and `flz-alz` to exist with the two lab subscriptions under it.
5. **CI (plan identity):** open a PR in the lab repo that changes a parameter. What-if must pass with only Reader + the What If role on `flz-alz`.
6. **CD (apply identity):** merge and approve the apply. Watch each stack and record the result in the table below.
7. **Check again:** run `check-d1.sh`. The Fabric stand-in is still under the Tenant Root Group, with no new assignments.
8. **If any stack fails with AuthorizationFailed:** copy the error (scope + action) into the table. Then try the smallest fix, a custom role at `/` with only the failing actions, and re-run that stack. Option (a), the built-in role at `/`, is the last resort.
9. **Teardown:** `./lab/d1/teardown.sh` (dry run), then `./lab/d1/teardown.sh --apply`.

## Pass criteria

- Every stack in the CD run succeeds with `bicep_tenant_role_assignment_enabled: false`.
- `check-d1.sh` shows no role assignments at `/` or on the Tenant Root Group except the operator's temporary UAA.
- A second CD run (no changes) also succeeds. This tests updates, not just creation.
- CI what-if succeeds for the plan identity.

## Results

| Run | Date | Stack / step | Result | Error (scope + action) | Notes |
|---|---|---|---|---|---|
| 1 | 2026-11-30 | Bootstrap **plan** | Failed at plan, nothing applied | `module.github.data.github_team.alz`: "slug" required | `apply_approval_team_creation_enabled: false` needs `existing_team_name`. Approvals are team-only. Plan otherwise built: 441 resources, about 3.5 min. Client run keeps team creation on (org owner). Lab re-run: set `existing_team_name` (for example `tech-consultants`) or have an owner make a team. |
| 1 | | CI what-if | | | |
| 1 | | int-root | | | |
| 1 | | platform (+ children, rbac) | | | |
| 1 | | landingzones (+ corp, rbac) | | | |
| 1 | | decommissioned / sandbox | | | |
| 1 | | logging | | | |
| 1 | | Second CD run (no changes) | | | |

**Outcome → D1:** _pending_

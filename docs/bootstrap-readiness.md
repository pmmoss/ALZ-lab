# Bootstrap readiness: ALZ IaC accelerator (Bicep + GitHub)

**Internal (our side).** This is what the engineer needs in hand to run the accelerator bootstrap in the client tenant **without GDAP**: access comes only from Azure RBAC granted by the client's Global Administrator, plus GitHub org access. The client-facing ask is `implementation-access-checklist.md`. Every item below maps to a line in that checklist (column "From").

Verified 2026-11-30 against the accelerator docs (`azure.github.io/Azure-Landing-Zones/accelerator/1_prerequisites/`), the Bicep example inputs file (`Azure/alz-bicep-accelerator` `examples/bootstrap/inputs-github.yaml`) and the bootstrap module source (`Azure/accelerator-bootstrap-modules` `alz/github`, `modules/azure`). **Re-check against the pinned version on bootstrap day.** Pin both repos' release tags in `AGENTS.md` once chosen.

## 1. What changes without GDAP

The bootstrap and the Bicep platform deployment need **no Entra ID directory role**. The bootstrap creates **user-assigned managed identities with federated credentials** (`plan` and `apply`), not app registrations. All other permissions are Azure RBAC.

Tasks that did need an Entra role either move to the client's admin or drop out of Phase 1:

| Task | Needed | Now |
|---|---|---|
| Invite our engineers as guests | Guest Inviter (or user invite allowed) | Client admin (checklist 1.1) |
| Let guests through Conditional Access (MFA trust, no compliant-device requirement for our guests) | Conditional Access Administrator | Client admin (checklist 1.1) |
| Group holding our guests (for role assignments) | Groups Administrator | Client admin (checklist 1.1). Fallback: assign to the guest users directly. |
| Entra ID sign-in and audit logs → Sentinel (diagnostic setting on Entra ID) | Security Administrator or Global Administrator | Client admin, about 10 minutes after the workspace exists; we send steps (checklist 4.10). Needed for the 1-year audit retention in `RETENTION_VS_AUDIT`. |
| Break-glass accounts and Conditional Access exclusions | Global Administrator | Client's responsibility. **We no longer create Conditional Access policies in Phase 1.** Recommended, not a blocker. |
| Publishing agents to Teams / Microsoft 365 Copilot (if checklist 4.4 says so) | App registration / admin consent | Client admin at go-live; scoped once 4.4 is answered |

## 2. Permissions timeline (Bicep)

| When | Who | Role | Scope | Notes |
|---|---|---|---|---|
| Bootstrap window (time-boxed, target ≤10 business days) | Our guest group | **User Access Administrator** | Root `/` | Required for Bicep "due to a bug within ARM" (accelerator docs, root-access page). Also needed to create the identities' root-scope assignment below. Granted by the client's GA after "elevate access", using one CLI command we supply. **Not PIM-capable at `/`**, so removal is manual: we remove it, the GA confirms. |
| Bootstrap window | Our guest group | **Owner** | Root parent management group (= Tenant Root Group; `root_parent_management_group_id: ""`) | Accelerator prerequisite. We can self-assign it with the UAA above. It is visible in the Activity log. Removed after bootstrap. |
| Bootstrap window | Our guest group | **Owner** | Each platform subscription + the AI agents – production subscription | Accelerator prerequisite. Same as above. |
| Standing (created by bootstrap) | `apply` managed identity | Owner | Intermediate root management group | Default `role_assignments_bicep` |
| Standing (created by bootstrap) | `plan` managed identity | Reader + custom "ALZ Management Group What If" | Intermediate root management group | What-if runs with `--validation-level providerNoRbac` (Azure CLI ≥ 2.75.0) |
| Standing (created by bootstrap) | `plan` **and** `apply` managed identities | **Landing Zone Management Owner** | **Root `/`** | Default `bicep_tenant_role_assignment_enabled: true`, Bicep only. Module comment: needed "to deploy management groups and policy in the same deployment". **Conflicts with our rule "never RBAC at Tenant Root". See decision D1.** |
| After bootstrap | Our guests | Reader (Option A) or none | Intermediate root | Per delivery model in `AGENTS.md` |

Moving subscriptions **out of the Tenant Root Group** needs no permission on the root itself, only Owner on the subscription and write on the target (Microsoft Learn, *Manage management groups*: "if the target or the existing parent management group is the root management group, the permission requirements don't apply"). Fabric is not listed in `subscription_ids`, so the bootstrap never touches it.

## 3. Engineer workstation

| Item | Version / note |
|---|---|
| PowerShell | 7.4 or newer; run from `pwsh` |
| Azure CLI | ≥ 2.55.0 for bootstrap. **≥ 2.75.0** for the plan identity's what-if (`providerNoRbac`) |
| Git | Any supported |
| ALZ PowerShell module | `Install-PSResource -Name ALZ` (pin the version used) |
| Network | **No corporate proxy; not Cloud Shell** (both unsupported) |
| Sign-in | `az login --tenant <client-tenant-id>` with the **guest** account; then `az account set --subscription <management-subscription-id>` (the bootstrap uses the CLI's current subscription if `bootstrap_subscription_id` is empty) |
| Secrets | Tokens via env vars `TF_VAR_github_personal_access_token` and `TF_VAR_github_runners_personal_access_token`, never in `inputs.yaml` in a repo |

## 4. `inputs.yaml` (Bicep + GitHub): where each value comes from

Real values live only on the engineer's machine or in a password-manager share. Placeholders only in this repo.

| Key | Value for this engagement | From |
|---|---|---|
| `iac_type` | `"bicep"` (do not modify) | — |
| `bootstrap_module_name` | `"alz_github"` (do not modify) | — |
| `starter_module_name` | `"platform_landing_zone"` (do not modify) | — |
| `bootstrap_location` | `"eastus2"` | Checklist 4.1 |
| `starter_locations` | `["eastus2"]`. **One region only**: the Bicep starter defaults to two (`parLocations`), so trim the second region from the parameter files | Checklist 4.1; `AGENTS.md` |
| `root_parent_management_group_id` | `""` (Tenant Root Group). The bootstrap creates the intermediate root under it. | Decision 2026-11-30 |
| `subscription_ids.management` | Management subscription ID | Checklist 2.1 |
| `subscription_ids.connectivity` | Connectivity subscription ID | Checklist 2.1 |
| `subscription_ids.identity` / `.security` | **Reuse the Management subscription ID** (small-business pattern: only Management and Connectivity are required). Prove it in the lab first. | Checklist 2.1; decision D3 |
| `bootstrap_subscription_id` | Management subscription ID | Checklist 2.1 |
| `service_name` / `environment_name` / `postfix_number` | `alz` / `mgmt` / `1` (or the client's naming); sets bootstrap resource names | Checklist 4.11 |
| `use_self_hosted_runners` / `use_private_networking` | `false` / `false` (decided, D2). Example default is `true` / `true` | Decision D2 |
| `github_organization_name` | Client org name | Checklist 3.1 |
| `github_organization_domain_name` (optional) | `github.com`, or `<enterprise>.ghe.com` if they use GHE with data residency | Checklist 3.2 |
| `github_personal_access_token` | Token 1 (env var) | §5 |
| `github_runners_personal_access_token` | Token 2 (env var), only if self-hosted runners | §5 |
| `apply_approvers` | **GitHub usernames or team slugs** (the variable description says so; the example file shows an email placeholder) | Checklist 3.5 |
| `bicep_tenant_role_assignment_enabled` | `true` (default) unless D1 decides otherwise | Decision D1 |
| `move_subscriptions_to_target_management_group` | default (`true`): moves the listed platform subscriptions under the intermediate root | — |
| Runner VNet `virtual_network_address_space` etc. | Not used with option A. If private networking is ever on, replace the default `10.0.0.0/24` with a /24 from the client's range | Checklist 4.2 |

The **AI agents – production** subscription is not a bootstrap input. During the access window, after bootstrap, move it under the intermediate root (`az account management-group subscription add`). From then on the `apply` identity inherits Owner, and the Bicep templates place it in the Corp landing zone.

## 5. GitHub tokens (fine-grained, owned by the client org)

Create them in the client org on bootstrap day. **The creator must be an org owner** (checklist 3.3). If the org requires approval for fine-grained tokens, an owner approves them the same day (checklist 3.4).

| Token | Expiry | Repository access | Repository permissions (Read and write) | Organization permissions |
|---|---|---|---|---|
| 1 — "Azure Landing Zone" (bootstrap) | Next day | All repositories | Actions, Administration, Contents, Environments, Secrets, Variables, Workflows | Members (Read and write); Self-hosted runners (Read and write) only for org runner groups |
| 2 — "Azure Landing Zone Runners" (**not needed**: D2 = GitHub-hosted) | Long-lived (docs: "No Expiration", shorter suggested) | All, then restricted to the bootstrap repo after bootstrap | Administration | Self-hosted runners (Read and write) only for org runner groups |

**Hand-off risk (token 2):** the self-hosted runners keep using token 2 after we leave. If our engineer's account owns it, the runners break when we lose access. If self-hosted runners are kept, a **client-owned** account (or later a GitHub App) must create token 2. See D2.

The bootstrap creates in GitHub: the main repo, a separate templates repo (`use_separate_repository_for_templates: true`), environments with apply approval, an approvers team, branch policies, Actions variables, and a runner group if self-hosted runners are used (runner groups need GitHub Enterprise; the client has it). Org Actions policy must allow the Microsoft/Azure actions the workflows use (checklist 3.4).

## 6. What the bootstrap creates in Azure (Management subscription)

- Resource group(s) for identities and runners
- `plan` and `apply` user-assigned managed identities with federated credentials for the GitHub environments
- Custom role "ALZ Management Group What If" at the intermediate root
- The intermediate root management group under the Tenant Root Group, with the listed platform subscriptions moved under it
- Registration of 24 resource providers on each listed subscription (Authorization, Automation, Compute, ContainerInstance, ContainerRegistry, ContainerService, CostManagement, CustomProviders, DataProtection, Insights, Maintenance, ManagedIdentity, ManagedServices, Management, Network, OperationalInsights, OperationsManagement, PolicyInsights, RecoveryServices, Resources, Security, SecurityInsights, Storage, StreamAnalytics). The Foundry subscription will also need at least `Microsoft.CognitiveServices` and `Microsoft.App` (agent subnet delegation), plus any others the Foundry template uses (for example `Microsoft.KeyVault`, `Microsoft.Search`). Confirm the list in the lab and register them in the window.
- If self-hosted runners: container registry (builds the runner image), Azure Container Instances runners (2 vCPU / 4 GB each by default)
- If private networking: VNet (default /24), container-instances subnet, private-endpoints subnet, NAT gateway, public IP, private endpoints
- **No storage account for Bicep** (state storage is Terraform only)

## 7. Open decisions

| ID | Decision | Options | Recommendation |
|---|---|---|---|
| **D1** | Standing **Landing Zone Management Owner at root `/`** for the pipeline identities (Bicep default) | (a) Accept: Microsoft's default; the client approves it explicitly (checklist 1.3) and it is recorded as an exception to "nothing at Tenant Root". (b) Set `bicep_tenant_role_assignment_enabled: false` and rely on Owner at the intermediate root. | **Test (b) in the lab first** (kit and results table: `lab/d1/README.md`). If management group + policy deployments succeed, use (b). Otherwise (a), with client sign-off. Either way, the bootstrap engineer still needs UAA at `/` temporarily. |
| **D2** | Runners | See §7a | **Decided 2026-11-30: GitHub-hosted** for the platform pipeline. How agents reach private Foundry is decided after checklist 4.4 (§7a) |
| **D3** | Identity/Security subscription IDs | Reuse Management (no new subs) or provide separate ones | Reuse Management; prove in the lab |

## 7a. D2: runners (pros, cons, recommendation)

Priorities: **30-day go-live**, then cost, then ease of operation. Defaults below are from the bootstrap source (`alz/github`, `modules/azure`), read 2026-11-30.

**What the choice covers.** The platform pipeline deploys Bicep through **Azure Resource Manager**, which is a public endpoint even when the resources are private. Any runner that can reach `management.azure.com` works. The only Phase 1 job that needs to be **inside the network** is anything that talks to the **private Foundry data plane** (creating agents, uploading files, evaluations) once public network access is off.

| | **A. GitHub-hosted** (`use_self_hosted_runners: false`, `use_private_networking: false`) | **B. Self-hosted, private** (accelerator default: `true` / `true`) | **C. GitHub-hosted with Azure private networking** (GitHub runs the runners inside a subnet you delegate) |
|---|---|---|---|
| What gets built | Nothing in Azure | 2 × Azure Container Instances runners (2 vCPU / 4 GB each, always on), **Premium** container registry (Basic without private networking), VNet /24, NAT gateway, public IP, private endpoints, runner image build | A delegated subnet + GitHub network configuration (enterprise/org owner), larger runners |
| Fixed cost | **$0**. Uses the GitHub Enterprise included Actions minutes; platform runs are short and infrequent | **Roughly $250/mo** at list price (≈$170 runners, ≈$50 Premium registry, ≈$35 NAT gateway + IP). *Estimate, confirm in the pricing calculator.* That is most of the $300/mo platform budget. | Low fixed cost; **per-minute larger-runner billing** |
| Bootstrap-day risk (timeline) | **Lowest.** No image build, no ACI quota/zones, no private DNS, no runner registration | **Highest.** More to fail on day 10: registry image build, ACI zone support in East US 2, NAT/egress, runner registration with token 2, runner groups. Each failure costs a day. | Medium. Extra GitHub enterprise setup by the client (who knows little Azure) and a check that East US 2 is a supported region |
| Client asks | Fewest: no self-hosted runner policy, no token 2, no extra /24 | Extra /24 from their range; self-hosted runners allowed; a **client-owned account** must create long-lived token 2, or the runners break when we leave | Enterprise/org owner configures the network settings; subnet from their range |
| Ease of operation after hand-off | Nothing to patch or pay for | Client must keep runners running, rotate token 2 and update the runner image. They have little Azure experience. | Nothing to patch; GitHub manages the VMs |
| Reach private Foundry data plane | **No** | Yes (needs a route/peering to the Foundry spoke and private DNS) | Yes, if the subnet is in or peered to the Foundry spoke |
| Security | Ephemeral, GitHub-managed VMs; OIDC with no secrets; deploy calls come from GitHub's IP ranges | Runs inside the client network; private-only paths; long-lived PAT is the weak point | Ephemeral and inside the client network; no PAT |
| Reversibility | Two-way door: add runners later and change `runs-on` in the workflows (or re-run the bootstrap with its saved local state) | Two-way door, but removal leaves cleanup | Two-way door |

**Recommendation**

1. **Platform pipeline: A, GitHub-hosted.** It removes the riskiest part of bootstrap day, costs nothing fixed and needs fewer client asks. Nothing in the platform needs a private network path. Set both flags to `false` and drop token 2 from the checklist.
2. **Foundry agent deployment (data plane): decide when checklist 4.4 is answered, not on bootstrap day.** For Phase 1, the fastest route that meets the 30-day goal: the private Foundry account and project are deployed by Bicep through ARM (option A works). The agent definitions are created by one **small self-hosted runner in the Foundry spoke**, added only if a pipeline actually needs it (a single container or a B-series VM, roughly $30–70/mo, *estimate*). Otherwise they are created by an engineer through the Bastion Developer path already planned. Consider **C** in Phase 2, once the client's GitHub enterprise is settled and East US 2 support is confirmed.
3. **Not B for Phase 1.** It costs most of the platform budget, adds the most failure points on the critical path and leaves the client a long-lived token to manage.

Rehearse A in the lab with the same pinned versions (go/no-go, §8).

## 7b. Notes from the lab run (2026-11-30)

- The approval gate is a **GitHub team only**: the bootstrap sets the team as reviewer on the apply environment. If `apply_approval_team_creation_enabled: false`, then `existing_team_name` is required, otherwise the plan fails. The client run keeps team creation on.
- The plan builds about 441 resources (mostly GitHub files and settings) in about 3.5 minutes. `Deploy-Accelerator` downloads Terraform itself.
- **Telemetry:** the bootstrap includes an AVM telemetry resource that sends Microsoft the tenant and subscription IDs. Tell the client, and offer the opt-out if they want it.
- The Bicep starter's hub defaults are expensive (Firewall Standard, DDoS plan, VPN and ExpressRoute gateways, Bastion Standard, two regions, 365-day retention). Change them before the first deploy: runbook section D.
- Step-by-step for the client run: `docs/bootstrap-runbook.md`.

## 8. Go / no-go for bootstrap day

- [ ] Lab rehearsal of the same pinned versions passed in the personal tenant (D1 and D3 tested there)
- [ ] Exception `pre-engagement-tenant-assessment-required` cleared (read-only check of root policy, root RBAC and Fabric, using the Owner/UAA access before anything is deployed)
- [ ] Guest sign-in works with MFA; Conditional Access doesn't block the guest (`az login --tenant …` succeeds)
- [ ] `az role assignment list --scope "/" --assignee <guest-object-id>` shows User Access Administrator
- [ ] Owner on the Tenant Root Group and on the Management, Connectivity and AI agents – production subscriptions
- [ ] Subscription IDs, region, IP range (and runner /24 only if D2 ends up as B) confirmed in writing
- [ ] Engineer is an org owner in the client's GitHub org; fine-grained tokens allowed (and approved if required); Actions policy allows the needed actions; approvers' GitHub usernames known
- [ ] Workstation versions per §3; tokens in env vars
- [ ] What-if/preview output captured for the PR (rule: what-if before every create)

## 9. Closing the window

1. Remove our Owner at the Tenant Root Group and on the subscriptions, and our UAA at `/`. Drop to Reader on the intermediate root (Option A) or nothing.
2. Revoke token 1 (it expires anyway). Transfer or replace token 2 if used.
3. Reduce our GitHub role from org owner to Write on the two repos.
4. Client GA confirms with `az role assignment list --scope "/" --all` and the Tenant Root Group IAM blade. Record the date in `docs/discovery.md`.

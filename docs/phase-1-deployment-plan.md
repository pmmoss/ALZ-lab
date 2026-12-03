# Phase 1 deployment plan

**Date:** 2026-12-03. **Target:** production agents live by 2026-12-30. **Commands:** `docs/bootstrap-runbook.md`. **Client actions:** `CLIENT-TODO.md`.

**Goal:** the client’s GitHub Enterprise deploys one East US 2 landing zone, and one private Foundry production subscription under Corp.

**Who runs bootstrap:** the client Global Administrator, on a screen share, from files we prepare. We do not take User Access Administrator at `/`. He turns Access management for Azure resources on, runs the command, and turns it off.

**Do not deploy** `accelerator/config`. That folder is the local quick start. It is two regions, Firewall Standard, DDoS, VPN, ExpressRoute, Bastion Standard, 365-day retention, Sentinel off, and enforced deny policies.

## Gate

Nothing is deployed in the client tenant until all three are true.

- [ ] `CLIENT-TODO.md` is done, including his yes or no on the permanent pipeline role at `/` (checklist 1.3, decision D1).
- [ ] The same pinned versions have passed in the personal lab, including D1 and D3 (`docs/bootstrap-readiness.md` §8).
- [ ] The read-only tenant check has cleared exception `pre-engagement-tenant-assessment-required`. The hierarchy-settings page is still unread. A Global Administrator opens Management groups → Settings on the Tenant Root Group and records two values: the default management group for new subscriptions, and whether creating a management group requires write permission. He does not change either value.

Stop the deploy if the check finds any Deny or DeployIfNotExists at the Tenant Root Group other than Microsoft’s mandatory MFA policies, an existing `alz` management group, or anything unexpected on the Fabric subscription.

## What this deploy produces

```
Tenant Root Group
└── alz                          nothing assigned here except the group itself
    ├── platform
    │   ├── management           Management subscription
    │   ├── connectivity         Connectivity subscription
    │   ├── identity             no subscription (reuses Management, D3)
    │   └── security             no subscription (reuses Management, D3)
    ├── landingzones
    │   ├── corp                 AI agents – production  ← Foundry lives here
    │   ├── online               empty until Phase 2
    │   └── local                empty
    ├── sandbox
    └── decommissioned
```

Fabric stays at the Tenant Root Group. It is not in any placement list.

| Piece | Where | What |
|---|---|---|
| Logging | Management subscription, East US 2 | Log Analytics, 90-day interactive retention, Sentinel on. Audit tables at 1 year: SigninLogs, AuditLogs, AzureActivity, SecurityAlert, SecurityIncident |
| Network | Connectivity subscription | One hub VNet from the client’s range (checklist 4.2). Azure Firewall Basic. Private DNS zones and a DNS Private Resolver. No DDoS plan, no VPN gateway, no ExpressRoute gateway, no Bastion |
| Foundry | Corp, AI agents – production | One Foundry account, a project per app, a spoke peered to the hub, a `/24` subnet delegated to `Microsoft.App/environments`, private endpoints for Foundry, Cosmos DB, Storage, and AI Search |
| DNS for those endpoints | Connectivity subscription | The private DNS zones. They are not created again in Corp |
| Pipeline | Client GitHub Enterprise | Two repos, plan and apply identities, GitHub-hosted runners, apply requires his approvers |

Address space must not use `172.30.0.0/16` or `172.31.0.0/16`. Those ranges are reserved by Foundry Agent Service.

## Order

### 1. Prepare inputs

Work from `bootstrap/client/`. Real IDs stay in `inputs.local.yaml` and the workbook, never in git.

- `bootstrap_module_name`: `alz_github`
- `iac_type`: `bicep`
- `bootstrap_location` and the single starter location: `eastus2`
- `root_parent_management_group_id`: `""` (parent is the Tenant Root Group)
- `subscription_ids.management` and `bootstrap_subscription_id`: Management subscription
- `subscription_ids.connectivity`: Connectivity subscription
- `subscription_ids.identity` and `subscription_ids.security`: the same ID as Management
- Do not put the AI agents – production subscription or the Fabric subscription in `subscription_ids`
- `use_self_hosted_runners` / `use_private_networking`: `false` / `false`
- `bicep_tenant_role_assignment_enabled`: `false` if the lab passed that way and he answered no to checklist 1.3. Otherwise `true`, and only after his written yes

### 2. Lab

In the personal tenant, with the pinned versions (ALZ module 7.1.5, bootstrap modules v7.3.2, starter v2.5.0):

- [ ] Bootstrap apply succeeds with GitHub-hosted runners
- [ ] D1: a full governance deployment succeeds with `bicep_tenant_role_assignment_enabled: false`, and `check-d1.sh` shows no role at `/` except the operator’s temporary access
- [ ] D3: Identity and Security placements accept the Management subscription ID without moving a second subscription
- [ ] What-if of the trimmed platform (step 4 below) shows one region, Firewall Basic, and no DDoS, VPN, ExpressRoute, or Bastion

### 3. Screen share

He completes `CLIENT-TODO.md` on the call. Workstation, not Cloud Shell.

He runs `Deploy-Accelerator` from `docs/bootstrap-runbook.md` section C, with the local input files from step 1. Before he types yes, the plan must show:

- two user-assigned identities, no app registrations
- subscription placement for Management and Connectivity only
- two GitHub repos and one approvers team
- no container instances, registry, VNet, or NAT gateway
- nothing destroyed
- the Fabric subscription absent

The `alz_tenant` role assignments appear only if he answered yes to checklist 1.3.

### 4. Change the starter before the first deploy

Clone the repo the bootstrap just created. On a branch, edit before any CD apply.

| File | Change |
|---|---|
| Every `.bicepparam` | `parLocations` = `['eastus2']` only. Delete the second hub block |
| `templates/networking/hubnetworking/main.bicepparam` | Firewall SKU `Basic`. DDoS, VPN, ExpressRoute, and Bastion all `deploy*: false`. Hub prefix and subnets from checklist 4.2 |
| `templates/core/logging/main.bicepparam` | Retention `90`. `parLogAnalyticsWorkspaceSolutions` includes `SecurityInsights` |
| Management-group `.bicepparam` files | Audit only. In starter v2.5.0 this property is a **list of assignment names**, not a boolean. List every assignment that would otherwise enforce. Do not set the property to `true` |
| Policy parameters | `emailSecurityContact` from checklist 4.7 |

Also assign the built-in ISO 27001 and SOC 2 initiatives in audit mode at `alz`, and turn on those standards in Defender for Cloud regulatory compliance. Nothing is assigned at the Tenant Root Group.

Open a PR. The plan identity’s what-if goes in the PR. He approves the apply in GitHub. Expected stack order: int-root → platform and children → landing zones and corp → decommissioned and sandbox → logging → hub networking. Run the pipeline once more with no changes. It must change nothing.

### 5. Foundry

Only after step 4 is steady, and only after checklist 4.4 is answered. The network mode is fixed when the Foundry account is created.

- [ ] Move the AI agents – production subscription under `alz`, then place it in `corp` through `subscriptionsToPlaceInManagementGroup` in the landingzones-corp parameter file
- [ ] Register `Microsoft.CognitiveServices` and `Microsoft.App` on that subscription
- [ ] A separate PR deploys the spoke and the private Foundry account with the sub-vending module
- [ ] Paid Defender plans on this production subscription
- [ ] Agents go in through the path 4.4 chooses. The platform pipeline stays on GitHub-hosted runners. A small runner inside the spoke is added only if a pipeline must call the private Foundry data plane

### 6. Close the window

- [ ] He confirms the assignments at `/`. With a no on checklist 1.3, there is no new assignment there. With a yes, the only new ones are the two pipeline identities
- [ ] Our GitHub org-owner role drops to Write on the two repos. The bootstrap token is revoked
- [ ] His administrator sends Entra sign-in and audit logs to the workspace (checklist 4.10) and the five audit tables are set to 1 year
- [ ] Record the dates in the workbook and in `docs/discovery.md`

## Out of this deploy

Cloudflare, the subscription vending workflow, a non-production Foundry subscription, deny-mode policy, and moving Fabric.

# Runbook: FDE landing zone bootstrap (ALZ accelerator, Bicep, GitHub)

**Internal.** Client actions are in [`CLIENT-TODO.md`](../CLIENT-TODO.md).

**Pinned versions:** ALZ PowerShell module **7.1.5** · `accelerator-bootstrap-modules` **v7.3.2** · `alz-bicep-accelerator` starter **v2.5.0**.

**Rules:** real IDs only in git-ignored `bootstrap/client/*.local.yaml` and `.out/`. What-if before every deploy. Never assign policy at the Tenant Root Group or `/`. Never place the Fabric subscription.

**Not yet rehearsed end to end.** A lab run with these versions reached the plan stage (about 441 resources) but was never applied.

## What gets built

```text
Tenant Root Group                (Fabric stays here; Dev-Foundry and QA-Foundry too unless FDE says otherwise)
└── alz                          policies in audit-only mode
    ├── platform
    │   ├── management           Management + Security subscription: logging, Sentinel, bootstrap identities
    │   ├── identity             Identity subscription (empty)
    │   ├── connectivity         Connectivity subscription (empty until networking, section F)
    │   └── security             no subscription (Security reuses Management)
    ├── landingzones
    │   ├── corp                 PRD-Foundry (empty until FDE adds Foundry)
    │   ├── online               empty
    │   └── local                empty
    ├── sandbox                  Sandbox subscription
    └── decommissioned
```

Plus, in FDE's GitHub org: repos `<prefix>-mgmt` (Bicep) and `<prefix>-mgmt-templates` (reusable workflows), `plan` and `apply` managed identities with OIDC, and an approvers team on the apply environment. GitHub-hosted runners. **No networking and no Foundry resources.**

## A. Before setup day

- [ ] `CLIENT-TODO.md` section 1 answered: GitHub org name, 2+ FDE approver usernames, Fabric subscription, prefix, alert emails, and the **yes/no on Landing Zone Management Owner at `/`**.
  - Yes → `bicep_tenant_role_assignment_enabled: true` (Microsoft's default).
  - No → `false`. Untested: expect a possible failure on the int-root stack or the subscription placements, and be ready to fall back to `true` with FDE's agreement.
- [ ] Screen share booked with FDE's Global Admin and GitHub org owner (15 minutes).
- [ ] Workstation (not Cloud Shell, no proxy):

  ```bash
  pwsh -v                       # 7.4+
  az version                    # azure-cli 2.75.0+
  pwsh -c "Install-PSResource -Name ALZ -Version 7.1.5; Install-PSResource -Name Az.Resources"
  ```

- [ ] Input files built and checked:

  ```bash
  cd bootstrap/client
  cp inputs.example.yaml inputs.local.yaml      # fill in real values
  python3 ../build-plz.py platform-landing-zone.overrides.yaml platform-landing-zone.local.yaml v2.5.0
  grep -n "<" inputs.local.yaml                 # must print nothing
  ```

Keep a timed access log (every grant and removal) in the hand-off note.

## B. Setup day

### B1. Global Admin (FDE does it, we guide)

1. Invite our engineers as guests, add them to one group, check Conditional Access lets them in.
2. Entra ID → Properties → "Access management for Azure resources" = **Yes** → Save, then:

   ```bash
   az login --tenant <client-tenant-id>
   az role assignment create --assignee-object-id <guest-group-object-id> --assignee-principal-type Group --role "User Access Administrator" --scope "/"
   ```

3. "Access management for Azure resources" back to **No** → Save.

### B2. Our guest: bootstrap roles

```bash
az logout; az login --tenant <client-tenant-id>          # guest account
TRG="/providers/Microsoft.Management/managementGroups/<client-tenant-id>"
G=<guest-group-object-id>
az role assignment create --assignee-object-id $G --assignee-principal-type Group --role Owner --scope "$TRG"
for S in <management-subscription-id> <identity-subscription-id> <connectivity-subscription-id> <prd-foundry-subscription-id> <sandbox-subscription-id>; do
  az role assignment create --assignee-object-id $G --assignee-principal-type Group --role Owner --scope "/subscriptions/$S"
done
```

Sign out and back in.

### B3. Read-only tenant check

```bash
az policy assignment list --scope "$TRG" --query "[?scope=='$TRG'].{name:displayName, enforcement:enforcementMode}" -o table
az role assignment list --scope "/" --query "[?scope=='/'].{role:roleDefinitionName, principal:principalName}" -o table
az account management-group list -o table
az policy assignment list --subscription <fabric-subscription-id> -o table
az account management-group hierarchy-settings list --name <client-tenant-id> -o json
```

Microsoft's mandatory-MFA policies at root are fine. **Stop** on any other Deny or DeployIfNotExists at root, an existing `alz` management group, or anything unexpected on Fabric.

### B4. GitHub token (FDE org, as org owner)

Fine-grained token: resource owner = FDE org, expiry = tomorrow, all repositories. Repository **Read and write**: Actions, Administration, Contents, Environments, Secrets, Variables, Workflows. Organization: **Members: Read and write**. If the org requires approval, the owner approves it now. **Never paste it anywhere but the prompt in B5.**

### B5. Run the bootstrap

```bash
cd bootstrap/client
az account set --subscription <management-subscription-id>
read -rs "?GitHub token: " TF_VAR_github_personal_access_token && export TF_VAR_github_personal_access_token && echo
pwsh -NoProfile -c "Deploy-Accelerator -inputs ./inputs.local.yaml, ./platform-landing-zone.local.yaml -output ./.out/bootstrap-output -bootstrap_module_version v7.3.2 -starter_module_version v2.5.0"
```

Keep `bootstrap/client/.out/`: it holds the bootstrap's Terraform state (E4).

### B6. Read the plan with FDE before typing "yes"

| Look for | Expected |
|---|---|
| `azurerm_role_assignment.alz_tenant` | 2 at `/` if FDE said yes; 0 if no |
| `azurerm_user_assigned_identity` | 2 (`plan`, `apply`); no app registrations |
| `azapi_resource.subscription_placement` | Management, Identity, Connectivity only. Never Fabric, the Foundry subs or Sandbox |
| `github_repository` | 2 in FDE's org |
| `github_team` | 1 approvers team with FDE's usernames |
| Container instances, registry, VNet, NAT | None |
| "to destroy" | 0 |

Anything else → "no", fix the inputs, re-run.

### B7. Apply and verify

```bash
az identity list --resource-group rg-<prefix>-mgmt-identity-eastus2-1 --subscription <management-subscription-id> -o table
az account management-group show -n alz -e -r -o table
az role assignment list --scope "/" --query "[?scope=='/'].{role:roleDefinitionName, principal:principalName}" -o table
```

In GitHub: two repos, approvers team, `plan` and `apply` environments, with the team as required reviewer on `apply`.

## C. First deploy: trim the starter

`network_type: "none"` leaves networking out of the CI/CD workflows. The `templates/networking/` files are still in `<prefix>-mgmt`; nothing deploys them. Clone `<prefix>-mgmt`, branch, change:

| File | Parameter | Default | Set to | Why |
|---|---|---|---|---|
| all `.bicepparam` | `parLocations` | 2 regions | `['eastus2']` | One region |
| `templates/core/logging/main.bicepparam` | `parLogAnalyticsWorkspaceLogRetentionInDays` | `365` | `90` | Cost; audit tables get 1 year in D2 |
| same | `parLogAnalyticsWorkspaceSolutions` | includes `SecurityInsights` | keep | Sentinel |
| mgmt-group `.bicepparam` files | `managementGroupDoNotEnforcePolicyAssignments` | `[]` | names of every assignment that would enforce (a **list** in v2.5.0) | Audit-only |
| `landingzones`, `platform-connectivity` | `managementGroupExcludedPolicyAssignments` | `[]` | `['Enable-DDoS-VNET']` | No DDoS plan, ever |
| `landingzones-corp` | `managementGroupExcludedPolicyAssignments` | `[]` | `['Deploy-Private-DNS-Zones']` | No hub DNS zones yet; remove in F |
| `platform-security` | `subscriptionsToPlaceInManagementGroup` | `['{{security_subscription_id}}']` | `[]` | Security reuses Management |
| `landingzones-corp` | `subscriptionsToPlaceInManagementGroup` | `[]` | `['<prd-foundry-subscription-id>']` | Code owns placement |
| `sandbox` | `subscriptionsToPlaceInManagementGroup` | `[]` | `['<sandbox-subscription-id>']` | Code owns placement |
| policy parameters | `emailSecurityContact` | placeholder | FDE's alert email | Defender alerts |

Before merging, move PRD-Foundry and Sandbox under `alz` so the apply identity inherits Owner on them:

```bash
for S in <prd-foundry-subscription-id> <sandbox-subscription-id>; do
  az account management-group subscription add --name alz --subscription $S
done
```

Then: PR → CI what-if (paste the summary into the PR) → FDE reviews and merges → FDE approves CD. Order: int-root → platform → landingzones → decommissioned/sandbox → logging. Run CD once more; it must change nothing.

## D. After the first deploy

1. Dev-Foundry and QA-Foundry: leave at the Tenant Root Group unless FDE asks otherwise.
2. FDE's Global or Security Admin sends Entra sign-in and audit logs to the workspace. Set 1-year retention on SigninLogs, AuditLogs, AzureActivity, SecurityAlert, SecurityIncident.

## E. Close the window (within 10 business days of B1)

1. Remove the guest group's Owner on the Tenant Root Group and subscriptions, and its User Access Administrator at `/`.
2. Give the group Reader on `alz` (FDE can remove it).
3. Revoke the token. FDE's org owner reduces us to Write on the two repos.
4. Hand `bootstrap/client/.out/` (Terraform state for identities, repos, team) to FDE securely, or agree they re-run the bootstrap if they ever change it.
5. FDE's Global Admin confirms `az role assignment list --scope "/" --query "[?scope=='/']"` shows only their admins, plus the two pipeline identities if they said yes.
6. Send FDE the hand-off note: access log, section F below.

## F. Later (FDE): add networking by PR, then Foundry

Don't re-run the bootstrap; it overwrites repo files.

**PR 1, `<prefix>-mgmt-templates`:** in `.github/workflows/cd-template.yaml` and `ci-template.yaml`, add a `networking-hubnetworking` boolean input and Plan/Deploy steps copied from `core-logging`, with `templateFilePath: 'templates/networking/hubnetworking/main.bicep'`, `templateParametersFilePath: 'templates/networking/hubnetworking/main.bicepparam'`, `subscriptionId: '${{ env.SUBSCRIPTION_ID_CONNECTIVITY }}'`, `deploymentType: 'subscription'`. Last, after logging.

**PR 2, `<prefix>-mgmt`:** in `.github/workflows/cd.yaml` and `ci.yaml`, add a `networking` group input and pass `networking-hubnetworking:` like `core-logging`. Then edit `templates/networking/hubnetworking/main.bicepparam`:

| Parameter | Default | Set to |
|---|---|---|
| `parLocations` | 2 regions | `['eastus2']`; delete the second hub block |
| `azureFirewallSettings.azureSkuTier` | `Standard` | `Basic`, or no firewall if egress filtering isn't needed yet |
| `deployDdosProtectionPlan` | `true` | `false` |
| `deployVpnGateway` | `true` | `false` unless something must reach the office |
| `deployExpressRouteGateway` | `true` | `false` |
| `deployBastion` | `true` (Standard) | `false` |
| `deployDnsPrivateResolver` | `true` | `false` unless office or VPN clients need private DNS |
| hub `addressPrefixes` and subnets | `10.0.0.0/…` | FDE's range; no overlap; not `172.30/16` or `172.31/16` |

Remove `Deploy-Private-DNS-Zones` from the corp exclusion list. What-if in the PR, FDE approves, CD deploys, second run changes nothing.

**Then Foundry**, its own PR, in PRD-Foundry: a spoke peered to the hub, a `/24` subnet delegated to `Microsoft.App/environments`, private endpoints in the hub zones, `Microsoft.CognitiveServices` and `Microsoft.App` registered. Decide first how staff use the agents (Teams/Copilot, web app or portal): the Foundry network mode is fixed when the account is created.

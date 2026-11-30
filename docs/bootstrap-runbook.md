# Bootstrap runbook: client tenant + client GitHub (ALZ accelerator, Bicep)

**Internal, step by step.** Track every value and step in **`docs/bootstrap-workbook.xlsx`**. Background and reasons are in `docs/bootstrap-readiness.md`. Placeholders only in this repo: real IDs live in the workbook copy kept in the password manager / client share, and in git-ignored `*.local.yaml` files.

**Pinned versions** (latest on 2026-11-30): ALZ PowerShell module **7.1.5** · `accelerator-bootstrap-modules` **v7.3.2** · `alz-bicep-accelerator` starter **v2.5.0**.

**What the lab proved so far (2026-11-30, personal tenant):** with these versions, `Deploy-Accelerator` downloads Terraform, reads both input files and builds a plan of about **441 resources** in about **3.5 minutes**. The plan failed in the lab only because team creation was off and no existing team was given. On the client run, team creation stays **on**: you're org owner (checklist 3.3). The **apply has not been run in the lab yet**, and **D1 is untested**, so this runbook uses Microsoft's default (`bicep_tenant_role_assignment_enabled: true`), which the client approves in checklist 1.3.

---

## A. Before setup day

| # | Step | Done when |
|---|---|---|
| A1 | Send `implementation-access-checklist.docx` | Workbook "Client asks": every row has a requested date |
| A2 | Chase answers; record each in the workbook as it arrives | All rows **Received**, or **Default OK** where a default applies |
| A3 | Book a 30-minute screen share with the client's Global Admin for checklist 1.1–1.2 | Date in workbook |
| A4 | Confirm the setup date with the GitHub org owner (they make you owner for the day, 3.3) | Date in workbook |
| A5 | Prepare your workstation (section B) | Section B rows ticked |

**Go / no-go for setup day:** workbook "Client asks" rows 1.1, 1.2, 1.3, 2.1, 2.3, 3.1–3.5, 4.1, 4.2, 4.11 are Received. Rows 4.4 and 4.9 can follow before the Foundry step (section E).

## B. Your workstation (once)

```bash
pwsh -v                       # 7.4+
az version                    # azure-cli 2.75.0+
git --version
pwsh -c "Install-PSResource -Name ALZ -Version 7.1.5; Install-PSResource -Name Az.Resources"
```

No corporate proxy, no Cloud Shell. Clone this repo; you'll work from `bootstrap/client/`.

## C. Setup day

### C1. Global Admin screen share (client does it, you guide)

1. **Guests (1.1).** They invite your engineers, add them to the group, and check Conditional Access lets the guests sign in.
2. **Setup access (1.2).** Entra ID → Properties → "Access management for Azure resources" = **Yes** → Save. Then they run this (the group's object ID comes from Entra → Groups):

   ```bash
   az login --tenant <client-tenant-id>
   az role assignment create --assignee-object-id <guest-group-object-id> --assignee-principal-type Group --role "User Access Administrator" --scope "/"
   ```

   Then "Access management for Azure resources" back to **No** → Save. Record the time in the workbook "Access log".

### C2. Sign in as your guest and give yourself the bootstrap roles

```bash
az logout; az login --tenant <client-tenant-id>          # your guest account
az account show --query "{tenant:tenantId, user:user.name}"
ME=$(az ad signed-in-user show --query id -o tsv)
TRG="/providers/Microsoft.Management/managementGroups/<client-tenant-id>"
az role assignment create --assignee-object-id <guest-group-object-id> --assignee-principal-type Group --role Owner --scope "$TRG"
for S in <management-subscription-id> <connectivity-subscription-id> <ai-prod-subscription-id>; do
  az role assignment create --assignee-object-id <guest-group-object-id> --assignee-principal-type Group --role Owner --scope "/subscriptions/$S"
done
```

Sign out and back in so the new roles apply. Record each grant in "Access log".

### C3. Read-only tenant check (clears exception `pre-engagement-tenant-assessment-required`)

```bash
az policy assignment list --scope "$TRG" --query "[?scope=='$TRG'].{name:displayName, enforcement:enforcementMode}" -o table
az role assignment list --scope "/" --query "[?scope=='/'].{role:roleDefinitionName, principal:principalName}" -o table
az role assignment list --scope "$TRG" --query "[?scope=='$TRG'].{role:roleDefinitionName, principal:principalName}" -o table
az account management-group list -o table
az policy assignment list --subscription <fabric-subscription-id> -o table
az account management-group hierarchy-settings list --name <client-tenant-id> -o json
```

**Expect** Microsoft's mandatory-MFA policies (Deny / DenyAction on resource write and delete). They don't affect managed identities, so they're fine. **Stop** if there's any other Deny or DeployIfNotExists at root, an existing `alz` management group, or anything unexpected on the Fabric subscription. Record the result in the workbook and in `docs/discovery.md` "Exceptions".

### C4. Build the input files

```bash
cd bootstrap/client
cp inputs.example.yaml inputs.local.yaml      # fill from workbook "Inputs"
python3 ../build-plz.py platform-landing-zone.overrides.yaml platform-landing-zone.local.yaml v2.5.0
grep -n "<" inputs.local.yaml                 # must print nothing
```

### C5. GitHub token 1 (in the **client** org, as org owner)

GitHub → Settings → Developer settings → Fine-grained tokens → Generate:

- Resource owner: the client org · Expiry: tomorrow · Repository access: All repositories
- Repository permissions, **Read and write**: Actions, Administration, Contents, Environments, Secrets, Variables, Workflows
- Organization permissions: **Members: Read and write** (creates the approvers team)
- If the org requires approval, an owner approves it now.

**Never paste it into chat, email or a file.** It goes only into the hidden prompt in C6.

### C6. Run the bootstrap

```bash
az account set --subscription <management-subscription-id>
read -rs "?GitHub token 1: " TF_VAR_github_personal_access_token && export TF_VAR_github_personal_access_token && echo
pwsh -NoProfile -c "Deploy-Accelerator -inputs ./inputs.local.yaml, ./platform-landing-zone.local.yaml -output ./.out/bootstrap-output -bootstrap_module_version v7.3.2 -starter_module_version v2.5.0"
```

The `bootstrap/client/.out/` folder is git-ignored. **Keep it:** it holds the bootstrap's Terraform state (see F4).

### C7. Read the plan before typing "yes"

Save the plan output, then check:

| Look for | Expected |
|---|---|
| `azurerm_role_assignment.alz_tenant` | 2 (plan + apply identities, "Landing Zone Management Owner", scope `/`), because D1 = default |
| `azurerm_user_assigned_identity` | 2 (`plan`, `apply`); **no** app registrations |
| `azapi_resource.subscription_placement` | Only Management and Connectivity. **Never** the Fabric subscription |
| `github_repository` | 2 (`<prefix>-mgmt`, `<prefix>-mgmt-templates`) in the client org |
| `github_team` | 1 approvers team, with the usernames from 3.5 |
| Container instances, registry, VNet, NAT | **None** (D2 = GitHub-hosted) |
| "to destroy" | **0** |

Anything else unexpected → answer "no", fix the inputs, and re-run.

### C8. Apply and verify

Type `yes`. When it finishes:

```bash
az identity list --resource-group rg-<prefix>-mgmt-identity-eastus2-1 --subscription <management-subscription-id> -o table
az account management-group show -n alz -e -r -o table
az role assignment list --scope "/" --query "[?scope=='/'].{role:roleDefinitionName, principal:principalName}" -o table
```

In GitHub, check the two repos, the approvers team, and the plan/apply environments (the apply environment has the team as required reviewer). Tick "Setup day" in the workbook.

## D. Before the first deploy: change the starter defaults

The Bicep starter defaults are **expensive** and don't match our decisions. Clone `<prefix>-mgmt`, branch, and change these **before** the first CD run.

| File (in repo) | Parameter | Starter default | Set to | Why |
|---|---|---|---|---|
| all `.bicepparam` | `parLocations` | 2 regions | `['eastus2']` only; delete the second hub block in hub networking | One region |
| `templates/networking/hubnetworking/main.bicepparam` | `azureFirewallSettings.azureSkuTier` | `Standard` | `Basic` | Decision: Firewall Basic |
| same | `ddosProtectionPlanSettings.deployDdosProtectionPlan` | `true` | `false` | No DDoS plan (roughly $2,900/mo saved) |
| same | `vpnGatewaySettings.deployVpnGateway` | `true` | `false` | No on-prem (4.3); add only if 4.9 = yes (P2S) |
| same | `expressRouteGatewaySettings.deployExpressRouteGateway` | `true` | `false` | No ExpressRoute |
| same | `bastionHostSettings.deployBastion` | `true` (Standard) | `false` | Discovery §13.6: Bastion Developer per VM network when needed |
| same | hub `addressPrefixes` and subnets | `10.0.0.0/…` | From the client range (4.2) | Must not overlap. Avoid `172.30/16`, `172.31/16` (Foundry reserved) |
| `templates/core/logging/main.bicepparam` | `parLogAnalyticsWorkspaceLogRetentionInDays` | `365` | `90` | Decision; audit tables get 1 year separately (E4) |
| same | `parLogAnalyticsWorkspaceSolutions` | includes `SecurityInsights` | keep | Sentinel at launch |
| mgmt-groups `.bicepparam` files | `managementGroupDoNotEnforcePolicyAssignments` | `false` | `true` | Phase 1 is audit-only; deny cutover is Phase 2 |
| policy parameters | security contact email (search `emailSecurityContact`) | placeholder | from 4.7 | Defender alerts |

Then:

1. Open a PR. CI runs **what-if** with the plan identity. Paste the what-if summary into the PR (rule: what-if before every create).
2. The client reviews. Merge.
3. CD asks for approval from the approvers team. The client approves.
4. Stacks run in order: int-root → platform (+ children, RBAC) → landingzones (+ corp, RBAC) → decommissioned/sandbox → logging → hub networking. Record each result in workbook "Setup day".
5. Run CD again with no changes. It must succeed without changing anything.

## E. Production subscription and Foundry

| # | Step |
|---|---|
| E1 | Move the AI agents – production subscription under the intermediate root: `az account management-group subscription add --name alz --subscription <ai-prod-subscription-id>` (the apply identity then inherits Owner) |
| E2 | Add it to the Corp placement in the landingzones-corp `.bicepparam` (`subscriptionsToPlaceInManagementGroup`) via PR, so the code owns the placement |
| E3 | Register the providers: `Microsoft.CognitiveServices`, `Microsoft.App` and any others the Foundry template uses |
| E4 | Client admin sends Entra sign-in/audit logs to the workspace (4.10). Set 1-year retention on the audit tables (SigninLogs, AuditLogs, AzureActivity, SecurityAlert, SecurityIncident) |
| E5 | Foundry spoke + private Foundry account via the sub-vending module (separate PR); agent deployment path per 4.4 (see readiness §7a) |

## F. Close the window (target ≤ 10 business days after C1)

| # | Step |
|---|---|
| F1 | Remove the guest group's Owner on the Tenant Root Group and on the subscriptions, and its UAA at `/` (commands in workbook "Access log") |
| F2 | Option A: give the group Reader on `alz`. Option B: nothing |
| F3 | Revoke token 1 (it expires anyway). Org owner reduces you to Write on the two repos |
| F4 | Hand the bootstrap output folder (Terraform state for the identities, repos and team) to the client securely, or agree they'll re-run the bootstrap if they ever need to change it. Their repo itself is Bicep only |
| F5 | Client GA confirms: `az role assignment list --scope "/" --query "[?scope=='/']"` shows only the two pipeline identities and their own admins |
| F6 | Record dates in the workbook and in `docs/discovery.md` |

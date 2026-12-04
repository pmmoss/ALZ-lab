# Setup call

**You do every step on your PC. We watch on the screen share. We do not get an Azure account, a guest invite, or a GitHub role.**

Today creates the folder structure for your subscriptions, report-only rules, logging, and two GitHub repos that deploy later changes. No network and no AI agents today.

Use a normal PC. Azure Cloud Shell will not work. You need to be a **Global Administrator** and an **owner of the GitHub organization**.

## Before you share your screen

- [ ] This table is right. Fabric is not in it. Leave Fabric where it is. Do not create any management groups.

| Subscription | Today |
| --- | --- |
| Management + Security | Logging and the setup's own resources |
| Identity | Put in the structure, left empty |
| Connectivity | Put in the structure, left empty |
| PRD-Foundry | Put under Corp, left empty |
| Sandbox | Put under Sandbox, left empty |
| Dev-Foundry, QA-Foundry | Leave them where they are |

- [ ] GitHub **organization** name (the name in the org URL, not the enterprise name `factory-direct-enterprises`).
- [ ] GitHub usernames of **two or more of your staff** who will approve production changes.
- [ ] A short name prefix, such as `fde`.
- [ ] Email address for security alerts.
- [ ] Yes or no: may the two deployment identities keep the role "Landing Zone Management Owner" at the top of Azure? **Yes** is Microsoft's default.

Have this folder open: `bootstrap\client`. It contains `inputs.local.yaml` and `platform-landing-zone.local.yaml`.

In `inputs.local.yaml` set `service_name` to the prefix, `github_organization_name` to the org name, and `apply_approvers` to those usernames. Leave `github_personal_access_token` empty.

## 1. Install the tools (once)

In PowerShell:

```powershell
winget install --id Microsoft.PowerShell -e
winget install --id Microsoft.AzureCLI -e
```

Close that window, open **PowerShell 7** (`pwsh`), then:

```powershell
Install-PSResource -Name ALZ -Version 7.1.5 -TrustRepository
Install-PSResource -Name Az.Resources -TrustRepository
pwsh -v
az version
```

## 2. Turn on your own Azure access

Entra admin center → **Entra ID** → **Properties** → **Access management for Azure resources** = **Yes** → Save.

This gives **your** Global Admin account permission at the top of Azure. It does not give us anything.

Wait one minute, then sign in fresh. An old sign-in cannot see the top group, and Azure reports that as "management group not found".

```powershell
az logout
az login --tenant <tenant-id>
az account show --query "{user:user.name, tenant:tenantId}" -o json
az account management-group list -o table
```

Tenant ID is on **Entra ID → Overview**. The table must include a group whose name is that tenant ID (display name **Tenant Root Group**). If it does not, stop and sign in again. Do not create a group to fix it.

## 3. Give your account Owner for the setup

Still your account, not ours.

```powershell
$me = az ad signed-in-user show --query id -o tsv
$tenant = az account show --query tenantId -o tsv
az role assignment create --assignee-object-id $me --assignee-principal-type User --role Owner --scope "/providers/Microsoft.Management/managementGroups/$tenant"
```

Then Owner on each subscription. Use the IDs already in `inputs.local.yaml` for Management, Identity, and Connectivity. Copy PRD-Foundry and Sandbox from **Subscriptions** in the portal.

```powershell
foreach ($id in @(
  "<management-subscription-id>",
  "<identity-subscription-id>",
  "<connectivity-subscription-id>",
  "<prd-foundry-subscription-id>",
  "<sandbox-subscription-id>"
)) {
  az role assignment create --assignee-object-id $me --assignee-principal-type User --role Owner --scope "/subscriptions/$id"
}
```

Sign in again so those roles are on the token:

```powershell
az logout
az login --tenant $tenant
az account management-group list -o table
```

## 4. GitHub token

You create it. Pause the screen share while it is on screen. Do not email it or put it in the yaml file.

GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.

- Resource owner: your GitHub **organization**
- Expiration: tomorrow
- Repository access: **All repositories**
- Repository permissions, **Read and write**: Actions, Administration, Contents, Environments, Secrets, Variables, Workflows
- Organization permissions: **Members: Read and write**

If the org asks to approve the token, approve it now.

## 5. Run the setup

```powershell
cd <folder>\bootstrap\client
az account set --subscription "<management-subscription-id>"
$env:TF_VAR_github_personal_access_token = Read-Host "GitHub token" -MaskInput
Deploy-Accelerator -inputs .\inputs.local.yaml, .\platform-landing-zone.local.yaml -output .\.out\bootstrap-output -bootstrap_module_version v7.3.2 -starter_module_version v2.5.0
```

It downloads Terraform and shows a plan. **Do not type yes yet.** Together we check:

- Two identities, named plan and apply. No app registrations.
- Subscriptions placed: Management, Identity, Connectivity only. Not Fabric, not the Foundry subscriptions, not Sandbox.
- Two GitHub repos in your org, and one approvers team with your usernames.
- No container instances, container registry, virtual network, or NAT gateway.
- Nothing destroyed.
- Role at the top of Azure: two assignments if you answered yes above, none if you answered no.

Anything else: type **no**. We fix the file and run it again.

If it matches, type **yes**. Keep the `.out` folder. It is the record of what was created. Do not commit it or email it.

## 6. Turn your extra access off

Entra ID → **Properties** → **Access management for Azure resources** = **No** → Save.

In GitHub, delete the token you just created (or leave it to expire tomorrow).

Check the top of Azure. This list should be your own admins only, plus the two deployment identities if you answered yes:

```powershell
az role assignment list --scope "/" --query "[?scope=='/'].{role:roleDefinitionName, principal:principalName}" -o table
```

## Not this call

The first deploy from GitHub still needs a few cheaper settings changed (one region, 90-day logs, rules in report-only mode). We do that next, in the repo this setup just created, with your approvers. The network and the AI agents come after that, as GitHub changes. Do not build them in the portal.

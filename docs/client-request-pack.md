# Azure Landing Zone, Foundry and Cloudflare: Information and Access Request

> **Superseded for Phase 1 (2026-11-30)** by `implementation-access-checklist.md`. This long form assumed billing through another CSP partner and Cloudflare in scope; keep it for Phase 2 questions.

**Date:** 2026-11-30
**What this is:** everything we need from you to start building, in one request. Please answer in one reply where you can.
**Fastest path:** most questions have a **proposed default**. If it's fine, write **"OK"**. Only answer in full where the default doesn't fit.

**How to send sensitive values:** send tenant IDs, subscription IDs, billing IDs and API tokens through a secure channel (password manager share, or your secure file transfer), **not plain email**. We never store them in documents or source code.

**Timeline:** to have the first AI agents in production within 30 days, we need the **P1 items within 3–5 business days**. Each day they slip moves go-live by a day. Please also ask your CSP partner **now** for **three** subscriptions: Management, Connectivity, and one production subscription for the AI agents.

| Priority | What | Needed by |
|---|---|---|
| **P1 — blocks start** | Delivery option (Q1.0), Part 1 P1 items for your chosen option, Part 3 P1 items, Part 4 Tier 1 questions | First reply |
| **P2 — blocks design sign-off** | Remaining access, Part 2 Entra objects, Tier 2 questions | Within 2 weeks |
| **P3 — can confirm later** | Tier 3 questions | Before go-live |

---

## Part 1 — Access we need

There are two ways to deliver this. **Please choose one (question 1.0).** The access we ask for depends on it.

| | **Option A — You deploy (hand-off)** | **Option B — We deploy for you** |
|---|---|---|
| Who runs the one-time bootstrap and pipelines | Your team, from our runbook, with us in working sessions | Us, with time-limited elevated access you approve |
| Our access in Azure | Read-only | Owner at Tenant Root Group for the bootstrap only (PIM, time-boxed), then read-only |
| Your effort | Higher: someone with admin rights joins 2–3 working sessions | Lower: approve access, review pull requests, approve deployments |
| Speed | Depends on your admins' availability | Faster once access is granted |
| Risk and audit | Fewer external admins | All our elevated actions are time-boxed, logged and visible in PIM and the Activity log |
| After handover | Same in both: your team owns the pipelines; we drop to read-only or are removed | |

### 1A — Needed in both options

| # | Priority | Access | Scope | Why | Remove when |
|---|---|---|---|---|---|
| 1 | P1 | **Guest account** for each consultant (Entra B2B invitation), MFA enforced by your Conditional Access | Your Entra tenant | Sign-in identity for everything below | End of engagement |
| 2 | P1 | **Reader** | Tenant Root Group | Read-only check of existing policy, role assignments and settings. This clears our only current blocker. *Alternative: run the commands in Appendix A yourself and send us the output.* | After assessment, or keep for the engagement |
| 3 | P1 | **Introduction to your Azure CSP partner** (name, contact, how to request a subscription, typical turnaround) | — | Your Azure is billed through a CSP partner, so only they can create subscriptions. We need three subscriptions from them (Management, Connectivity, AI agents – production) **before** setup can start, and new workload subscriptions on request afterwards. | — |
| 4 | P1 | **GitHub Enterprise account for each consultant** in your org. *If your GitHub Enterprise uses Enterprise Managed Users (accounts provisioned from Entra), our guest accounts from item 1 need to be assigned to the GitHub Enterprise app in Entra.* | Your GitHub Enterprise org | All code is delivered in your org | End of engagement |
| 5 | P2 | **Cloudflare account membership** (read-only in Option A, Administrator in Option B) | Your Cloudflare account and the zones in Part 3 | Design and test the Cloudflare configuration | End of engagement |
| 6 | P3 | **Reader** | Fabric subscription | Plan the later Fabric migration without touching it | End of engagement |

### 1B — GitHub repository setup (both options)

The landing zone accelerator's bootstrap creates the repositories, environments, approvals and the Azure sign-in for the pipelines. Please confirm or arrange:

| # | Priority | Item | Option A (you deploy) | Option B (we deploy) |
|---|---|---|---|---|
| G1 | P1 | **Repository creation** — the bootstrap creates two private repos (main code and pipeline templates) | Your org owner runs the bootstrap | Give one consultant **organization owner**, or a custom org role that can create repositories, teams and environments, for the bootstrap day only |
| G2 | P1 | **Bootstrap token** — the bootstrap needs a GitHub token with `repo`, `workflow` and `admin:org` scopes (fine-grained token or GitHub App equivalent is fine). It's used once and then revoked. | Your admin creates and uses it | Allow the consultant to create one under your org's token policy, or your admin creates it and shares it securely |
| G3 | P1 | **OIDC (federated credentials) from GitHub Actions to Azure** allowed by your org policy | Confirm | Confirm |
| G4 | P2 | **Self-hosted runners**: allowed? The bootstrap can run them in Azure (container instances) so pipelines can reach private resources. Runner groups need GitHub Enterprise. | Confirm | Confirm |
| G5 | P2 | **Approvers** — who approves deployments to production (a GitHub team) | Name the people | Name the people |
| G6 | P2 | **Branch protection / rulesets** your org enforces (required reviewers, signed commits, etc.) | Tell us so the workflows comply | Same |
| G7 | P2 | **Repo names** | Default: `alz-platform` and `alz-platform-templates` | Same |
| G8 | — | **After bootstrap** | Consultants: **Write** on the repos (pull requests only; production deploys need your approval) | Same: we drop from org owner to Write |

### 1C — Option A only (you deploy)

| # | Priority | Access | Scope | Why | Remove when |
|---|---|---|---|---|---|
| A1 | P2 | **Name the person who runs the deployment**, and confirm they have (or can get through PIM): Owner at Tenant Root Group, Application Administrator and Security Administrator in Entra, and GitHub org owner | Your team | These are the rights the bootstrap needs. We check them before the working session so it doesn't stall. | — |
| A2 | P2 | **Reader** on the Management and Connectivity subscriptions once deployed | Platform subscriptions | Troubleshoot with your team without being able to change anything | End of engagement |
| A3 | P2 | Your team creates the **Cloudflare API token** for the pipeline (permissions in B5) and stores it as a pipeline secret | Cloudflare | Our Cloudflare config is applied by your pipeline | — |

### 1D — Option B only (we deploy)

All elevated roles are **PIM-eligible with your approval and a time limit**, or removed straight after the step. You'll see every activation in PIM and every change in the Azure Activity log.

| # | Priority | Access | Scope | Why | Remove when |
|---|---|---|---|---|---|
| B1 | P1 | **Owner**, PIM-eligible (approval required, max 8 hours per activation) | Tenant Root Group | Create the management group hierarchy, the deployment identities and their role assignments. A Global Administrator must first [elevate access](https://learn.microsoft.com/azure/role-based-access-control/elevate-access-global-admin) to grant this, then remove their own elevation. | Straight after bootstrap and first deployment |
| B2 | P1 | **Owner** | Management and Connectivity subscriptions | Bootstrap resources (deployment identities, state, runners) and first deployment | After first deployment; pipelines take over |
| B3 | P2 | **Security Administrator** (Entra role), PIM-eligible | Entra ID | Send Entra sign-in and audit logs to Sentinel; Defender for Cloud settings | Straight after setup |
| B4 | P2 | **Groups Administrator** (Entra role), PIM-eligible — *or your team creates the groups in Part 2 from our script* | Entra ID | Create the platform security groups | After groups exist |
| B5 | P2 | **Cloudflare API token** we create under our Administrator membership, scoped to: Account — Cloudflare Tunnel Edit, Zero Trust Edit, Access: Apps and Policies Edit, Logs Edit; Zone — DNS Edit, Zone WAF Edit, Zone Settings Edit. Stored only as a pipeline secret. | Cloudflare account and zones | Pipeline applies Cloudflare config | Rotated at handover; we drop to read-only |
| B6 | — | **Consent to the plan**: we post the what-if output of every deployment in the pull request before it runs | — | You see exactly what changes before it happens | — |

---

## Part 2 — Entra ID objects

Your team creates these from a script we provide, or (Option B) we create them under access item B4. **Please send the object ID of each group** (Part 3).

### Groups for the platform

| Group (suggested name) | Purpose | Members |
|---|---|---|
| `grp-azure-platform-owners` | PIM-eligible Owner on the landing zone root | Your platform admins (+ consultants during build) |
| `grp-azure-platform-readers` | Reader across the landing zone | Ops, auditors |
| `grp-azure-network-ops` | Manage hub network and firewall | Network admins |
| `grp-azure-security-ops` | Sentinel responders and Defender for Cloud | **Internal team that triages Sentinel incidents** |
| `grp-azure-foundry-developers` | Access to Foundry portal / projects in non-prod | Data scientists and developers |
| `grp-ca-exclusion-breakglass` | Excluded from Conditional Access | The two break-glass accounts only |

### Per workload (created by the vending pipeline, if you allow it)

For each workload: `grp-<workload>-<prod|nonprod>-owners` / `-contributors` / `-readers`.
**Decision needed (Tier 2, Q2.9):** may the vending pipeline create these groups automatically? That needs the Microsoft Graph permission to create groups on the pipeline identity. Otherwise you create them on request.

### Accounts and identities

| Object | Notes |
|---|---|
| **Two break-glass accounts** | Cloud-only, excluded from Conditional Access, phishing-resistant MFA (FIDO2), monitored by a Sentinel alert. Do you already have them? (Tier 1) |
| **Pipeline identities** | Created by the bootstrap as managed identities with **federated credentials** to GitHub/ADO. No client secrets to rotate. Created by whoever runs the bootstrap (your team in Option A, us in Option B); nothing to create by hand. |

### Licences we need to confirm (Tier 1, Q1.6)

- **Entra ID P1** (minimum): needed to export sign-in logs to Sentinel and for Conditional Access.
- **Entra ID P2** (or Entra ID Governance): needed for PIM, which we use for every elevated role above.

---

## Part 3 — IDs and details to send (secure channel)

| # | Priority | Item | Where to find it |
|---|---|---|---|
| 1 | P1 | Tenant ID and primary domain | Entra admin center → Overview |
| 2 | P1 | Fabric subscription ID (to exclude it) | Azure portal → Subscriptions |
| 3 | P1 | CSP partner name and contact (see Part 1, item 3) | Your CSP agreement / Microsoft 365 admin center → Partner relationships |
| 4 | P2 | Which admin roles your CSP partner holds in your tenant (GDAP relationships, and any standing Owner on subscriptions) | Microsoft 365 admin center → Settings → Partner relationships |
| 5 | P2 | Group object IDs from Part 2 | Entra admin center → Groups |
| 6 | P1 | **Platform subscriptions:** please ask your CSP partner to create three new Azure plan subscriptions now — **Management** (logs, Sentinel, pipeline identities), **Connectivity** (hub network, firewall) and **AI agents – production** — and send us their IDs. *This is on the critical path.* | — |
| 7 | P2 | Cloudflare account ID and the public DNS zones (domains) in scope | Cloudflare dashboard → Overview |
| 8 | P2 | GitHub organization name, or Azure DevOps organization + project | — |
| 9 | P2 | Contacts: platform owner, security contact (Defender alert emails), budget alert recipients, approvers for new subscriptions | — |

---

## Part 4 — Questions

### Tier 1 — blocks start (please answer in the first reply)

| # | Question | Why we ask | Proposed default |
|---|---|---|---|
| 1.0 | **Delivery option: A (your team deploys) or B (we deploy with time-limited access)?** See the comparison at the top of Part 1. | Decides which access we need. | *No default — your call.* |
| 1.1 | **Azure region** for the platform and first Foundry workloads? | Everything is region-bound; Foundry models and Firewall Basic aren't in every region. | **East US 2.** |
| 1.2 | **IP address range** we may use in Azure (e.g. a /16), and the ranges used on-premises, in other clouds and by VPN users? | Must not overlap anything you connect to. Foundry also reserves `172.30.0.0/16` and `172.31.0.0/16` across the hub and all peered networks. | A /16 from `10.x` that you confirm is unused. |
| 1.3 | Does anything in Azure need to **reach on-premises** (or vice versa)? Any existing VPN or ExpressRoute? | Decides whether we build a VPN gateway (cost, and weeks of lead time for ExpressRoute). | No on-prem connectivity; admin access through Cloudflare Zero Trust. |
| 1.4 | **Identity source**: we understand you are **cloud-only Entra ID** (no on-prem Active Directory sync). Please confirm, and tell us if any workload needs domain join, Kerberos or LDAP. | If confirmed, no identity subscription or domain controllers are needed. | Cloud-only, no domain join. |
| 1.5 | **Existing Azure Policy and role assignments** at Tenant Root Group or on the Fabric subscription? | Unknown policies at root can break the deployment. **This is our only blocker today.** | *Grant Reader (access item 2) or run Appendix A.* |
| 1.6 | **Entra licence**: we understand you have **Microsoft 365 E5 or Entra ID P2**; please confirm. Is **PIM** already in use for Azure roles? Do **break-glass accounts** exist? | PIM, Conditional Access and sign-in logs depend on it. | E5/P2 confirmed; we set up PIM for Azure roles and create break-glass accounts if missing. |
| 1.7 | Confirm **GitHub Enterprise** (GitHub Actions) for the code and pipelines, and the org name. Does it use **Enterprise Managed Users** (GitHub accounts created from Entra)? | The bootstrap sets up repos, environments and approvals there. With Enterprise Managed Users, our guest accounts must be assigned to your GitHub app in Entra before we can see the repo. | GitHub Enterprise with GitHub Actions. |
| 1.8 | **Compliance frameworks** that apply. *We understand **SOC 2 and ISO 27001**; please confirm and add any others (HIPAA, PCI DSS, GDPR, EU AI Act…).* Do you have an audit window or auditor evidence requirements (e.g. 12 months of logs)? | Maps to the Azure Policy compliance sets we assign and to log retention. | SOC 2 + ISO 27001, audit mode. |
| 1.9 | **Most sensitive data** that will be sent to AI models (public / internal / confidential / regulated)? Must AI processing stay in the US/EU? | Decides model deployment type (Global vs Data Zone) and private networking. | Internal data; Global Standard deployments allowed. |
| 1.10 | **Who runs the platform after handover** (the subscription-vending pipeline, policies, updates)? Same team that triages Sentinel? | A landing zone without an owner decays within months. | The internal team that triages Sentinel. |
| 1.11 | **Target date** for the first production Foundry workload and the first public (Cloudflare) workload? | Sets phasing. | *No default.* |
| 1.12 | **Experience of the team that will deploy and run this** with Bicep, GitHub Actions and Azure Policy (high / some / new to it)? | Decides how much hands-on enablement and how detailed a runbook we include. | Some experience; we include a step-by-step runbook and two working sessions. |
| 1.13 | **How will staff use the AI agents?** Microsoft Teams / Microsoft 365 Copilot, a web app, or the Foundry portal? | Decides the private network design for Foundry, which can't be changed after the Foundry resource is created. | *No default — please tell us.* |

### Tier 2 — needed before design sign-off (defaults are our recommendation)

| # | Question | Proposed default |
|---|---|---|
| 2.1 | Management group structure | Microsoft standard: Platform, Landing Zones (Corp, Online), Sandbox, Decommissioned. No extra levels. |
| 2.2 | Where new subscriptions created outside the pipeline should land | Sandbox management group (today they land at Tenant Root, ungoverned). |
| 2.3 | Policy enforcement at launch | Audit mode first, switch to deny on an agreed date ~4–6 weeks after go-live. |
| 2.4 | Subscriptions per workload | Two: non-prod and prod. |
| 2.5 | Subscription types to offer | Foundry-Corp (private), Public-Cloudflare (internet-facing via Cloudflare), Sandbox (spend cap, no network to the hub). |
| 2.6 | How teams request a subscription | GitHub issue form → platform owner approves → your CSP partner creates the subscription → our pipeline configures it automatically (placement, network, access, budget, security, tags). |
| 2.7 | Budget per subscription and who gets alerts | Sandbox $200/mo hard alert; others set per request; alerts to workload owner + platform owner. |
| 2.8 | Naming and tagging standard | Microsoft CAF naming; tags: `workload`, `env`, `owner`, `costCenter`, `dataClass`. |
| 2.9 | May the pipeline create the per-workload Entra groups automatically? | Yes (needs Graph group-create permission on the pipeline identity). |
| 2.10 | **List of Foundry workloads** planned in year one: name, owner, users, models, rough volume. *We understand the first is **AI agents for internal staff**; please confirm, (see also 1.13).* | *Please list; this sizes quotas, costs and the private network.* |
| 2.11 | Foundry layout | One Foundry resource per workload subscription; central AI gateway later if > 3 production AI workloads. |
| 2.12 | Foundry networking | Private endpoints and private agent network in **prod**; public with sign-in required in non-prod. *Hard to change later.* |
| 2.13 | Agent tools you plan to use (web search, code interpreter, SharePoint, Fabric, MCP servers, Logic Apps…) | *Please list; some don't work on a private network.* |
| 2.14 | Should Foundry/AI read data from the **Fabric** subscription before Fabric is migrated? | No, until the Fabric migration phase. |
| 2.15 | **Cloudflare plan** (Free / Pro / Business / Enterprise)? Willing to upgrade? | Business or above for managed WAF rules. **Enterprise needed** to send full HTTP logs to Sentinel; otherwise we send security events only. |
| 2.16 | How Cloudflare connects to Azure apps | Cloudflare Tunnel — no public IP on Azure apps. |
| 2.17 | Web application firewall | Cloudflare WAF only (no Azure Application Gateway). |
| 2.18 | How admins and data scientists reach private resources | Cloudflare Zero Trust (WARP + Access) with Entra sign-in; Azure Bastion for occasional VM access. |
| 2.19 | Outbound internet control | Azure Firewall Basic; upgrade to Standard if traffic exceeds ~250 Mbps or more features are needed. |
| 2.20 | Customer-managed encryption keys | Not required (Microsoft-managed keys). |
| 2.21 | Platform budget ceiling (monthly, excluding workloads) | Fixed ~$300/mo plus Sentinel ingestion and Defender plans. Please confirm a ceiling. |

### Tier 3 — can confirm later

| # | Question | Proposed default |
|---|---|---|
| 3.1 | Ticketing integration (ServiceNow, Jira, none) for requests and alerts | None at launch. |
| 3.2 | Backup and recovery targets (RPO/RTO) for AI workloads | Workload-owned; platform provides Azure Backup policy. |
| 3.3 | Patch management for any VMs | Azure Update Manager. |
| 3.4 | Timing for migrating the Fabric subscription into the landing zone | Phase 2, after first workloads are live. |
| 3.5 | Token-usage chargeback per team | Per subscription via Cost Management. |
| 3.6 | Out-of-hours response for Sentinel incidents | Business hours; critical alerts by email/phone to on-call contact. |

---

## Part 5 — Already agreed (for your records)

| Decision | Status |
|---|---|
| Cost and ease of operation are the top priorities | Agreed |
| One Azure region; no paired-region disaster recovery | Accepted |
| No Azure DDoS Network Protection or Firewall Premium; Cloudflare is the DDoS/WAF layer | Accepted |
| Sentinel at launch, 90-day log retention (1 year low-cost retention for audit logs), paid Defender plans on all production subscriptions | Agreed |
| Sentinel incidents triaged by your internal team | Agreed |
| Existing Fabric subscription stays where it is and is migrated later | Agreed |
| Your CSP partner creates subscriptions; our pipeline configures them automatically | Agreed |
| All code lives in your GitHub Enterprise org; production deployments need your approval in both delivery options | Agreed |

---

## Appendix A — Read-only checks you can run instead of granting Reader

Run in Azure Cloud Shell (Bash) as someone with Reader at Tenant Root Group, and send us the output files. These commands only read. Replace `<tenant-id>` and `<fabric-sub-id>`.

```bash
TENANT=<tenant-id>; FABRIC=<fabric-sub-id>
az account management-group list -o table > mg.txt
az account management-group hierarchy-settings list --name "$TENANT" > hierarchy-settings.json
az policy assignment list --scope "/providers/Microsoft.Management/managementGroups/$TENANT" -o table > policy-root.txt
az policy assignment list --scope "/subscriptions/$FABRIC" -o table > policy-fabric.txt
az policy exemption list --scope "/subscriptions/$FABRIC" -o table > exemptions-fabric.txt
az role assignment list --scope "/providers/Microsoft.Management/managementGroups/$TENANT" -o table > rbac-root.txt
az account list --all -o table > subscriptions.txt
```

If the person running this can't see Tenant Root Group, a Global Administrator first needs to [elevate access](https://learn.microsoft.com/azure/role-based-access-control/elevate-access-global-admin) — and remove it afterwards.

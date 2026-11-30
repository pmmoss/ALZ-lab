# What we need from you to start the Azure build

**Date:** 2026-11-30 · **For:** your IT / Entra admin · **Time needed from you:** about 1–2 hours, mostly approvals

We are your Microsoft CSP partner. We will build your Azure platform for AI agents and deploy it from **your** GitHub Enterprise, using Microsoft's Azure Landing Zones accelerator. You don't need Azure experience: most items are "approve" or "add us".

**We don't need any admin roles in Entra ID (no Global Administrator, no partner admin relationship).** We only need Azure access to your subscriptions, a short, time-limited setup permission, and access to your GitHub organization. One Global Administrator is needed for about 30 minutes for section 1. We can do it together on a screen share.

**This first phase** sets up the Azure foundation (structure, security logging, network) and one production subscription for your internal AI agents. Public websites through Cloudflare and self-service subscriptions come in a later phase.

Please send IDs and tokens through a secure channel (password manager share), not plain email.

---

## 1. One-time tasks for your Global Administrator (≈30 min, screen share is fine)

| # | Task | Why |
|---|---|---|
| 1.1 | **Invite our engineers as guest users** (we send the email addresses), require MFA, and put them in one security group (suggested name: `Azure platform partner engineers`). Check that your sign-in (Conditional Access) policies let these guests sign in: trust MFA from our company, and don't require a company-managed device for them. | Every permission below is given to this one group, so it's easy to see and remove |
| 1.2 | **Give the group temporary setup access to Azure.** In the Azure portal: Entra ID → Properties → "Access management for Azure resources" = **Yes** (this gives *you* temporary access). Then run the one command we send you (or let us guide you), which gives the group **User Access Administrator at the top level ("/")** of Azure. Then set "Access management for Azure resources" back to **No**. | Microsoft's accelerator requires this to create the management structure and deployment identities. With it we give ourselves Owner on the Tenant Root Group and on the subscriptions in section 2, only for setup. **We remove all of it after setup (target: within 10 business days)**, and you confirm. Every action is recorded in your Azure Activity log. |
| 1.3 | **Approve the permanent access for the deployment pipeline.** Setup creates two Azure identities that only your GitHub pipeline can use (no passwords). One can only *read and preview*; the other deploys, after your approvers approve in GitHub. Microsoft's default also gives them the role "Landing Zone Management Owner" at the top level. We are testing whether we can avoid that. | Yes / no, so we know before setup day. If no, we use the narrower setup if our test passes. |
| 1.4 | *(Recommended, your team)* Two emergency ("break-glass") Global Administrator accounts, excluded from sign-in policies | Standard safety net. We don't change your sign-in policies in this phase. |

## 2. Azure subscriptions (already provisioned)

| # | Item | What to send |
|---|---|---|
| 2.1 | **Which subscriptions exist** and what each is for | Names + IDs. We need at least: **Management**, **Connectivity**, **AI agents – production** (later: AI agents – non-prod) |
| 2.2 | **Anything already running in them?** | Yes/no per subscription. Empty is best. |
| 2.3 | **The existing Fabric subscription** | Its ID, so we leave it alone (it stays where it is) |

## 3. GitHub Enterprise (you're setting it up now)

| # | Item | Why |
|---|---|---|
| 3.1 | **Organization name** | Where the code and pipelines live |
| 3.2 | Is it on **github.com** or a **`<name>.ghe.com`** address? Does it use **Enterprise Managed Users** (accounts created from Entra)? If yes, create accounts for our engineers. If no, invite our GitHub usernames. | So we can sign in, and the setup tool needs the right address |
| 3.3 | **Organization owner** for one engineer on setup day, then reduce to **Write** on the two repos it creates | The setup creates repositories, teams, environments and approval rules |
| 3.4 | Make sure these are **allowed** in organization settings: GitHub Actions (including actions published by GitHub and Microsoft/Azure), **fine-grained personal access tokens** (if your org requires approval, an owner approves ours on setup day), and OIDC sign-in to Azure (on by default). We use GitHub's own runners, so you don't need to allow self-hosted runners now. | The pipelines sign in to Azure without passwords |
| 3.5 | **Who approves production deployments**: 2+ people, **with their GitHub usernames** | Nothing reaches production without your approval |

## 4. Answers we need (short)

| # | Question | Our default — reply "OK" if fine |
|---|---|---|
| 4.1 | Azure region | East US 2 |
| 4.2 | IP address range we may use in Azure (must not overlap your office/VPN networks) | A /16 in `10.x` that you confirm is unused |
| 4.3 | Does anything in Azure need to connect to your office network? | No |
| 4.4 | How will staff use the AI agents: Teams / Microsoft 365 Copilot, a web app, or the Foundry portal? | *Please tell us — this is set when the AI service is created and can't change later. Teams/Copilot also needs a short consent step by your admin at go-live.* |
| 4.5 | Most sensitive data the agents will see (public / internal / confidential / regulated) | Internal |
| 4.6 | Compliance: SOC 2 and ISO 27001? Anything else? | SOC 2 + ISO 27001 |
| 4.7 | Who receives security alerts and budget alerts (emails) | *Please list* |
| 4.8 | Monthly budget ceiling for the shared platform (excluding the AI usage itself) | ~$300/mo fixed + logging and security usage |
| 4.9 | Will anyone need to open the **AI Foundry portal for the production agents** directly (rather than changes going through GitHub)? | No — production changes go through GitHub; people experiment in a non-production area. If yes, we add a VPN for admins (~$140/mo). |
| 4.10 | After setup, can your Security or Global Administrator spend **10 minutes** sending Entra sign-in and audit logs to the new security workspace? We send the steps. | Yes — needed for SOC 2 / ISO 27001 audit evidence; we can't do it without an Entra admin role |
| 4.11 | Naming: a short prefix for Azure resources (e.g. your company initials) | `alz` |

## 5. What happens next

1. You complete sections 1–3 and reply to section 4 → **day 3–5**
2. We check your tenant (read-only), rehearse the setup in our own test environment, then run it in yours and deploy the foundation with your approval in GitHub → **day 5–15**
3. AI agents deployed into the production subscription; testing → **day 15–22**
4. We remove our setup access; you keep the pipelines and the code → **by day 30**

Every day an item above waits moves go-live by a day.

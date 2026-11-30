# What we need from you to start the Azure build

**Date:** 2026-11-30 · **For:** your IT / Entra admin · **Time needed from you:** about 1–2 hours, mostly approvals

We are your Microsoft CSP partner. We will build your Azure platform for AI agents and deploy it from **your** GitHub Enterprise. You don't need Azure experience: most items are "approve" or "add us". **We don't need Global Administrator.** We do need one Global Administrator for about 30 minutes for the tasks in section 1.

**This first phase** sets up the Azure foundation (structure, security logging, network) and one production subscription for your internal AI agents. Public websites through Cloudflare and self-service subscriptions come in a later phase.

Please send IDs and tokens through a secure channel (password manager share), not plain email.

---

## 1. One-time tasks for your Global Administrator (≈30 min)

| # | Task | Why |
|---|---|---|
| 1.1 | **Approve our GDAP request** (link we send; Microsoft 365 admin center → Partner relationships). Roles: Directory Readers, Security Administrator, Groups Administrator, Conditional Access Administrator. Time-limited; you can remove it at any time. | Lets us set up security logging, create the admin groups and exclude emergency accounts from sign-in policies, without Global Administrator |
| 1.2 | **Invite our engineers as guest users** (we send the email addresses) and require MFA for them | Azure management-group access works best with a named account in your tenant |
| 1.3 | **Give our engineers Owner at the "Tenant Root Group", time-limited.** In the Azure portal: Entra ID → Properties → "Access management for Azure resources" = Yes (this gives *you* temporary access), then Management groups → Tenant Root Group → Access control → add our guest group as **Owner** — ideally as a PIM-eligible role with your approval. Then switch "Access management for Azure resources" back to **No**. | Creates the management group structure and the deployment identities. We remove it after the first deployment. |
| 1.4 | **Create two emergency ("break-glass") Global Administrator accounts** if you don't already have them. We'll send a 1-page guide. | Required safety net before we add sign-in policies; only you can grant Global Administrator |

## 2. Azure subscriptions (already provisioned)

| # | Item | What to send |
|---|---|---|
| 2.1 | **Which subscriptions exist** and what each is for | Names + IDs. We expect: Management, Connectivity, AI agents – production (and later AI agents – non-prod) |
| 2.2 | **Anything already running in them?** | Yes/no per subscription. Empty is best. |
| 2.3 | **The existing Fabric subscription** | Its ID, so we leave it alone (it stays where it is) |
| 2.4 | Confirm we may use our partner (CSP) admin access on these subscriptions | Yes/no. If no, add our guest group as Owner on each. |

## 3. GitHub Enterprise (you're setting it up now)

| # | Item | Why |
|---|---|---|
| 3.1 | **Organization name** | Where the code and pipelines live |
| 3.2 | Does it use **Enterprise Managed Users** (accounts created from Entra)? If yes, assign our guest accounts to the GitHub app in Entra. If no, invite our GitHub usernames. | So we can sign in |
| 3.3 | **Organization owner** for one engineer on bootstrap day, then reduce to **Write** on the two repos | The setup creates repositories, teams, environments and approvals |
| 3.4 | Make sure these are **allowed** in org settings: GitHub Actions, OIDC to Azure, fine-grained personal access tokens (or let us install a GitHub App), self-hosted runners | The pipelines sign in to Azure without passwords and run inside your network |
| 3.5 | **Who approves production deployments** (2+ people) | Nothing reaches production without your approval |

## 4. Answers we need (short)

| # | Question | Our default — reply "OK" if fine |
|---|---|---|
| 4.1 | Azure region | East US 2 |
| 4.2 | IP address range we may use in Azure (must not overlap your office/VPN networks) | A /16 in `10.x` that you confirm is unused |
| 4.3 | Does anything in Azure need to connect to your office network? | No |
| 4.4 | How will staff use the AI agents: Teams / Microsoft 365 Copilot, a web app, or the Foundry portal? | *Please tell us — this is set when the AI service is created and can't change later* |
| 4.5 | Most sensitive data the agents will see (public / internal / confidential / regulated) | Internal |
| 4.6 | Compliance: SOC 2 and ISO 27001? Anything else? | SOC 2 + ISO 27001 |
| 4.7 | Who receives security alerts and budget alerts (emails) | *Please list* |
| 4.8 | Monthly budget ceiling for the shared platform (excluding the AI usage itself) | ~$300/mo fixed + logging and security usage |
| 4.9 | Will anyone need to open the **AI Foundry portal for the production agents** directly (rather than changes going through GitHub)? | No — production changes go through GitHub; people experiment in a non-production area. If yes, we add a VPN for admins (~$140/mo). |

## 5. What happens next

1. You complete sections 1–3 and reply to section 4 → **day 3–5**
2. We check your tenant (read-only), build and test the code in our lab, then deploy to your subscriptions with your approval in GitHub → **day 5–15**
3. AI agents deployed into the production subscription; testing → **day 15–22**
4. We remove our elevated access; you keep the pipelines and the code → **by day 30**

Every day an item above waits moves go-live by a day.

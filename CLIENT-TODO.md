# Factory Direct Enterprises: what we need from you

**Updated:** 2026-12-03

We set up the base of your Azure environment: the structure your subscriptions sit in, report-only rules, logging and security monitoring, and GitHub automation that deploys every future change. The network and the AI agents come after that, as normal GitHub changes, when you're ready.

Your part is a few answers, about 15 minutes from your Global Administrator, and two or more people who approve production changes in GitHub. You don't install anything.

Our access is temporary. We need it only for setup day, and we remove it afterwards. You will see that it's gone.

## 1. Confirm before the call

**Subscriptions.** We can see these. Please confirm how each one is used:

| Subscription | What we plan to do with it |
| --- | --- |
| Management + Security | Logging, security monitoring, and the setup's own resources |
| Identity | Placed in the structure, left empty for now |
| Connectivity | Placed in the structure, left empty for now. The network is added later (see below) |
| PRD-Foundry | Placed under the production (Corp) group, left empty. Your AI agents go here later |
| Sandbox | Placed under the Sandbox group, for experiments |
| Dev-Foundry, QA-Foundry | Not used in this phase. Tell us if you want them kept or cancelled |

- [ ] The table above is right.
- [ ] **Fabric:** which subscription is it? It isn't in the list we can see. We leave it exactly where it is.
- [ ] **Management groups:** don't create any. The setup creates them, and an existing one with the same name stops it.

**GitHub.**

- [ ] The **organization** name. This is the org inside your `factory-direct-enterprises` enterprise, not the enterprise name itself.
- [ ] Is it on github.com, or on a `<name>.ghe.com` address?
- [ ] The **GitHub usernames of two or more of your own staff** who approve production changes. They should be your people, not ours.

**Short answers.**

- [ ] The automation gets two Azure identities with no passwords. One can only preview changes; the other deploys after your approvers say yes. **Yes or no:** may they keep the role "Landing Zone Management Owner" at the top of Azure? Yes is Microsoft's default. No limits them to the landing-zone part of Azure.
- [ ] Who gets security alerts and budget alerts (email addresses).
- [ ] A short prefix for resource names, such as `fde`.

## 2. On the call (about 15 minutes)

You need **a Global Administrator** and **an owner of the GitHub organization**.

Global Administrator:

- [ ] Invite our engineers as guests and add them to one group, for example `Azure platform partner engineers`. Check that your sign-in rules let them in.
- [ ] Entra ID → Properties → **Access management for Azure resources** = Yes.
- [ ] Give that group **User Access Administrator** at the top of Azure. We send the one-line command.
- [ ] Set **Access management for Azure resources** back to No.

GitHub organization owner:

- [ ] Make one of our engineers an organization owner for the day.
- [ ] If your organization approves access tokens, approve ours when we ask.

We then run the setup while you watch. Before anything is created, we show you the list of what it will create, and confirm that nothing touches Fabric.

## 3. After setup day

- [ ] We remove our temporary access. Your Global Administrator checks that only your own admins have access at the top of Azure, plus the two automation identities if you said yes above.
- [ ] Reduce our GitHub role from owner to Write on the two repositories the setup creates.
- [ ] Your Global Administrator or Security Administrator spends 10 minutes sending Entra sign-in and audit logs to the new security workspace. We send the steps. We can't do it ourselves because we don't hold any Entra admin role.

## 4. Later: network, then AI agents

Not part of this setup. When you're ready, in this order, each as a GitHub change:

1. **The network.** A private hub in the Connectivity subscription. Before it, decide: an IP range that your office and VPN networks don't use (not `172.30.0.0/16` or `172.31.0.0/16`), and whether anything in Azure must reach your office.
2. **The AI agents** in PRD-Foundry, connected to that hub. Before it, decide how staff will use them: Teams or Microsoft 365 Copilot, a web app, or the Foundry portal. That choice is fixed when the AI account is created.

We leave you written steps for both.

## How changes work after setup

Nobody needs admin access at the top of Azure again. Every change goes through your GitHub:

1. Someone proposes a change. The automation previews exactly what it would create or change.
2. Your approvers approve it. Nothing reaches production without that.
3. The automation applies it.

Where things go:

- Logging and security monitoring: Management + Security. The shared network, when you need it: Connectivity.
- Private production agents, when you add them: PRD-Foundry. Later internal services of the same kind go there too, or in their own subscription if they need their own boundary.
- Public websites: a later phase, behind Cloudflare.
- Fabric: stays where it is.

**The first setup has no network.** It creates the structure, the rules (report-only to start), logging and security monitoring, and the GitHub automation. That keeps the monthly cost down. The shared network (a private hub, and a firewall if needed) is added later as a normal GitHub change, with the same preview and approval. The same goes for an office VPN, another region or a new network. Make them in GitHub, not in the Azure portal. A change made only in the portal is put back the next time the automation runs.

A few choices are hard to undo, so settle them before making those changes:

- The Foundry network setup is fixed when the production AI account is created.
- Moving the firewall to a higher tier can mean rebuilding it.
- New address ranges must not overlap your office or VPN networks.

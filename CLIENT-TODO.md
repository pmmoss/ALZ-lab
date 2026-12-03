# Client to-do
https://github.com/enterprises/factory-direct-enterprises


You run the setup. We prepare the files and sit on the screen share. We do not need a Global Administrator role, and we do not need a standing admin role in Azure.

## Foundry today

The private network is not settled yet: hub, firewall, and how staff reach the agents. That does not block a first Foundry account. We can deploy one the same day, in a sandbox subscription, with no management-group work and no access at the top of Azure.

- [ ] Name a subscription for this trial. Not the Fabric subscription, and not the Management or Connectivity subscriptions.
- [ ] Give our group Owner on that subscription only.
- [ ] Confirm the data used in this account is non-sensitive. The account is on the public internet, protected by sign-in.

We deploy a Foundry account and one project in East US 2. When the landing zone exists, this subscription moves under the Sandbox group. It is not peered to the hub.

This account stays public. It cannot be converted into the private production setup. Production is a second account, created later in the AI agents – production subscription, after the network is decided.

## Before the call

- [ ] Leave the management groups alone. The setup creates them. An existing landing-zone group blocks the run.
- [ ] Send the subscription names and IDs for Management, Connectivity, and AI agents – production, plus the Fabric subscription ID so we leave it where it is.
- [ ] Send the GitHub Enterprise org name, whether it is github.com or `<name>.ghe.com`, and two or more GitHub usernames that approve production deploys.
- [ ] Reply yes or no: may the two deployment identities keep the role "Landing Zone Management Owner" at the top of Azure? Yes is Microsoft's default. No keeps them to the landing-zone management group only.

## On the call (about 30 minutes)

Use a normal workstation. Cloud Shell will not work.

- [ ] Sign in as a Global Administrator and as an owner of the GitHub org.
- [ ] Entra ID → Properties → Access management for Azure resources = Yes.
- [ ] Run the setup command with us. You paste the GitHub token when prompted. It is not written down.
- [ ] Set Access management for Azure resources back to No.

## After

- [ ] Confirm the only new access at the top of Azure is the two deployment identities, and only if you answered yes above.

## How you deploy services after this

You do not grant anyone access at the top of Azure again. New services go through your GitHub.

1. A change is proposed in GitHub. The pipeline previews exactly what it will create or change.
2. Your approvers (the usernames from above) approve it. Nothing reaches production without that approval.
3. The pipeline deploys it. The two deployment identities do the work. No person keeps an admin role for this.

Where each service goes:

- Shared platform pieces (logging, the hub network, firewall, private DNS) stay in the Management and Connectivity subscriptions.
- The first Foundry account is the public trial in the sandbox subscription, from the section above.
- Private production agents go in the AI agents – production subscription, under the Corp group, once the network is decided. Each later internal service of the same kind goes there too, in its own subscription when it needs its own boundary.
- Public websites wait for the later phase. They will go under the Online group, fronted by Cloudflare.
- The existing Fabric subscription stays where it is.

Asking for a new subscription later is the same path: a GitHub change, your approval, then the pipeline. You will not rebuild the management groups by hand.

## Changing the network later

The network starts as one private hub in East US 2, with a basic firewall and private DNS. There is no office VPN, no ExpressRoute, and no public website entry.

Changing that later is the same three steps: a GitHub change, the preview, your approval. That covers adding a VPN to the office, ExpressRoute, a stronger firewall, another region, a new spoke network, or a DNS change. Make the change in GitHub, not in the Azure portal. A change made only in the portal is put back the next time the pipeline runs.

A few choices are hard to undo, so they are settled before the first deploy:

- The Foundry network mode and its agent subnet are fixed when the AI account is created.
- Moving the firewall up to a higher tier can mean rebuilding it. Confirm that before you rely on an in-place upgrade.
- Any new address range must not overlap your office or VPN networks, and must not use `172.30.0.0/16` or `172.31.0.0/16`.

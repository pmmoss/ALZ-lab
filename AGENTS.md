# Factory Direct Enterprises (FDE): Azure landing zone

We (Techin Consulting, CSP) bootstrap FDE's Azure landing zone with Microsoft's ALZ accelerator (Bicep) and hand it off to FDE's GitHub. Steps: `docs/bootstrap-runbook.md`. Client asks: `CLIENT-TODO.md`.

## Decisions

- Phase 1 = GitHub repos and pipeline, management groups, audit-only policy, logging with Sentinel, subscriptions placed. **No networking** (`network_type: "none"`) **and no Foundry.** FDE adds the hub, then Foundry, later by PR (runbook F). Never re-run the bootstrap to change this.
- FDE's Global Admin runs the bootstrap on his own PC during a screen share (`CLIENT-TODO.md`). We get no guest account, no Azure role, and no GitHub role. He elevates "Access management for Azure resources" for himself, then turns it off. No GDAP, no Entra roles for us.
- One region: East US 2. GitHub-hosted runners. Pinned: ALZ module 7.1.5, bootstrap modules v7.3.2, starter v2.5.0.
- Fabric stays at the Tenant Root Group. Never placed, never touched.

## Rules

- Never commit tenant, subscription or object IDs, tokens or customer data. Real values go only in git-ignored `*.local.*` files and `.out/`.
- Run what-if before any deploy. Production deploys need FDE's approvers.
- Never assign policy at the Tenant Root Group or `/`.
- Commits here use patrick@techinconsulting.com.

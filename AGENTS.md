# Factory Direct Enterprises (FDE): Azure landing zone

We (Techin Consulting, CSP) bootstrap FDE's Azure landing zone with Microsoft's ALZ accelerator (Bicep) and hand it off to FDE's GitHub. Steps: `docs/bootstrap-runbook.md`. Client asks: `CLIENT-TODO.md`.

## Decisions

- Phase 1 = GitHub repos and pipeline, management groups, audit-only policy, logging with Sentinel, subscriptions placed. **No networking** (`network_type: "none"`) **and no Foundry.** FDE adds the hub, then Foundry, later by PR (runbook F). Never re-run the bootstrap to change this.
- We run the bootstrap with time-boxed access (User Access Administrator at `/`, Owner on the Tenant Root Group and subscriptions), removed within 10 business days. No GDAP, no Entra roles.
- One region: East US 2. GitHub-hosted runners. Pinned: ALZ module 7.1.5, bootstrap modules v7.3.2, starter v2.5.0.
- Fabric stays at the Tenant Root Group. Never placed, never touched.

## Rules

- Never commit tenant, subscription or object IDs, tokens or customer data. Real values go only in git-ignored `*.local.*` files and `.out/`.
- Run what-if before any deploy. Production deploys need FDE's approvers.
- Never assign policy at the Tenant Root Group or `/`.
- Commits here use patrick@techinconsulting.com.

# foundry-lz

Codename for a client engagement: Azure platform landing zone, subscription vending, Microsoft Foundry workloads, and public workloads fronted by Cloudflare. The client is not named in this repo.

## Status

Discovery. Client has not granted access yet. The final IaC repo will live in the client's GitHub Enterprise org; add it as `origin` when access arrives, then rename the parent folder `~/repos/foundry-lz-client` to the client's GitHub org name.

## Where things are

- `docs/discovery.md` — discovery record: every question, answer, provenance, decision with pros/cons (§13), conflicts and exceptions. Source of truth for requirements.
- `docs/implementation-access-checklist.md` (+ `.docx`) — **the short Phase 1 ask to send the client**: guest access, time-boxed setup access at root, subscriptions, GitHub Enterprise, short questions.
- `docs/bootstrap-readiness.md` — internal: everything the engineer needs to run the ALZ Bicep accelerator bootstrap (permissions timeline, `inputs.yaml` sources, GitHub tokens, open decisions D1–D3, go/no-go).
- `docs/client-request-pack.md` — long-form ask (written when billing was through another partner; superseded for Phase 1 by the checklist). Consolidated ask to the client (access, Entra objects, IDs, tiered questions). `client-request-pack.docx` is generated from it: `pandoc docs/client-request-pack.md -o docs/client-request-pack.docx`.

## Decisions (lasting)

- Priorities: cost first, ease of operation second. Security overrides cost only for monitoring (Sentinel at launch, 90-day retention, paid Defender plans on prod).
- **Bicep** for the landing zone (Azure Landing Zones IaC Accelerator, Bicep/AVM) and subscription vending (AVM `avm/ptn/lz/sub-vending`). Parameterize the accelerator; never hand-write tenant-root IaC. Pin versions.
- **Cloudflare is out of scope for Phase 1.** In Phase 2: **Terraform only for Cloudflare** (tunnel, DNS, WAF, Access, Logpush), separate workflow in this repo, state in the Management subscription.
- Billing is **CSP through us**. Phase 1 subscriptions are already provisioned; in Phase 2 we can create subscriptions ourselves, so vending can be fully automated. **No GDAP and no Entra directory roles** (decided 2026-11-30). Our access is Azure RBAC only, on a guest group in the client tenant: time-boxed User Access Administrator at `/` plus Owner on the Tenant Root Group and the platform subscriptions for the bootstrap window, then removed. Anything needing an Entra role (Entra logs to Sentinel, Conditional Access, break-glass, Teams/Copilot consent) is the client admin's task. See `docs/bootstrap-readiness.md`.
- Existing **Fabric subscription stays at Tenant Root Group** and is out of scope. Never assign policy at Tenant Root Group or `/`, and never include the Fabric subscription in placement. RBAC at Tenant Root Group or `/` only as the documented bootstrap exceptions: our time-boxed operator access, and the pipeline identities' Landing Zone Management Owner at `/` (Bicep default) only if decision D1 needs it and the client signed off.
- **Delivery model: client chooses** (request pack Q1.0). Option A, preferred: hand off — we build in the client's GitHub Enterprise org, their team deploys from our runbook; we hold read-only Azure access and repo write. Option B: we deploy — time-boxed bootstrap access (UAA at `/`, Owner at Tenant Root Group and subscriptions), then read-only. Both access lists live in `docs/client-request-pack.md` Part 1. In either case production deploys need client approval, what-if output goes in the PR, and changes are tested in a synthetic lab tenant first, never in the client's tenant.
- **Phased delivery:** Phase 1 MVP (hierarchy + audit policy, logging/Sentinel, hub with Firewall Basic, one private Foundry-Corp prod subscription) live within 30 days; vending workflow, all Cloudflare work, deny cutover and Fabric move in Phase 2. See `docs/discovery.md` Delivery phases.
- **Runners (D2): GitHub-hosted** for the platform pipeline (`use_self_hosted_runners: false`, `use_private_networking: false`). No runner token. How agents reach private Foundry is decided after client answer 4.4: a small self-hosted runner in the Foundry spoke, or the Bastion path. See `docs/bootstrap-readiness.md` §7a.
- One region (East US 2), hub-spoke, Azure Firewall Basic, no DDoS Network Protection (no public endpoints in Phase 1; Cloudflare is the edge in Phase 2), Cloudflare Tunnel for public apps in Phase 2.

## Rules

- Never commit tenant IDs, subscription IDs, billing IDs, object IDs, API tokens or customer data. Use placeholders in docs and parameter files; real values come from pipeline variables or Key Vault.
- Run what-if before any `az deployment ... create`.
- Lab and demo data is synthetic. Never present it as customer evidence.
- Open blocker: exception `pre-engagement-tenant-assessment-required` in `docs/discovery.md`. Don't generate the design until it's cleared.

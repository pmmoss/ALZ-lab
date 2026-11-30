# Discovery: Platform Landing Zone, Subscription Vending, Microsoft Foundry and Cloudflare-fronted Workloads

**Status:** Draft v0.1 (2026-11-30). Every answer below is `open` until captured in the interview.
**Purpose:** Collect what we need to (1) deploy an Azure platform landing zone from the Microsoft ALZ accelerator, (2) stand up subscription vending with product lines for Foundry and public workloads, and (3) define the Cloudflare edge pattern for internet-facing workloads.
**Output of discovery:** `requirements-graph.json` → design decision record → accelerator and sub-vending parameter files.
**Client request pack:** every open item, plus access, Entra objects and IDs, is consolidated with proposed defaults in [client-request-pack.md](client-request-pack.md) (Word: `client-request-pack.docx`), prepared 2026-11-30, not yet sent. Update the answers here as replies arrive.

> Rule: we parameterize the Microsoft ALZ accelerator and the AVM subscription-vending module ([Bicep](https://aka.ms/lz-vending/bicep) / [Terraform `avm-ptn-alz-sub-vending`](https://registry.terraform.io/modules/Azure/avm-ptn-alz-sub-vending/azure)). We do not hand-write tenant-root IaC.

Legend for each answer: **Provenance** = asked / inferred / defaulted / customer-doc / discovered-from-tenant. **Confidence** = high / medium / low. 🚪 = one-way door (expensive to reverse).

---

## 0. Scope at a glance

| Stream | What gets built | Owner after handover |
|---|---|---|
| Platform landing zone | Management groups, policy, identity, management (logs), connectivity hub | Platform team (TBD) |
| Subscription vending | Request intake → pipeline → subscription created, placed in MG, networked, RBAC'd, budgeted | Platform team |
| Foundry product line | Workload subscriptions for Foundry accounts/projects, private networking, model access | Workload teams + platform guardrails |
| Public-workload product line | Online LZ subscriptions fronted by Cloudflare, origin locked down | Workload teams + platform guardrails |

---

## 1. Engagement context

| # | Question | Why it matters | Answer |
|---|---|---|---|
| A1 | Tenant state: greenfield / brownfield-ungoverned / brownfield-partial-ALZ / migrating from another cloud? | Brownfield roughly doubles effort and changes policy rollout. | **Brownfield-ungoverned.** One existing subscription, hosting Microsoft Fabric, sitting directly under the Tenant Root Group. *Asked, high.* |
| A1a | If brownfield: how many subscriptions, any non-root management groups, policy assignments to preserve? | Conflicting deny policies are the top cause of a failed first deploy. | 1 subscription; no management groups below root (*asked, high*). Policy and RBAC at root / on the Fabric subscription: **unknown** (*asked, low*) → exception `pre-engagement-tenant-assessment-required`. |
| A1b | What happens to existing subscriptions? | Moving a subscription under the ALZ hierarchy makes it inherit every ALZ policy. | **Fabric subscription is excluded** from this deployment: left at Tenant Root Group, not in the accelerator's subscription placement, migrated in a later phase. *Asked, high.* |
| A2 | Primary driver: AI adoption / compliance finding / migration / cost? | Sets the default WAF weighting. | |
| A3 | Go-live date for the first production Foundry workload? First public workload? | Drives phasing (platform → vending → first workloads). | **First production Foundry agents within 30 days** (by ~2026-12-30) (*asked of consultant, medium*). Public (Cloudflare) workload date still open. → conflict `TIMELINE_BROWNFIELD` raised. |
| A4 | Is this one customer tenant, or a repeatable pattern across several client tenants (partner model)? | A repeatable pattern changes the IaC packaging and the vending design (per-tenant pipelines, Lighthouse). | |

## 2. Identity and access

| # | Question | Why it matters | Answer |
|---|---|---|---|
| B1 | Number of Entra tenants in scope? Cross-tenant management (Lighthouse / GDAP)? | 4+ tenants = escalate to a custom design. || **One tenant. No GDAP** (*asked of consultant, high, 2026-11-30*): our engineers are B2B guests in a client group with Azure RBAC only; no Entra directory roles. See `bootstrap-readiness.md`. |
| B2 | Identity source: cloud-only / AD-synced? Any domain-join needs? | Decides whether an identity subscription with DCs is needed. | **Cloud-only Entra ID, no domain join** (*asked of consultant, medium — confirm with client*, 2026-11-30). → No identity subscription or domain controllers; the accelerator's Identity management group stays empty (or is disabled). Removes one reason for on-prem connectivity. |
| B3 | PIM in place for Azure roles? Break-glass accounts exist? | CAF assumes PIM; if missing, it becomes a deliverable. | **Licensing: Microsoft 365 E5 or Entra ID P2** (*asked of consultant, medium — confirm with client*, 2026-11-30). → PIM, Conditional Access and sign-in log export are all available. Whether PIM is already configured for Azure roles, and whether break-glass accounts exist, is still open (request pack 1.6). E5 also brings Defender XDR, which Sentinel incidents integrate with. |
| B4 | Who may use the Foundry portal (data scientists, devs) and from where (corp network, VPN, internet + Conditional Access)? | Decides whether Foundry has public network access disabled and how people reach it. | |
| B5 | Do workload teams get Owner, or Contributor + a custom role, on vended subscriptions? | Sets the vending RBAC template and what policy must stop. | |

## 3. Management groups 🚪

| # | Question | Why it matters | Answer |
|---|---|---|---|
| C1 | Accept the CAF standard hierarchy (Platform / Landing Zones [Corp, Online] / Sandbox / Decommissioned)? | Default; deviating needs a reason. | |
| C2 | Segment further by business unit, geography/data residency, environment, or regulatory scope? | Highest-regret decision. 3+ axes = too deep. Environment is usually better as subscriptions, not MGs. | |
| C3 | Where do Foundry workloads sit? Proposed: private Foundry workloads in **Corp**; Cloudflare-fronted apps (including public AI apps) in **Online**. Do you want a dedicated **AI** MG under Landing Zones for AI-specific policy (model allow-list, content filtering, Defender for AI)? | A separate AI MG makes AI policy easy to scope; it also adds a level. | |

## 4. Subscription vending

| # | Question | Why it matters | Answer |
|---|---|---|---|
| V1 | Billing agreement: EA / MCA / CSP? Who holds the billing role? | Automated subscription creation needs billing-scope rights; CSP customers often cannot delegate them. | **CSP through us** (revised 2026-11-30; earlier answer was "another partner"). Subscriptions for Phase 1 are **already provisioned**. We can create further subscriptions ourselves, so automated vending (option A) is possible in Phase 2. *Asked, high.* |
| V2 | How are subscriptions requested today, and where should requests come from (GitHub issue form, ServiceNow, Azure DevOps, portal)? | Front door for the vending pipeline. | |
| V3 | Subscription unit: one per workload per environment (dev/test/prod)? | CAF default; affects count and quota. | |
| V4 | Product lines to offer at launch. Proposed: **Foundry-Corp** (private, no internet ingress), **Public-Cloudflare** (Online, ingress only from Cloudflare), **Sandbox** (spend cap, no peering). Others? | Each product line = a parameter preset in the vending module. | |
| V5 | What does every vended subscription get? (spoke VNet + peering to hub, address block from IPAM, budget + alerts, tags, RBAC groups, Defender plans, diagnostic settings, resource-provider registration) | This is the vending module's parameter set. | |
| V6 | IP address management: who allocates spoke ranges? Azure Virtual Network Manager IPAM, a spreadsheet, or an external IPAM? | Vending must pull a non-overlapping block automatically. | |
| V7 | Approval: auto-approve for Sandbox, manual for prod? Who approves? | Gate in the pipeline. | |
| V8 | Quota: should vending request Foundry model and agent quota automatically, or is that a manual step? | Foundry model quota and agent session quota are per subscription per region; a new subscription starts at defaults. | |
| V9 | Decommissioning: how is a subscription retired (move to Decommissioned MG, cancel after N days)? | Usually forgotten; needed for cost control. | |

## 5. Networking 🚪

| # | Question | Why it matters | Answer |
|---|---|---|---|
| D1 | Topology: hub-spoke VNet or Virtual WAN? Regions in scope? | vWAN suits multi-region / many branches; hub-spoke gives finer route control. | Hub-spoke (§13.3). **Region: East US 2** (*asked of consultant, medium — confirm with client*, 2026-11-30). |
| D2 | Hybrid connectivity: ExpressRoute / S2S VPN / none? ER circuit provisioned? | ER lead time is the #1 cause of a missed go-live. | |
| D3 | Azure address space allocated? Supply the supernet. | **Foundry constraint:** no VNet that peers with an Agent Service VNet (including the hub) can use `172.30.0.0/16` or `172.31.0.0/16`; avoid private endpoints in `192.168.0.0/24` for hosted agents. Check the plan now. | |
| D4 | Egress: Azure Firewall (Standard/Premium) / third-party NVA / none? | **Foundry constraint:** agent subnets need Entra/managed-identity FQDNs allowed and **no TLS inspection** on their traffic. Firewall Premium TLS inspection must exclude them. | |
| D5 | Private DNS: centralized private DNS zones in the connectivity subscription + DNS Private Resolver? On-prem DNS forwarding? | Every Foundry private endpoint (Foundry, AI Search, Storage, Cosmos DB, Key Vault) needs a zone. | |
| D6 | Private-endpoint-only for PaaS: all / selected / no? | "All" is easy to say and costly to run. | |
| D7 | DDoS: Azure DDoS Network Protection on the hub, IP Protection, or rely on Cloudflare for public apps? | Cloudflare absorbs L3/4/7 for proxied traffic, but the origin's public IP (if any) is still exposed if discovered. | |

## 6. Microsoft Foundry workloads

| # | Question | Why it matters | Answer |
|---|---|---|---|
| F1 | Which Foundry capabilities: models only (chat/completions), Agent Service (prompt agents, hosted agents), AI Search/RAG, fine-tuning? | Decides subnets, private endpoints and data resources per subscription. | **First workload: Foundry Agent Service agents for internal staff** (*asked of consultant, medium*, 2026-11-30). → Foundry-Corp product line (no internet ingress). Production: BYO VNet with a dedicated /24 agent subnet decided at account creation (one-way door), private endpoints for Foundry and the agent's own Cosmos DB, Storage and AI Search. Open with client: prompt vs hosted agents, tools used (F4), and **how staff reach the agents** — Teams / Microsoft 365 Copilot, a web app, or the Foundry portal. Check in the lab whether the chosen channel works with private networking. |
| F2 | Foundry topology: one Foundry account per workload subscription, or a shared central Foundry/model hub that workloads consume through an AI gateway (API Management)? | Shared hub = central quota, cost tracking and policy; per-workload = isolation and simpler ownership. | |
| F3 | Agent Service network isolation: BYO VNet (network-injected) or public? 🚪 | **Set at Foundry account creation and cannot be changed later.** Each Foundry account needs its own delegated subnet (`Microsoft.App/environments`, /27 minimum, /24 recommended for production), in the same region as the account. | |
| F4 | Agent tools in use (web search, code interpreter, MCP, Logic Apps, Fabric, SharePoint)? | Some tools aren't supported behind a VNet or go out over the public internet. Must be checked against the network-isolation support list. | |
| F5 | Model deployment type: Global Standard / Data Zone / Regional / Provisioned (PTU)? | Data residency (where inference runs) and cost. Global may process data outside your geography. | |
| F6 | Regions for Foundry, and do your chosen models exist there with enough quota? | Model availability varies by region; VNet must match the Foundry region. | **East US 2** (*asked of consultant, medium*). To check in the lab: chosen models and deployment types, Agent Service BYO VNet, and Azure Firewall Basic all available there. |
| F7 | Model governance: allowed-model list, mandatory content filters, Defender for AI services, Purview DSPM for AI, prompt/response logging? | Becomes Azure Policy on the AI/Corp MG and diagnostics in vending. | |
| F8 | Data classification of data sent to models (public / internal / confidential / regulated)? | Drives private endpoints, CMK, and whether Global deployments are allowed. | |
| F9 | Chargeback for tokens: per subscription is enough, or per team/app through APIM? | Shared hub needs APIM token metering; per-subscription gets it from Cost Management. | |

## 7. Public workloads through Cloudflare

> **Deferred to Phase 2** (2026-11-30). Cloudflare is out of scope for the first implementation. Questions below stay open for Phase 2.

| # | Question | Why it matters | Answer |
|---|---|---|---|
| CF1 | Cloudflare plan (Free / Pro / Business / Enterprise) and who owns the account and zones? | Logpush, custom certificates, advanced WAF rules and some Zero Trust features depend on plan. | |
| CF2 | Origin connection pattern: (a) **Cloudflare Tunnel** (`cloudflared` in the spoke, no public IP on Azure), (b) proxied DNS to a public App Gateway / Front Door / Container Apps IP, locked to Cloudflare IP ranges, or (c) both by workload? | Tunnel removes the public origin entirely and fits the Corp-like posture; (b) needs NSG/WAF allow-lists that must track Cloudflare's IP list. | |
| CF3 | Origin authentication: Authenticated Origin Pulls (mTLS), a shared secret header, or Tunnel only? | IP allow-lists alone allow other Cloudflare customers to reach your origin. | |
| CF4 | WAF: Cloudflare WAF only, or Cloudflare + Azure App Gateway WAF (double WAF)? | Double WAF = more cost and two rule sets to tune; single WAF needs the origin fully locked. | |
| CF5 | TLS: Full (strict) with Cloudflare Origin CA certs or public certs in Key Vault? | Certificate lifecycle owner. | |
| CF6 | DNS authority: Cloudflare authoritative for public zones, Azure DNS for private? | Who creates records in the vending flow. | |
| CF7 | Are any Foundry/AI endpoints public (chat app, API for partners)? If so: Cloudflare → APIM (AI gateway) → private Foundry? Do you want Cloudflare AI Gateway too, or APIM only? | Overlapping features (rate limiting, caching, logging); pick one control point for token limits. | |
| CF8 | Admin and internal access: Cloudflare Zero Trust (Access) for Foundry portal / internal apps, or Entra + VPN/Bastion? | Decides whether the Foundry portal is reachable without corp network. | |
| CF9 | Cloudflare logs to SIEM (Logpush → Sentinel / Event Hub / Storage)? | Edge logs are where attacks show up first. | |
| CF10 | Manage Cloudflare config as code (Terraform `cloudflare` provider) inside the vending pipeline? | Pushes the IaC choice toward Terraform so one pipeline creates subscription + DNS + tunnel. | **Small Terraform config for Cloudflare only** (option a, §13.17), same repo, own workflow, triggered after the Bicep vending step for Public-Cloudflare subscriptions. State in a storage account in the Management subscription (private endpoint, Entra auth). Cloudflare API token in Key Vault / pipeline secret. *Asked, high, 2026-11-30.* |

## 8. Security and compliance

| # | Question | Why it matters | Answer |
|---|---|---|---|
| E1 | Regulatory frameworks (none / SOC 2 / ISO 27001 / HIPAA / PCI / NIST / GDPR / EU AI Act)? | Maps to policy initiatives. | **SOC 2 and ISO 27001** (*asked of consultant, medium — confirm with client*, 2026-11-30). → Assign the built-in ISO 27001 and SOC 2 regulatory compliance initiatives in **audit** mode at the landing zone's top management group (never Tenant Root), and turn on the matching standards in Defender for Cloud regulatory compliance. No change to firewall tier. |
| E2 | Policy posture at launch: audit-first with dated cutover, or deny from day one? | Deny on brownfield breaks pipelines. | |
| E3 | Defender for Cloud plans (CSPM, Servers, Storage, Key Vault, AI services, APIs)? | Recurring cost. | All paid plans on production subscriptions; free foundational CSPM on non-prod. *Asked, high.* |
| E4 | SIEM: Sentinel / third-party? Log retention (days)? | Cost and Log Analytics design. | Sentinel at launch; **90 days interactive, plus 1-year long-term retention for audit tables** (Entra sign-in/audit, Azure Activity, Defender alerts, Sentinel incidents) to support SOC 2 / ISO 27001 evidence. *Asked, high; see conflict RETENTION_VS_AUDIT.* |
| E5 | Customer-managed keys required for Foundry, Storage, Cosmos DB, AI Search? | CMK adds Key Vault + identity wiring per subscription. | |

## 9. Operations (day 2)

| # | Question | Why it matters | Answer |
|---|---|---|---|
| G1 | Who runs the platform and the vending pipeline after handover? | No owner = platform decays within two quarters. | Sentinel incident triage: **internal team** (*asked, high*). Platform and vending-pipeline owner: still open — confirm whether it's the same team. |
| G2 | Monitoring: Azure Monitor / third-party? Foundry tracing to Application Insights? | | |
| G3 | Backup/DR: RPO/RTO for Foundry workloads? Multi-region Foundry needed? | Agent state lives in Cosmos DB / Storage / AI Search you own. | |
| G4 | ITSM integration (ServiceNow / Jira) for vending requests and alerts? | | |

## 10. IaC and delivery

| # | Question | Why it matters | Answer |
|---|---|---|---|
| H1 | Bicep or Terraform? | Cloudflare config is Terraform-native; Terraform lets one pipeline cover Azure + Cloudflare. | **Bicep** (*asked, high*, 2026-11-30). Accelerator: Azure Landing Zones IaC Accelerator, Bicep (AVM-based, `Azure/alz-bicep-accelerator`); vending: AVM `avm/ptn/lz/sub-vending` with subscription creation off. Version to pin at build time. |
| H2 | Source control and CI/CD (GitHub + Actions / Azure DevOps)? | | |
| H3 | Terraform state backend (if Terraform)? | | |
| H4 | Deployment model: we generate the repo and you deploy, or we deploy supervised? | Commercial fork. | **Both prepared; client chooses (Q1.0 in the request pack).** Preference: **A — hand off** (`generate-iac-we-deploy`): we build in the client's GitHub Enterprise, their team deploys with our runbook. Fallback: **B — we deploy supervised** (`agent-deploys-supervised`): time-boxed PIM Owner at Tenant Root for bootstrap, Owner on platform subscriptions, Security Admin and Groups Admin in Entra, GitHub org owner for bootstrap day; drop to read-only after. Client is expected to be hard to work with, so both access lists are in the pack. *Asked, medium, 2026-11-30.* |
| H5 | In-house IaC maturity: high / moderate / needs enablement? | | |

## 11. WAF tradeoffs (required sign-off)

| # | Question | Answer |
|---|---|---|
| I1 | Rank: Reliability, Security, Cost Optimization, Operational Excellence, Performance Efficiency. | **Draft:** 1 Cost Optimization, 2 Operational Excellence (ease of use), 3 Security, 4 Reliability, 5 Performance Efficiency. *Provenance: stated by consultant (cost and ease of use are the priorities); order of 3–5 is inferred and needs confirmation. Confidence: medium.* |
| I2 | Accept or override the three implications we derive from the ranking. | See §13.1 — pending customer sign-off. |
| I3 | Non-negotiables that override the ranking. | |

## 12. Constraints

| # | Question | Answer |
|---|---|---|
| J1 | Monthly budget for shared platform services (<$2k / $2–10k / $10–50k / >$50k)? Firewall Premium + Sentinel + Defender + DDoS can pass $10k/month before any workload lands. | |
| J2 | Known blockers or dependencies (ER circuit, security review, Cloudflare contract, model access approval)? | |

---

## 13. Decision options: pros, cons and recommendation

**Lens used:** the customer's priorities are **cost** first and **ease of use** (simple to run, few moving parts, small platform team) second. Security is kept at a sensible baseline but we don't buy controls the customer hasn't asked for. Every recommendation says what would change it.

Cost figures are **approximate US pay-as-you-go fixed charges per month, excluding data processing and usage**. Treat them as orders of magnitude for comparing options, and check them in the Azure pricing calculator for the customer's region before quoting.

### 13.1 WAF tradeoffs the customer must accept or override

Derived from the draft ranking (Cost → Ease of use → Security → Reliability → Performance):

| # | Implication | Accept / Override |
|---|---|---|
| T1 | **One region, no paired-region DR for the platform.** Zone redundancy only where it costs nothing extra; non-prod uses locally redundant storage. A regional outage means waiting, not failing over. | **Accepted** (2026-11-30, provenance: asked) |
| T2 | **No Azure DDoS Network Protection and no Firewall Premium.** Cloudflare is the DDoS and WAF layer for public apps; Azure egress uses Firewall Basic (or Standard if throughput needs it). No TLS inspection or IDPS. | **Accepted** (2026-11-30, provenance: asked) |
| T3 | **Lean logging and Defender.** Log Analytics retention 30–90 days, no Sentinel at launch, Defender foundational CSPM everywhere plus paid plans only on production subscriptions that hold sensitive data. | **Overridden** (2026-11-30, provenance: asked): 90-day retention, **Sentinel at launch**, **all paid Defender plans on every production subscription**; free foundational CSPM on non-prod. See §13.15. |

**Effect on the ranking:** the T3 override puts Security ahead of Cost for detection and monitoring only. Cost and ease of use still lead everywhere else.

### 13.1a Existing Fabric subscription (brownfield)

The tenant has one subscription with Microsoft Fabric under the Tenant Root Group. It is **out of scope for this deployment** and migrates later.

What that means for the build:

1. **Keep it out of ALZ policy scope.** The accelerator creates its own top-level management group under Tenant Root and assigns policy there, so a subscription left at Tenant Root inherits none of it. The subscription must not appear in the accelerator's subscription-placement parameters. Nothing may be assigned at **Tenant Root Group** itself, or the Fabric subscription picks it up.
2. **Default management group for new subscriptions.** Today any new subscription lands at Tenant Root next to Fabric, ungoverned. Recommend setting the tenant's default management group (hierarchy settings) to **Sandbox** or a dedicated holding MG, and requiring permission to change hierarchy settings. Vending places its own subscriptions explicitly; this catches the ones created outside vending. *Defaulted — confirm.*
3. **Later migration of Fabric.** Moving the subscription into Landing Zones (likely Corp) applies every ALZ policy at once. Fabric capacities and any related resources (storage, Key Vault, on-premises or VNet data gateways, private links) may hit deny policies on public network access, allowed locations or diagnostic settings. Plan it as its own small project: run a compliance what-if by assigning the target MG's initiatives in audit mode to the subscription first, then fix or exempt, then move.
4. **Connectivity later.** If Fabric will need to reach private data in the new landing zone (e.g. Foundry or AI Search for RAG over Fabric data), that needs a VNet data gateway or managed private endpoints from Fabric — record now so the address plan leaves room.

### 13.2 Management group hierarchy 🚪

| Option | Pros | Cons |
|---|---|---|
| **A. CAF standard** (Platform, Landing Zones → Corp / Online, Sandbox, Decommissioned) | What the accelerator deploys; no custom policy work; easy to explain and hand over | Foundry-specific policy has to be assigned at Corp/Online scope rather than its own MG |
| B. CAF + dedicated **AI** MG | AI policy (model allow-list, Defender for AI, content filters) scoped cleanly | One more level and one more set of assignments to maintain; little benefit with only a few Foundry workloads |
| C. Add business-unit or environment levels | Matches org chart | Deep inheritance, hard to debug, expensive to undo |

**Recommendation: A.** Assign AI policies at the Corp and Online MGs. Revisit B only if AI policy starts to differ from the rest of Corp. Environments are separated by subscription, not MG.

### 13.3 Network topology 🚪

| Option | Cost | Pros | Cons |
|---|---|---|---|
| **A. Hub-spoke VNet, one region** | Lowest — only the services you put in the hub | Accelerator default; full control; nothing billed for the hub itself | You manage routes and peerings (automated by vending) |
| B. Virtual WAN | Hub fee (~$180/mo) on top of firewall/gateways | Managed routing; good for many branches or regions | Pays for features this customer doesn't need; less route control; secured-hub firewall options narrower |
| C. No hub (isolated spokes) | Cheapest | Nothing to run | No central egress control or shared DNS; doesn't fit ALZ; hard to add later |

**Recommendation: A**, single region. Choose B only if there are 3+ branch sites or a second region in year one.

### 13.4 Egress control

| Option | ~Fixed $/mo | Pros | Cons |
|---|---|---|---|
| **A. Azure Firewall Basic** | ~$290 | Cheapest managed firewall; FQDN application rules (enough for the Foundry agent allow-list); built-in HA | 250 Mbps; no DNS proxy; threat intel alert-only; extra management subnet; limited regions; moving to Standard may mean redeploying — verify before relying on an upgrade |
| B. Azure Firewall Standard | ~$910 | DNS proxy, network-level FQDN rules, threat intel deny, scales to 30 Gbps; in-place upgrade to Premium | ~3× Basic |
| C. Firewall Premium | ~$1,280 | TLS inspection, IDPS | Not needed; TLS inspection must be excluded for Foundry agent subnets anyway |
| D. NAT Gateway only (no firewall) | ~$35 + data | Very cheap and simple | No egress filtering or logs of destinations; weakest audit story |

**Recommendation: A (Basic)** for launch if expected egress is under ~250 Mbps and the region supports it. Move to B when you need DNS proxy, threat-intel deny or more throughput. D only for Sandbox.

### 13.5 DDoS protection

| Option | ~Fixed $/mo | Pros | Cons |
|---|---|---|---|
| **A. Rely on Cloudflare + Azure's built-in infrastructure protection** | $0 | Cloudflare absorbs attacks before they reach Azure; with Tunnel there is no public origin IP to attack | Any other public IP in Azure (e.g. firewall, VPN gateway) gets only basic protection |
| B. DDoS IP Protection on selected public IPs | ~$200 per IP | Targeted; adds telemetry and mitigation reports | Cost grows per IP |
| C. DDoS Network Protection plan | ~$2,900 | Covers every public IP in linked VNets; cost protection | Usually the single largest platform line item; little added value behind Cloudflare |

**Recommendation: A.** Make sure the accelerator's DDoS plan option is switched **off** in the parameters.

### 13.6 Hybrid connectivity and admin access

| Option | ~Fixed $/mo | Pros | Cons |
|---|---|---|---|
| **A. No VPN/ER gateway; admins and data scientists reach private resources through Cloudflare Zero Trust (WARP + Access)** | Cloudflare Zero Trust is free for small teams (check current user limit); a `cloudflared` connector in the hub | Reuses Cloudflare; no gateway to run; per-app access with Entra SSO | Another identity-aware path to govern; depends on Cloudflare plan and connector HA |
| B. Point-to-site VPN gateway | ~$140+ | Native Azure; Entra auth | Gateway to patch/size; client rollout |
| C. Site-to-site VPN / ExpressRoute | $140+ / $$$ | Needed if on-prem systems must reach Azure | Only worth it with a real on-prem dependency; ER has long lead time |
| D. Azure Bastion | Developer SKU free (limited) / Basic ~$140 | Browser RDP/SSH to VMs | Only covers VMs, not the Foundry portal |

**Recommendation: A**, plus Bastion Developer for occasional VM access. Add C only if a workload needs on-prem data.

### 13.7 Subscription vending

| Option | Pros | Cons |
|---|---|---|
| **A. IaC pipeline:** request form (GitHub issue or ADO work item) → PR with a small YAML file → Terraform sub-vending module creates, places, networks, tags and budgets the subscription | Repeatable; auditable in git; no portal to build; cheap | Needs billing-scope rights (EA/MCA); someone reviews PRs |
| B. Manual subscription creation + automated post-creation pipeline | Works for CSP, where billing rights can't be delegated | One manual step per request |
| C. Self-service portal (ServiceNow / custom app) | Nicest for requesters | Most build and maintenance effort; not justified at low volume |

~~**Recommendation: A** (or **B** if billing is CSP).~~ → ~~**Decision: B**~~ → **Revised (2026-11-30): we are the CSP partner.** Phase 1 uses subscriptions already provisioned. In Phase 2 we can create subscriptions ourselves (Partner Center / Microsoft Partner Agreement API), so option A — fully automated vending — becomes possible. The original option-B reasoning is kept below for reference.

How it works:

1. Workload team raises a request (GitHub issue form) → platform owner approves.
2. Platform owner asks the CSP partner to create the subscription (agreed form and turnaround time).
3. The partner creates it; it lands in the tenant's default management group (Sandbox, per §13.1a), so it's governed from minute one.
4. Someone adds the new subscription ID to the request; the PR merges and the **post-creation pipeline** (sub-vending module with subscription creation turned off) moves it to the right MG, creates the spoke and peering, RBAC groups, budget, Defender plans, diagnostics and tags.

Implications:

- **Lead time per subscription** depends on the partner's turnaround. Ask for their SLA.
- **The two platform subscriptions** (Management, Connectivity) also have to come from the partner, before bootstrap. This is now on the critical path.
- **Partner access:** CSP partners usually have standing admin rights on the subscriptions they create (admin-on-behalf-of / GDAP). Record which roles the partner holds, and decide whether that's acceptable alongside PIM for everyone else.
- **Later option:** if the partner can create subscriptions through the Partner Center API on request, or billing moves to MCA, switch to option A without changing the post-creation pipeline.

### 13.8 Subscriptions per workload

| Option | Pros | Cons |
|---|---|---|
| A. One per environment (dev, test, prod) | Strongest isolation; separate quota per environment | 3× subscriptions, peerings, address blocks and RBAC to manage |
| **B. Two per workload (non-prod, prod)** | Half the overhead of A; still separates prod quota, RBAC and policy | Dev and test share a subscription and quota |
| C. One per workload, environments as resource groups | Fewest subscriptions | Prod and non-prod share quota and RBAC boundary; against CAF guidance |

**Recommendation: B.**

### 13.9 Foundry topology

| Option | Pros | Cons |
|---|---|---|
| **A. One Foundry account per workload subscription** (projects inside it for each app) | Simple ownership; cost shows up per subscription with no extra tooling; failure and access isolated | Model quota is split across subscriptions; harder to share provisioned throughput (PTU) |
| B. Shared Foundry account per environment, one project per workload | Fewest Foundry resources and one agent subnet; pooled quota | Shared blast radius and subnet capacity; per-team cost needs tagging/metering; one team's change can affect others |
| C. Central AI hub (shared Foundry + API Management AI gateway) consumed by workloads | Central token limits, metering, failover and PTU sharing | API Management cost (from ~$150/mo for Basic v2 up to ~$700+/mo for Standard v2) plus a platform team to run it |

**Recommendation: A** at launch. Move to C when there are more than ~3 production Foundry workloads, a PTU purchase, or a need for chargeback per app.

### 13.10 Foundry network isolation 🚪

| Option | Pros | Cons |
|---|---|---|
| A. Public endpoints + Entra auth + IP restrictions | Easiest; every agent tool works; no DNS work | Data plane reachable from the internet; weaker audit story |
| **B. Private endpoints + BYO VNet for Agent Service, in production** | Private endpoints and the delegated subnet are cheap (a few dollars each per month); meets most audit expectations | Must be chosen at account creation; some agent tools don't work behind a VNet; people need a path in (§13.6) |
| C. Private everywhere including dev | Consistent | Slows experimentation; developer friction is the main cost |

**Recommendation: B** for production, A for non-prod/sandbox if the data there is non-sensitive. The infra cost of private networking is low; the real cost is ease of use, which §13.6 option A addresses.

### 13.11 Model deployment type

| Option | Pros | Cons |
|---|---|---|
| **A. Global Standard** | Lowest price per token; highest default quota; newest models first | Inference can run outside the customer's geography |
| B. Data Zone Standard | Keeps processing in the US or EU data zone | Priced higher than Global; slightly smaller model/region choice |
| C. Regional Standard | Processing in one region | Lower quota; fewer models |
| D. Provisioned throughput (PTU) | Predictable latency and spend at high volume | Commitment; only cheaper at sustained high usage |

**Recommendation: A**, unless data classification (F8) or GDPR requires B. Look at D only after 2–3 months of usage data.

### 13.12 Cloudflare origin pattern

| Option | Pros | Cons |
|---|---|---|
| **A. Cloudflare Tunnel** (`cloudflared` in the spoke, e.g. on Container Apps) | No public IP, no App Gateway, no inbound NSG rules, no Azure DDoS needed; tunnel itself has no Cloudflare charge | Must run ≥2 connector replicas for HA; Cloudflare becomes the only way in; HTTP(S)-focused |
| B. Public App Gateway WAF_v2 behind Cloudflare, locked to Cloudflare IPs + Authenticated Origin Pulls | Familiar Azure pattern; Azure-side WAF and logs | App Gateway ~$320/mo+ per instance; public IP to protect; Cloudflare IP list to keep current |
| C. Public PaaS endpoint (App Service / Container Apps) with access restrictions to Cloudflare | Cheap; no App Gateway | Origin reachable by other Cloudflare tenants unless origin auth is added |

**Recommendation: A.** This single choice removes App Gateway, DDoS and most inbound network work.

### 13.13 WAF placement

| Option | Pros | Cons |
|---|---|---|
| **A. Cloudflare WAF only** | One rule set to tune; no Azure WAF cost | Managed rulesets need a paid Cloudflare plan (confirm tier) |
| B. Cloudflare + App Gateway WAF | Defence in depth | Double cost and double tuning; false positives in two places |

**Recommendation: A**, paired with Tunnel.

### 13.14 AI gateway for public AI apps

| Option | Pros | Cons |
|---|---|---|
| **A. None at launch** — app calls its own Foundry endpoint privately | Simplest; cheapest | No central token limits or caching |
| B. Cloudflare AI Gateway | Caching, rate limiting, analytics at the edge | Calls Foundry from Cloudflare's network, which needs a public Foundry endpoint — conflicts with §13.10 B |
| C. Azure API Management AI gateway | Works with private Foundry; token limits and metering | Cost and operational effort (see §13.9 C) |

**Recommendation: A**, move to C together with §13.9 C.

### 13.15 Logging, SIEM and Defender

| Option | Pros | Cons |
|---|---|---|
| **A. Central Log Analytics (30–90 days), no Sentinel; Defender foundational CSPM + selected paid plans in prod** | Lowest run-rate; nothing extra to staff | No correlation or incident workflow; edge logs from Cloudflare stay in Cloudflare unless exported |
| B. Sentinel on the same workspace + Cloudflare Logpush | Real SIEM with Cloudflare and Azure signals together | Per-GB ingestion cost; needs someone watching it |
| C. Third-party SIEM | Fits an existing SOC | Export plumbing and licence |

~~**Recommendation: A**~~ → **Decision: B, overridden by customer (T3).**

- **Audit retention:** audit-relevant tables kept 1 year in low-cost long-term retention (SOC 2 / ISO 27001 evidence); everything else 90 days.
- **One central Log Analytics workspace** in the management subscription with Sentinel enabled. 90-day retention: Sentinel-enabled workspaces include 90 days of retention at no extra retention charge, so the cost is ingestion, not storage.
- **Data sources at launch:** Entra ID sign-in and audit logs, Azure Activity, Defender for Cloud alerts, Azure Firewall, Foundry and API diagnostics from production subscriptions, and Cloudflare logs.
- **Cloudflare → Sentinel:** Logpush (to Azure Blob or Event Hub) or the Cloudflare data connector. **Dependency:** Logpush for HTTP request logs usually needs the Cloudflare Enterprise plan; confirm in CF1, or use a lower-volume source such as firewall/security events.
- **Defender for Cloud:** all relevant paid plans on every **production** subscription (Servers if any VMs, Storage, Key Vault, Resource Manager, Containers if used, APIs if API Management is used, **AI services** for Foundry). Non-prod stays on free foundational CSPM. Vending applies this by product line and environment, so new prod subscriptions get the plans automatically.
- **Keeping ingestion cheap (ease and cost still apply):** send verbose diagnostics (e.g. firewall flow logs, storage reads) to the Basic/Auxiliary logs tier or leave them off; use Sentinel commitment tiers only once daily ingestion is stable; set a daily cap alert, not a hard cap.
- **Ownership:** the customer's **internal team** triages Sentinel incidents (G1). For ease of use, start with a small set of Microsoft analytics rules (Entra ID, Defender for Cloud, Azure Activity) and Microsoft Defender XDR incident integration, and add Cloudflare rules once the volume is understood. Agree working hours and an out-of-hours escalation path, since a small internal team won't cover 24×7.

### 13.16 Policy enforcement at launch

| Option | Pros | Cons |
|---|---|---|
| **A. Audit first, deny on a dated cutover** | Nothing breaks on day one; easy to tune | Non-compliant resources can be created until cutover |
| B. Deny from day one | Clean from the start | On brownfield, breaks existing pipelines; more support tickets |

**Recommendation: A** for brownfield, B is fine for a genuinely greenfield tenant.

### 13.17 IaC language

| Option | Pros | Cons |
|---|---|---|
| **A. Terraform** (ALZ Terraform accelerator + `avm-ptn-alz-sub-vending` + `cloudflare` provider) | One pipeline creates the subscription, spoke and Cloudflare DNS/tunnel; one language | State backend to secure and manage |
| B. Bicep | No state file; Azure-native | Cloudflare config needs a second tool, so vending becomes two pipelines |

~~**Recommendation: A.**~~ → **Decision: B, Bicep** (2026-11-30, provenance: asked). No state file to secure, Azure-native, and the client's Azure work stays in one language.

Consequence: **Cloudflare configuration needs its own approach**, because Bicep doesn't manage Cloudflare. Open decision CF10 — options:

| Option | Pros | Cons |
|---|---|---|
| a. Small separate Terraform config for Cloudflare only (tunnel, DNS, WAF, Access, Logpush) in the same repo, own workflow | Declarative, drift detection, Cloudflare's supported provider | Second tool and a small state file to keep (e.g. in the Management subscription storage) |
| b. Scripted Cloudflare API calls (CLI/PowerShell) in the vending pipeline | One pipeline, no state | Imperative; drift goes unnoticed; more code to maintain |
| c. Manual Cloudflare changes via the dashboard, documented runbook | Simplest to start | No audit trail in git; doesn't scale with subscription vending |

**Decision: a** (2026-11-30).

### 13.17a Microsoft accelerator vs our SMB-IaC

**Decision (2026-11-30, consultant):** use the **Microsoft ALZ IaC accelerator (Bicep)**, not our internal SMB-IaC. The client wants to own all the code in its own GitHub Enterprise, while SMB-IaC is built for a partner to control client deployments from the partner's org. SMB-IaC may serve as a reference (its Foundry module, its runbooks), but nothing is deployed from it. SMB-IaC's bootstrap also puts its deploy identity at `/`, so it would not avoid D1.

### 13.18 Indicative platform run-rate

Fixed monthly charges for shared platform services only (before workloads, data processing, log ingestion or tokens). Approximate; confirm in the pricing calculator.

| Item | Lean (recommended) | Standard |
|---|---|---|
| Firewall | Basic ~$290 | Standard ~$910 |
| DDoS | $0 (Cloudflare) | Network Protection ~$2,900 |
| Hybrid / admin access | Cloudflare Zero Trust (free tier) + Bastion Developer $0 | P2S VPN gateway ~$140 + Bastion Basic ~$140 |
| Ingress | Cloudflare Tunnel, $0 in Azure | App Gateway WAF_v2 ~$320 per app |
| AI gateway | none | API Management ~$150–700 |
| SIEM | **Sentinel (customer override, usage-based per GB)** | Sentinel (usage-based) |
| Defender for Cloud | **Paid plans on prod subscriptions (per resource / per token for AI)** | Paid plans everywhere |
| **Fixed total, approx.** | **~$300/mo + usage** | **~$4,500+/mo + usage** |

Plus Cloudflare subscription (plan per zone) outside Azure. With the T3 override, **Sentinel ingestion and Defender plans are now the main variable costs** of the lean option. They scale with log volume and the number of protected resources, so estimate them once we know the workload count (F1/V4) and expected daily log volume.

### 13.19 What would change these recommendations

- A regulatory framework (E1) such as PCI or HIPAA → Firewall Standard/Premium, Sentinel, longer retention.
- Confidential or regulated data sent to models (F8) → Data Zone deployments, private everywhere, CMK.
- On-prem data needed by a Foundry workload → S2S VPN or ExpressRoute (§13.6 C), private DNS resolver.
- More than ~3 production AI workloads or a PTU purchase → central AI hub with API Management (§13.9 C).
- CSP billing → vending option B (§13.7).

---

### 13.20 Pipeline runners (D2)

**Decision (2026-11-30, confirmed by consultant):** use GitHub-hosted runners for the platform pipeline. They have no fixed cost, the fewest failure points on bootstrap day and the fewest client asks, and Bicep deploys only need public ARM. Don't use the accelerator's default self-hosted private runners in Phase 1: about $250/mo estimated, the most bootstrap risk, and a long-lived token for the client to manage. Decide how agents get into private Foundry once answer 4.4 is in: a small self-hosted runner in the Foundry spoke, or the Bastion path. Options, pros and cons: `bootstrap-readiness.md` §7a. Two-way door.

## Known design constraints (from Microsoft documentation, 2026-11)

These apply whatever the answers are, and shape the questions above.

1. **Foundry Agent Service BYO VNet is a create-time, irreversible choice** per Foundry account. Changing it later means new projects in a new account. ([Networking options](https://learn.microsoft.com/azure/foundry/agents/concepts/networking-options))
2. **Agent subnet:** dedicated per Foundry account, delegated, /27 minimum, /24+ for production, same region as the account, RFC 1918 only. ([Private networking limitations](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks#limitations))
3. **Reserved ranges:** the agent VNet and every peered VNet (including the hub) must avoid `172.30.0.0/16`, `172.31.0.0/16` and other listed ranges. This constrains the **platform** address plan, not only the workload.
4. **Firewall:** allow Entra and managed-identity endpoints (or the `AzureActiveDirectory` tag) from agent subnets; no TLS inspection on that traffic.
5. **Quota is per subscription per region** for agent sessions and model deployments, which makes the vending design and the "shared hub vs per-workload" decision a capacity question as well as a governance one.
6. Microsoft's reference architecture for this is the [Baseline Microsoft Foundry chat architecture in an Azure landing zone](https://learn.microsoft.com/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-landing-zone); it lists what the workload team must tell the platform team at vending time (ingress profile, private endpoints, centralized AI resources).

## Likely conflicts to watch

| Conflict | Fires when | Default resolution |
|---|---|---|
| CSP vending permissions | V1 = CSP and automated vending wanted | Manual creation + automated post-creation pipeline |
| Address plan vs Foundry reserved ranges | D3 supernet overlaps 172.30/16 or 172.31/16 | Re-plan before the hub is built |
| TLS inspection vs agent subnet | D4 = Firewall Premium with TLS inspection | Exclude agent subnets from inspection |
| Double WAF cost | CF4 = both and J1 < $2k | Cloudflare WAF + Tunnel, no App Gateway WAF |
| Global deployments vs data residency | F5 = Global and F8 = confidential/regulated or GDPR | Data Zone or Regional deployments |
| Public origin exposure | CF2 = public origin without CF3 | Add Authenticated Origin Pulls or move to Tunnel |
| No day-2 owner | G1 not staffed | Managed service or enablement |

## Test environment (our side)

**Decision (2026-11-30, revised):** test in the **consultant's personal tenant** (pay-as-you-go) to keep cost low, instead of a new tenant. All code is tested there before any pull request reaches the client's repo. Lab data is synthetic and never presented as client evidence.

That tenant already holds other landing-zone hierarchies and many subscriptions, so the lab must stay fenced off. This is the same pattern as the client's Fabric subscription, which makes it a useful rehearsal:

- Deploy under its **own intermediate root** with a unique prefix (e.g. `flz`). Never reuse or move existing management groups.
- **Nothing at Tenant Root Group**: no policy, no role assignments. Existing subscriptions and hierarchies stay where they are.
- **Default management group setting:** don't change it in this tenant; it would affect everything else there. Test that step by reading the setting and dry-running the change only.
- Lab subscriptions are created for the lab and placed only under the `flz` hierarchy. Name them with the prefix.
- Use **PIM for your own elevation** during tests, and remove "elevated access" afterwards.
- **Tear down** the `flz` hierarchy and its subscriptions' resources after each test cycle; leave Sentinel off between cycles.

**Second test tenant — existing proof-of-concept tenant (2026-11-30).** A proof-of-concept tenant set up by the consultant's manager may be used for **no-cost tests only**. It already has its own landing-zone hierarchy, so:

- Allowed: `bicep build` / lint, `az deployment ... what-if` at management group and subscription scope, read-only queries.
- **Previews only** (confirmed 2026-11-30): no deployments of any kind, including cost-free ones.
- Not allowed without the manager's explicit OK: actual deployments, new management groups, policy or role assignments, changes to the existing hierarchy or default-management-group setting.
- Don't record its tenant ID, subscription IDs or names in this repo.
- Full end-to-end tests (bootstrap, firewall, Sentinel, Foundry) still run in the personal tenant.

Setup checklist (we create these; nothing here touches the client):

| # | Item | Why | Notes |
|---|---|---|---|
| L1 | ~~New Entra tenant~~ → **personal tenant**, fenced as above | Low cost; reuses existing billing | Check no existing policy at Tenant Root would interfere with the test |
| L2 | Azure billing for the lab | Pay for test resources | Personal pay-as-you-go. Budgets with alerts on every lab subscription (L8) |
| L3 | Three subscriptions: Management, Connectivity, one workload | Mirror the client's layout, including "partner creates, pipeline configures" | Add one extra subscription at Tenant Root to stand in for the Fabric subscription and prove it stays untouched |
| L4 | Entra ID P2 (trial is fine) | Test PIM and Conditional Access exclusions | 30-day trials expire; time the tests |
| L5 | GitHub organization for the lab | Run the accelerator bootstrap end to end (repos, environments, OIDC, runners) | GitHub Enterprise trial if we need runner groups or Enterprise Managed Users behaviour |
| L6 | *(Phase 2)* Cloudflare account + a cheap test domain | Test Tunnel, DNS, Access, WAF and the Terraform config | Free plan covers Tunnel and Access; managed WAF rules need a paid plan, so test those on a single month of Pro if needed |
| L7 | Foundry model quota in the client's region | Confirm the chosen models deploy and the agent subnet works behind Firewall Basic | Depends on client answer 1.1 (region) |
| L8 | Cost guardrails | Firewall, Sentinel and Defender run up cost | Budget with alerts on every lab subscription; tear down the hub and firewall between test runs |

## Delivery phases

**Decision (2026-11-30):** to hit first production agents within 30 days, split delivery. Resolves `TIMELINE_BROWNFIELD`. **Cloudflare is out of scope for Phase 1** (decided 2026-11-30).

### Phase 1 — MVP, live by day 30 (~2026-12-30)

| In scope | Notes |
|---|---|
| Management group hierarchy (CAF standard) with audit-mode policy, including SOC 2 / ISO 27001 sets | Nothing at Tenant Root; Fabric untouched |
| Management subscription: Log Analytics + Sentinel, Defender for Cloud, retention per E4 | |
| Connectivity subscription: hub VNet, Azure Firewall Basic, private DNS zones | No VPN unless client answer 1.3 requires it |
| **One** Foundry-Corp production subscription, configured by the sub-vending module run directly from the pipeline (no request form yet) | Private agents: BYO VNet, /24 agent subnet, private endpoints |
| Staff access path to the agents | Depends on client answer 1.13 (Teams / M365 Copilot, web app, or portal) |
| Admin access to private resources | **Without Cloudflare Zero Trust:** production Foundry is changed only through the pipeline; Bastion Developer for occasional VM access; developers build in a public non-prod Foundry (Phase 2) or the lab. If people need the prod Foundry portal, add a point-to-site VPN gateway (~$140/mo). Open item. |

Subscriptions already exist (provisioned by us as CSP partner); Phase 1 uses Management, Connectivity and AI agents – production.

### Phase 2 — after go-live

Subscription request form and vending workflow (we can create subscriptions ourselves as CSP partner); non-prod Foundry subscription; **Cloudflare** (Public-Cloudflare product line with Tunnel, WAF and the Terraform config; Zero Trust for admins; Cloudflare logs to Sentinel); policy deny cutover; Defender plan review; Fabric subscription migration.

### Critical path (business days from sending the access checklist)

| By day | Must be done | Owner |
|---|---|---|
| 0 | Access checklist sent (no GDAP: decided 2026-11-30) | Us |
| 3 | Guest group; time-boxed UAA at `/` (then Owner at Tenant Root Group and subscriptions); D1 answer (checklist 1.3); subscription list | Client Global Admin |
| 5 | Short answers back, especially IP range, data sensitivity and how staff use agents; GitHub Enterprise access | Client |
| 5 | Lab run of the Phase 1 code in the personal tenant passes, including bootstrap with the pinned versions and tests for D1 and D3 (`bootstrap-readiness.md` §7) | Us |
| 8 | Read-only tenant check clears the exception | Us |
| 10 | Bootstrap and platform deployed, with client approval in GitHub | Us |
| 15 | Foundry prod subscription configured; agents deployed | Us + client |
| 20 | Testing, Sentinel rules, access reviews | Both |
| 22 | Production go-live (buffer to day 30); remove our elevated access (`bootstrap-readiness.md` §9); client sends Entra logs to Sentinel (checklist 4.10) | Client / us |

Any client step that slips past its day moves go-live by the same amount.

## Conflicts log

| ID | Severity | Raised | Resolution | Status |
|---|---|---|---|---|
| `TIMELINE_BROWNFIELD` | High | 2026-11-30 (A3: <30 days, brownfield tenant) | Phase 1 MVP by day 30; everything else in phase 2 (see Delivery phases) | Resolved |
| `RETENTION_VS_AUDIT` | Medium | 2026-11-30 (E1: SOC 2 / ISO 27001 vs 90-day retention) | Keep 90 days interactive in Sentinel; keep audit-relevant tables (Entra sign-in and audit logs, Azure Activity, Defender for Cloud alerts and Sentinel incidents) for **1 year** in low-cost long-term retention. Other tables stay at 90 days. | Resolved |
| `CSP_VENDING_PERMISSIONS` | High | 2026-11-30 (V1: CSP via another partner) | No longer applies: V1 revised — we are the CSP partner and can create subscriptions ourselves. | Withdrawn |
| `NO_GDAP_ENTRA_TASKS` | Medium | 2026-11-30 (GDAP refused) | Bootstrap and Bicep deployment need no Entra role (managed identities with federated credentials). Entra-role tasks move to the client admin: guest invite and Conditional Access allowance (checklist 1.1), Entra logs to Sentinel (4.10, needed for `RETENTION_VS_AUDIT`), Teams/Copilot consent (4.4). We no longer create Conditional Access policies in Phase 1. | Resolved |
| `BICEP_ROOT_SCOPE_RBAC` | High | 2026-11-30 (accelerator source review) | The Bicep bootstrap needs User Access Administrator at `/` for the operator (ARM bug, per accelerator docs) and by default gives both pipeline identities **Landing Zone Management Owner at `/`** (`bicep_tenant_role_assignment_enabled`). This conflicts with "nothing at Tenant Root". Operator access: accepted as a time-boxed exception. Standing identity assignment: decision D1 — test `false` in the lab; if it fails, keep the default with client sign-off (checklist 1.3). | Open (D1) |

## Exceptions (block automated design until cleared)

| ID | Raised | Why | How to clear | Status |
|---|---|---|---|---|
| `pre-engagement-tenant-assessment-required` | 2026-11-30 (A1a) | Existing Azure Policy and RBAC state at Tenant Root Group and on the Fabric subscription is unknown. An unknown deny or DeployIfNotExists assignment at root would hit every ALZ subscription and is the most common cause of a failed first deployment. | Read-only inventory by someone with Reader at Tenant Root Group: policy assignments and exemptions at root and on the Fabric subscription, role assignments at root, and the tenant's default-management-group setting. If nothing conflicting is found, this exception is cleared and automated design proceeds. | **Open** |

## Open items and assumptions

_Filled in during the interview. Every `defaulted` or low-confidence answer is listed here for confirmation._

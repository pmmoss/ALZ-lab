# foundry-lz: Azure landing zone + Foundry (client engagement)

This is our working repo for one client: Azure platform landing zone built with **Microsoft's ALZ IaC accelerator (Bicep)**, deployed from the **client's GitHub Enterprise**, plus a private Microsoft Foundry production subscription. The client is never named here. Decisions and rules: [`AGENTS.md`](AGENTS.md).

> **Never commit** tenant, subscription or object IDs, tokens or customer data. Real values go only in git-ignored `*.local.*` files, `.out/` folders, or your filled copy of the workbook.

---

## Morning: step by step

### 1. Get the repo (2 min)

```bash
mkdir -p ~/repos/foundry-lz-client && cd ~/repos/foundry-lz-client
git clone https://github.com/pmmoss/ALZ-lab.git foundry-lz
cd foundry-lz
git switch docs/discovery          # working branch (main is the same commit)
```

If you already have it locally: `git pull`.

### 2. Check your tools (5 min)

```bash
pwsh -v                            # 7.4+
az version                         # azure-cli 2.75.0+
git --version
pwsh -c "Get-InstalledPSResource -Name ALZ,Az.Resources | Select Name,Version"   # ALZ 7.1.5
```

Missing modules: `pwsh -c "Install-PSResource -Name ALZ -Version 7.1.5; Install-PSResource -Name Az.Resources"`. No corporate proxy, no Cloud Shell.

### 3. Open your tracking workbook (5 min)

1. Open [`docs/bootstrap-workbook.xlsx`](docs/bootstrap-workbook.xlsx).
2. **Save a copy** as `docs/bootstrap-workbook.<client>.local.xlsx`. It's git-ignored, so real values can go in it. Or keep it in the client share / password manager.
3. Fill the **Client asks** sheet with what the client has sent so far. The summary at the bottom says **GO** or **NOT YET** for setup day.

### 4. Send or chase the client asks

- Not sent yet → send [`docs/implementation-access-checklist.docx`](docs/implementation-access-checklist.docx) and put today's date in "Requested".
- Sent → chase the rows still open. Setup day needs: 1.1, 1.2, 1.3, 2.1, 2.3, 3.1–3.5, 4.1, 4.2, 4.11.
- Book the **Global Admin screen share** (30 min) and the **GitHub org owner** for setup day.

### 5. When the workbook says GO: run setup day

Follow [`docs/bootstrap-runbook.md`](docs/bootstrap-runbook.md) top to bottom, and tick each step on the workbook's **Setup day** sheet:

| Runbook | What | Who |
|---|---|---|
| **C1** | Guests, group, temporary User Access Administrator at `/` | Client Global Admin (screen share) |
| **C2** | Sign in as guest, give the group Owner on Tenant Root Group + 3 subscriptions | You |
| **C3** | Read-only tenant check (clears the open blocker) | You |
| **C4** | Build the input files in `bootstrap/client/` (from the workbook **Inputs** sheet) | You |
| **C5** | Create GitHub token 1 in the client org. **Never paste it anywhere but the hidden prompt** | You (org owner) |
| **C6–C8** | Run the bootstrap, **read the plan against the C7 table**, apply, verify | You |
| **D** | Change the starter's expensive defaults (workbook **Parameter changes**), PR with what-if, client approves, deploy | You + client approvers |
| **E** | Production subscription, Entra logs to Sentinel, Foundry | You + client admin |
| **F** | Remove our elevated access, hand over the bootstrap state | You + client GA |

Log every elevated role on the workbook's **Access log** sheet when it's granted and when it's removed.

### 6. End of day

```bash
git status                         # only docs/code changes; never *.local.* or .out/
git add -A && git commit -m "<what changed>" && git push
```

Record anything learned (blockers, decisions) in [`docs/discovery.md`](docs/discovery.md), and lasting decisions in `AGENTS.md`.

---

## About "the client repo"

- The **bootstrap creates the client's code repos itself**, in their GitHub org: `<prefix>-mgmt` (Bicep + workflows) and `<prefix>-mgmt-templates`. That's where the landing-zone code lives and what the client owns. You clone `<prefix>-mgmt` for runbook step D.
- **This repo** is our engagement record (discovery, runbook, workbook, lab). It is **not** pushed to the client by default. Some files are internal: `docs/bootstrap-readiness.md`, `lab/`, and parts of `docs/discovery.md` (pricing notes, internal tooling). If the client wants this repo too, review those files first, then add their repo as `origin`. The remote `lab` points to the private `pmmoss/ALZ-lab`.

## What's where

| Path | What |
|---|---|
| [`docs/implementation-access-checklist.md`](docs/implementation-access-checklist.md) / `.docx` | The ask we send the client (access, subscriptions, GitHub, short questions) |
| [`docs/bootstrap-runbook.md`](docs/bootstrap-runbook.md) | **Setup-day steps** (sections A–F) |
| [`docs/bootstrap-workbook.xlsx`](docs/bootstrap-workbook.xlsx) | Tracking workbook (blank template). Regenerate with `python3 bootstrap/build-workbook.py` (needs `openpyxl`) |
| [`docs/bootstrap-readiness.md`](docs/bootstrap-readiness.md) | Internal: why each permission is needed, `inputs.yaml` sources, GitHub tokens, decisions D1–D3, lab notes |
| [`docs/discovery.md`](docs/discovery.md) | Discovery record: requirements, decisions with pros/cons, conflicts, exceptions |
| `bootstrap/client/` | Client input templates; copy to `*.local.yaml` on setup day |
| `bootstrap/build-plz.py` | Builds `platform-landing-zone.local.yaml` from the pinned starter (v2.5.0) + our overrides |
| `lab/d1/` | Lab test for D1 (the pipeline identities' role at `/`). Run 1 stopped at plan; see its README |
| `docs/client-request-pack.*` | Older long-form ask; superseded for Phase 1 by the checklist |

**Pinned versions:** ALZ module 7.1.5 · accelerator-bootstrap-modules v7.3.2 · alz-bicep-accelerator v2.5.0.

**Open decision:** D1 is tested only to the plan stage, so the client run uses Microsoft's default (client approves in checklist 1.3).

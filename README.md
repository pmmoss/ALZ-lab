# Factory Direct Enterprises: Azure landing zone

Our working repo for bootstrapping FDE's Azure landing zone (ALZ accelerator, Bicep) and its GitHub pipeline. Phase 1 is repos, management groups and logging only; networking and Foundry come later by PR.

| File | What |
| --- | --- |
| [`CLIENT-TODO.md`](CLIENT-TODO.md) | Client-facing: what FDE does before, during and after setup day |
| [`docs/bootstrap-runbook.md`](docs/bootstrap-runbook.md) | Internal: setup-day steps, starter changes, hand-off, adding networking later |
| `bootstrap/client/inputs.example.yaml` | Bootstrap inputs template; copy to `inputs.local.yaml` (git-ignored) |
| `bootstrap/client/platform-landing-zone.overrides.yaml` | Our overrides for the starter's platform file |
| `bootstrap/build-plz.py` | Builds `platform-landing-zone.local.yaml` from the pinned starter + overrides |
| [`AGENTS.md`](AGENTS.md) | Decisions and rules |

**Never commit** IDs, tokens or customer data. Real values go only in `*.local.*` files and `.out/` folders.

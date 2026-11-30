#!/usr/bin/env python3
"""Generate docs/bootstrap-workbook.xlsx (blank tracking template, placeholders only).

Re-run after changing the runbook or checklist:  python3 bootstrap/build-workbook.py
Fill a COPY named bootstrap-workbook.<client>.local.xlsx (git-ignored) or keep it in the client share.
"""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT = "docs/bootstrap-workbook.xlsx"
F = "Arial"
HDR_FILL = PatternFill("solid", fgColor="1F3864")
INPUT_FILL = PatternFill("solid", fgColor="FFFF00")
EX_FONT = Font(name=F, italic=True, color="808080", size=10)
BODY = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

wb = Workbook()


def sheet(title, headers, widths, rows, input_cols=(), status=None, yesno=None, freeze="A2"):
    ws = wb.create_sheet(title)
    for c, (h, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(name=F, size=10, bold=True, color="FFFFFF")
        cell.fill = HDR_FILL
        cell.alignment = WRAP
        cell.border = BOX
        ws.column_dimensions[cell.column_letter].width = w
    for r, row in enumerate(rows, 2):
        example = str(row[0]).upper() == "EXAMPLE"
        for c, v in enumerate(row, 1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.font = EX_FONT if example else BODY
            cell.alignment = WRAP
            cell.border = BOX
            if c in input_cols and not example:
                cell.fill = INPUT_FILL
    last = len(rows) + 1
    if status:
        col, values = status
        dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{col}2:{col}{last}")
    if yesno:
        dv = DataValidation(type="list", formula1='"Done,Not done,N/A,Failed"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{yesno}2:{yesno}{last}")
    ws.freeze_panes = freeze
    return ws, last


# ---------------------------------------------------------------- How to use
ws = wb.active
ws.title = "How to use"
lines = [
    ("Bootstrap workbook: ALZ accelerator (Bicep) in the client tenant", True),
    ("Companion to docs/bootstrap-runbook.md (step IDs match). Blank template: never commit real values.", False),
    ("", False),
    ("Legend", True),
    ("Yellow cells = you fill in. Grey italic rows marked EXAMPLE show the expected format; leave or delete them.", False),
    ("Status and Done columns have drop-down lists. Summary counts on 'Client asks' update automatically.", False),
    ("", False),
    ("Where real values go", True),
    ("Save a copy as bootstrap-workbook.<client>.local.xlsx (git-ignored) or keep it in the client share / password manager.", False),
    ("Subscription IDs, object IDs and tenant ID may go in the local copy. Tokens and passwords never go anywhere in this workbook.", False),
    ("", False),
    ("Sheets", True),
    ("Client asks: every item from implementation-access-checklist, with dates and status. Runbook section A.", False),
    ("Inputs: every value the bootstrap input files need, and where it comes from. Runbook C4.", False),
    ("Setup day: runbook steps A-F with done/time/notes.", False),
    ("Parameter changes: starter defaults to change before the first deploy. Runbook section D.", False),
    ("Access log: every elevated role we hold, when granted, when removed. Runbook C1-C2 and F.", False),
    ("", False),
    ("Pinned versions: ALZ module 7.1.5, accelerator-bootstrap-modules v7.3.2, alz-bicep-accelerator v2.5.0", False),
]
for r, (text, bold) in enumerate(lines, 1):
    c = ws.cell(row=r, column=1, value=text)
    c.font = Font(name=F, size=12 if r == 1 else 10, bold=bold)
ws.column_dimensions["A"].width = 120

# ---------------------------------------------------------------- Client asks
asks = [
    ("1.1", "Invite our engineers as guests, MFA, one security group; Conditional Access lets them in", "Global Admin", "", "Setup day", "inputs: (guest group object ID used in C1/C2)"),
    ("1.2", "Temporary User Access Administrator at / for the guest group (elevate, one command, elevate off)", "Global Admin", "", "Setup day", "Access log"),
    ("1.3", "Approve pipeline identities' Landing Zone Management Owner at / (Microsoft default; D1)", "Global Admin / IT lead", "Yes (we test the narrower option)", "Setup day", "bicep_tenant_role_assignment_enabled"),
    ("1.4", "Two break-glass Global Admin accounts (recommended, their team)", "Global Admin", "", "Recommended", ""),
    ("2.1", "Subscription names + IDs: Management, Connectivity, AI agents - production", "IT lead", "", "Setup day", "subscription_ids.*, bootstrap_subscription_id"),
    ("2.2", "Anything already running in them?", "IT lead", "Empty", "Setup day", ""),
    ("2.3", "Fabric subscription ID (left alone)", "IT lead", "", "Setup day", "C3 check, C7 plan check"),
    ("3.1", "GitHub organization name", "GitHub owner", "", "Setup day", "github_organization_name"),
    ("3.2", "github.com or <name>.ghe.com; Enterprise Managed Users? accounts for us", "GitHub owner", "github.com", "Setup day", "github_organization_domain_name"),
    ("3.3", "Org owner for one engineer on setup day, then Write", "GitHub owner", "", "Setup day", "Access log"),
    ("3.4", "Actions (GitHub + Microsoft actions), fine-grained tokens (approve ours), OIDC allowed", "GitHub owner", "", "Setup day", ""),
    ("3.5", "2+ production approvers with GitHub usernames", "IT lead", "", "Setup day", "apply_approvers"),
    ("4.1", "Azure region", "IT lead", "East US 2", "Setup day", "bootstrap_location, starter_locations"),
    ("4.2", "IP range (/16, no overlap with office/VPN)", "IT / network", "A /16 in 10.x", "Setup day", "hub addressPrefixes (runbook D)"),
    ("4.3", "Connection to office network needed?", "IT / network", "No", "Before first deploy", "VPN gateway setting"),
    ("4.4", "How staff use agents: Teams/M365 Copilot, web app, Foundry portal", "Business owner", "(no default)", "Before Foundry", "Foundry design (runbook E5)"),
    ("4.5", "Most sensitive data the agents see", "Business owner", "Internal", "Before Foundry", ""),
    ("4.6", "Compliance frameworks", "IT lead", "SOC 2 + ISO 27001", "Before first deploy", "policy initiatives"),
    ("4.7", "Security and budget alert emails", "IT lead", "(no default)", "Before first deploy", "security contact email, budgets"),
    ("4.8", "Monthly platform budget ceiling", "Finance / IT lead", "~$300/mo fixed + usage", "Before first deploy", "budgets"),
    ("4.9", "Direct Foundry portal access to production?", "Business owner", "No", "Before Foundry", "P2S VPN yes/no"),
    ("4.10", "Entra logs to Sentinel (10 min, after setup)", "Security / Global Admin", "Yes", "After first deploy", "runbook E4"),
    ("4.11", "Naming prefix", "IT lead", "alz", "Setup day", "service_name, management_group_id_prefix"),
]
STATUSES = ["Not sent", "Requested", "Received", "Default OK", "Blocked"]
rows = [r[:4] + (r[4], "", "", "Not sent", "") + (r[5],) for r in asks]
ws, last = sheet(
    "Client asks",
    ["#", "Item", "Who (client)", "Our default", "Needed by", "Requested (date)", "Received (date)", "Status", "Answer / notes (no secrets)", "Feeds"],
    [6, 60, 18, 24, 18, 14, 14, 13, 40, 34],
    rows, input_cols=(6, 7, 8, 9), status=("H", STATUSES),
)
for col in ("F", "G"):
    for r in range(2, last + 1):
        ws[f"{col}{r}"].number_format = "yyyy-mm-dd"
s = last + 2
ws.cell(row=s, column=1, value="Summary").font = BOLD
for i, st in enumerate(STATUSES):
    ws.cell(row=s + 1 + i, column=2, value=st).font = BODY
    ws.cell(row=s + 1 + i, column=3, value=f'=COUNTIF($H$2:$H${last},B{s + 1 + i})').font = BODY
r0 = s + 1 + len(STATUSES)
ws.cell(row=r0, column=2, value="Setup-day items still open").font = BOLD
ws.cell(row=r0, column=3,
        value=f'=COUNTIFS($E$2:$E${last},"Setup day",$H$2:$H${last},"<>Received",$H$2:$H${last},"<>Default OK")').font = BOLD
ws.cell(row=r0 + 1, column=2, value="Go for setup day?").font = BOLD
ws.cell(row=r0 + 1, column=3, value=f'=IF(C{r0}=0,"GO","NOT YET")').font = BOLD
ws.conditional_formatting.add(f"H2:H{last}", FormulaRule(formula=[f'$H2="Blocked"'], fill=PatternFill("solid", fgColor="F4B6B6")))
ws.conditional_formatting.add(f"H2:H{last}", FormulaRule(formula=[f'OR($H2="Received",$H2="Default OK")'], fill=PatternFill("solid", fgColor="C6EFCE")))

# ---------------------------------------------------------------- Inputs
inputs = [
    ("EXAMPLE", "subscription_ids.management", "00000000-0000-0000-0000-000000000000", "2.1", "No", "GUID format"),
    ("inputs.local.yaml", "bootstrap_location", "eastus2", "4.1", "No", ""),
    ("inputs.local.yaml", "subscription_ids.management", "", "2.1", "No", "Also used for identity, security (D3) and bootstrap_subscription_id"),
    ("inputs.local.yaml", "subscription_ids.connectivity", "", "2.1", "No", ""),
    ("inputs.local.yaml", "service_name", "", "4.11", "No", "Prefix, e.g. alz"),
    ("inputs.local.yaml", "github_organization_name", "", "3.1", "No", ""),
    ("inputs.local.yaml", "github_organization_domain_name", "github.com", "3.2", "No", "Only set if <name>.ghe.com"),
    ("inputs.local.yaml", "apply_approvers", "", "3.5", "No", "GitHub usernames, comma-separated"),
    ("inputs.local.yaml", "bicep_tenant_role_assignment_enabled", "true", "1.3 / D1", "No", "false only after lab/d1 passes"),
    ("env var", "TF_VAR_github_personal_access_token", "(never written here)", "C5", "YES", "Hidden prompt in C6 only"),
    ("platform-landing-zone.local.yaml", "starter_locations", '["eastus2"]', "4.1", "No", "Built by bootstrap/build-plz.py"),
    ("platform-landing-zone.local.yaml", "management_group_id_prefix", "", "4.11", "No", "Empty or <prefix>-"),
    ("Runbook C1/C2", "Client tenant ID", "", "-", "No", "Local copy only"),
    ("Runbook C1/C2", "Guest group object ID", "", "1.1", "No", "Local copy only"),
    ("Runbook C3/C7", "Fabric subscription ID", "", "2.3", "No", "Must never appear in subscription placement"),
    ("Runbook E1", "AI agents - production subscription ID", "", "2.1", "No", ""),
    ("Runbook D", "Hub address space (/22 or /23 from the /16)", "", "4.2", "No", "Avoid 172.30/16, 172.31/16"),
    ("Runbook D", "Foundry spoke address space incl. /24 agent subnet", "", "4.2", "No", ""),
    ("Runbook D", "Security contact email", "", "4.7", "No", ""),
]
ws, last = sheet("Inputs", ["File / where", "Key", "Value", "From (checklist / step)", "Secret?", "Notes"],
                 [30, 40, 42, 20, 9, 50], inputs, input_cols=(3,))

# ---------------------------------------------------------------- Setup day
steps = [
    ("A1", "Send implementation-access-checklist.docx", "Us"), ("A2", "All setup-day asks Received / Default OK ('Client asks' says GO)", "Us"),
    ("A3", "Global Admin screen share booked", "Us + client GA"), ("A4", "GitHub owner booked for setup day", "Us + client"),
    ("A5 / B", "Workstation: pwsh 7.4+, az 2.75+, git, ALZ 7.1.5, Az.Resources", "Us"),
    ("C1", "Guests + group + CA allowance; UAA at / granted; elevate switched off", "Client GA"),
    ("C2", "Guest sign-in works; Owner on Tenant Root Group and 3 subscriptions; re-login", "Us"),
    ("C3", "Read-only tenant check done; exception cleared or escalated", "Us"),
    ("C4", "inputs.local.yaml + platform-landing-zone.local.yaml built; no placeholders left", "Us"),
    ("C5", "Token 1 created (and approved if required)", "Us + GitHub owner"),
    ("C6", "Deploy-Accelerator run started (pinned versions)", "Us"),
    ("C7", "Plan reviewed against the checklist; 0 to destroy; Fabric not placed", "Us"),
    ("C8", "Applied; identities, alz MG, repos, team, environments verified", "Us"),
    ("D", "Starter defaults changed ('Parameter changes' all Done)", "Us"),
    ("D1", "PR opened; CI what-if attached to PR", "Us"),
    ("D2", "Client approved; CD run: int-root", "Client approvers"), ("D2", "CD: platform (+ children, RBAC)", "Client approvers"),
    ("D2", "CD: landingzones (+ corp, RBAC)", "Client approvers"), ("D2", "CD: decommissioned / sandbox", "Client approvers"),
    ("D2", "CD: logging (Sentinel)", "Client approvers"), ("D2", "CD: hub networking (Firewall Basic)", "Client approvers"),
    ("D5", "Second CD run with no changes succeeds", "Us"),
    ("E1", "AI prod subscription moved under alz", "Us"), ("E2", "Corp placement in code (PR)", "Us"),
    ("E3", "Foundry providers registered", "Us"), ("E4", "Entra logs to Sentinel; 1-year audit-table retention", "Client admin + us"),
    ("E5", "Foundry spoke + private Foundry (PR)", "Us"),
    ("F1", "Our Owner / UAA removed (see Access log)", "Us"), ("F2", "Reader on alz (Option A) or nothing", "Us"),
    ("F3", "Token revoked; GitHub role reduced to Write", "Us + GitHub owner"),
    ("F4", "Bootstrap output (Terraform state) handed over or re-run agreed", "Us + client"),
    ("F5", "Client GA confirmed root-scope assignments", "Client GA"), ("F6", "Dates recorded in discovery.md", "Us"),
]
ws, last = sheet("Setup day", ["Step", "What", "Who", "Done", "Date / time", "Notes / evidence link"],
                 [8, 70, 18, 11, 16, 50], [s + ("", "", "") for s in steps], input_cols=(4, 5, 6), yesno="D")
done_row = last + 2
ws.cell(row=done_row, column=2, value="Steps done").font = BOLD
ws.cell(row=done_row, column=4, value=f'=COUNTIF($D$2:$D${last},"Done")&" / "&(ROWS($D$2:$D${last})-COUNTIF($D$2:$D${last},"N/A"))').font = BOLD

# ---------------------------------------------------------------- Parameter changes
params = [
    ("all .bicepparam", "parLocations", "2 regions", "['eastus2'] only; remove 2nd hub", "One region"),
    ("hubnetworking/main.bicepparam", "azureFirewallSettings.azureSkuTier", "Standard", "Basic", "Decision: Firewall Basic"),
    ("hubnetworking/main.bicepparam", "ddosProtectionPlanSettings.deployDdosProtectionPlan", "true", "false", "No DDoS plan"),
    ("hubnetworking/main.bicepparam", "vpnGatewaySettings.deployVpnGateway", "true", "false", "No on-prem (4.3); P2S only if 4.9 = yes"),
    ("hubnetworking/main.bicepparam", "expressRouteGatewaySettings.deployExpressRouteGateway", "true", "false", "No ExpressRoute"),
    ("hubnetworking/main.bicepparam", "bastionHostSettings.deployBastion", "true (Standard)", "false", "Bastion Developer per VM network (discovery 13.6)"),
    ("hubnetworking/main.bicepparam", "addressPrefixes + subnets", "10.0.0.0/...", "From 4.2", "No overlap; avoid 172.30/16, 172.31/16"),
    ("logging/main.bicepparam", "parLogAnalyticsWorkspaceLogRetentionInDays", "365", "90", "Audit tables 1 year separately (E4)"),
    ("logging/main.bicepparam", "parLogAnalyticsWorkspaceSolutions", "includes SecurityInsights", "keep", "Sentinel at launch"),
    ("mgmt-groups/*.bicepparam", "managementGroupDoNotEnforcePolicyAssignments", "false", "true", "Phase 1 audit-only"),
    ("policy parameters", "security contact email (search emailSecurityContact)", "placeholder", "From 4.7", "Defender alerts"),
]
sheet("Parameter changes", ["File", "Parameter", "Starter default (v2.5.0)", "Set to", "Why", "Done", "PR link"],
      [32, 50, 24, 30, 42, 11, 30], [p + ("", "") for p in params], input_cols=(6, 7), yesno="F")

# ---------------------------------------------------------------- Access log
access = [
    ("EXAMPLE", "Guest group", "User Access Administrator", "/", "Client GA", "2026-12-03",
     'az role assignment delete --assignee <guest-group-object-id> --role "User Access Administrator" --scope "/"', "", ""),
    ("C1", "Guest group", "User Access Administrator", "/", "Client GA", "",
     'az role assignment delete --assignee <guest-group-object-id> --role "User Access Administrator" --scope "/"', "", ""),
    ("C2", "Guest group", "Owner", "Tenant Root Group", "Us", "",
     'az role assignment delete --assignee <guest-group-object-id> --role Owner --scope /providers/Microsoft.Management/managementGroups/<client-tenant-id>', "", ""),
    ("C2", "Guest group", "Owner", "Management subscription", "Us", "", 'az role assignment delete --assignee <guest-group-object-id> --role Owner --scope /subscriptions/<management-subscription-id>', "", ""),
    ("C2", "Guest group", "Owner", "Connectivity subscription", "Us", "", 'az role assignment delete --assignee <guest-group-object-id> --role Owner --scope /subscriptions/<connectivity-subscription-id>', "", ""),
    ("C2", "Guest group", "Owner", "AI prod subscription", "Us", "", 'az role assignment delete --assignee <guest-group-object-id> --role Owner --scope /subscriptions/<ai-prod-subscription-id>', "", ""),
    ("A4", "Engineer (GitHub)", "Org owner", "Client GitHub org", "GitHub owner", "", "Owner reduces to Write on the 2 repos", "", ""),
    ("C8", "plan + apply identities", "Landing Zone Management Owner", "/", "Bootstrap", "", "Standing by design (D1 = default; client approved 1.3)", "", ""),
]
ws, last = sheet("Access log", ["Step", "Principal", "Role", "Scope", "Granted by", "Granted (date)", "Removal command / action", "Removed (date)", "Days held"],
                 [8, 22, 28, 26, 14, 14, 80, 14, 11], access, input_cols=(6, 8))
for r in range(2, last + 1):
    ws[f"F{r}"].number_format = "yyyy-mm-dd"
    ws[f"H{r}"].number_format = "yyyy-mm-dd"
    if ws[f"A{r}"].value != "EXAMPLE":
        ws[f"I{r}"] = f'=IF(F{r}="","",IF(H{r}="",TODAY()-F{r},H{r}-F{r}))'
        ws[f"I{r}"].font = BODY
        ws[f"I{r}"].number_format = "0"
ws.conditional_formatting.add(f"I2:I{last}", FormulaRule(formula=[f'AND(ISNUMBER($I2),$I2>10,$H2="",$C2<>"Landing Zone Management Owner")'], fill=PatternFill("solid", fgColor="F4B6B6")))
ws.cell(row=last + 2, column=2, value="Red Days held = elevated access past the 10-business-day target (runbook F).").font = EX_FONT

wb.save(OUT)
print("wrote", OUT)

#!/usr/bin/env bash
# D1 lab check — READ-ONLY. Run after bootstrap and after each CD run.
# Answers: do the plan/apply identities hold any role at "/" or on the Tenant Root Group?
# Is flz-alz in place with only the lab subscriptions? Is the Fabric stand-in untouched?
#
# Usage:
#   LAB_TENANT_ID=<id> MGMT_SUB=<id> [FABRIC_SUB=<id>] ./lab/d1/check-d1.sh [label]
# Output snapshots go to lab/d1/.out/ (git-ignored: they contain IDs). Never commit them.
set -euo pipefail

: "${LAB_TENANT_ID:?set LAB_TENANT_ID (personal lab tenant)}"
: "${MGMT_SUB:?set MGMT_SUB (flz-management subscription id)}"
INT_ROOT="${INT_ROOT:-flz-alz}"
LOC="${LOC:-eastus2}"
ID_RG="${ID_RG:-rg-flz-mgmt-identity-${LOC}-1}"
PLAN_MI="${PLAN_MI:-id-flz-mgmt-${LOC}-plan-1}"
APPLY_MI="${APPLY_MI:-id-flz-mgmt-${LOC}-apply-1}"
LABEL="${1:-$(date +%Y%m%d-%H%M%S)}"
OUT="$(cd "$(dirname "$0")" && pwd)/.out/$LABEL"
TRG="/providers/Microsoft.Management/managementGroups/${LAB_TENANT_ID}"

# Guard: never run against the POC or client tenant.
current="$(az account show --query tenantId -o tsv)"
if [[ "$current" != "$LAB_TENANT_ID" ]]; then
  echo "REFUSING: signed in to a different tenant than LAB_TENANT_ID. Run: az login --tenant \"\$LAB_TENANT_ID\"" >&2
  exit 2
fi
mkdir -p "$OUT"
fail=0
pass() { echo "PASS  $*"; }
bad()  { echo "FAIL  $*"; fail=1; }
info() { echo "INFO  $*"; }

plan_id="$(az identity show -g "$ID_RG" -n "$PLAN_MI" --subscription "$MGMT_SUB" --query principalId -o tsv 2>/dev/null || true)"
apply_id="$(az identity show -g "$ID_RG" -n "$APPLY_MI" --subscription "$MGMT_SUB" --query principalId -o tsv 2>/dev/null || true)"
BEFORE=0; [[ -z "$plan_id$apply_id" ]] && { BEFORE=1; info "plan/apply identities not found: BEFORE-bootstrap baseline mode"; plan_id=none; apply_id=none; }

# 1. Root "/" — the D1 question.
az role assignment list --scope "/" --query "[?scope=='/']" -o json > "$OUT/root-assignments.json"
n_mi_root="$(az role assignment list --scope "/" \
  --query "length([?scope=='/' && (principalId=='$plan_id' || principalId=='$apply_id')])" -o tsv)"
[[ "$n_mi_root" == "0" ]] && pass "no plan/apply assignment at /" || bad "$n_mi_root plan/apply assignment(s) at / (D1 option b not in effect)"
info "all assignments at /: $(az role assignment list --scope / --query "length([?scope=='/'])" -o tsv) (expect only your temporary UAA plus any pre-existing)"

# 2. Tenant Root Group.
az role assignment list --scope "$TRG" --query "[?scope=='$TRG']" -o json > "$OUT/trg-assignments.json"
n_mi_trg="$(az role assignment list --scope "$TRG" \
  --query "length([?scope=='$TRG' && (principalId=='$plan_id' || principalId=='$apply_id')])" -o tsv)"
[[ "$n_mi_trg" == "0" ]] && pass "no plan/apply assignment on Tenant Root Group" || bad "$n_mi_trg plan/apply assignment(s) on Tenant Root Group"
az policy assignment list --scope "$TRG" --query "[?scope=='$TRG'].{name:name, displayName:displayName}" -o json > "$OUT/trg-policy.json"
info "policy assignments on Tenant Root Group: $(az policy assignment list --scope "$TRG" --query "length([?scope=='$TRG'])" -o tsv) (compare with the pre-run snapshot; must not grow)"

if (( ! BEFORE )); then
# 3. Identity roles on the intermediate root.
INT="/providers/Microsoft.Management/managementGroups/${INT_ROOT}"
az role assignment list --scope "$INT" --query "[?scope=='$INT'].{principal:principalId, role:roleDefinitionName}" -o json > "$OUT/introot-assignments.json"
info "apply roles on $INT_ROOT: $(az role assignment list --scope "$INT" --query "[?scope=='$INT' && principalId=='$apply_id'].roleDefinitionName" -o tsv | paste -sd, -)"
info "plan roles on $INT_ROOT:  $(az role assignment list --scope "$INT" --query "[?scope=='$INT' && principalId=='$plan_id'].roleDefinitionName" -o tsv | paste -sd, -)"

# 4. Hierarchy and stacks.
az account management-group show -n "$INT_ROOT" -e -r -o json > "$OUT/hierarchy.json" \
  && pass "$INT_ROOT exists (hierarchy saved)" || bad "$INT_ROOT not found"
az stack mg list --management-group-id "$INT_ROOT" --query "[].{name:name, state:provisioningState}" -o table | tee "$OUT/stacks-mg.txt" || true
az stack sub list --subscription "$MGMT_SUB" --query "[].{name:name, state:provisioningState}" -o table | tee "$OUT/stacks-sub.txt" || true

fi

# 5. Fabric stand-in must still sit directly under the Tenant Root Group.
if [[ -n "${FABRIC_SUB:-}" ]]; then
  parent="$(az rest --method post \
    --url "https://management.azure.com/providers/Microsoft.Management/getEntities?api-version=2021-04-01" \
    --query "value[?name=='$FABRIC_SUB'].properties.parent.id | [0]" -o tsv)"
  [[ "$parent" == "$TRG" ]] && pass "Fabric stand-in still under Tenant Root Group" || bad "Fabric stand-in parent is now: $parent"
  az role assignment list --subscription "$FABRIC_SUB" --query "[?starts_with(scope, '/subscriptions/')].{role:roleDefinitionName, principal:principalId}" -o json > "$OUT/fabric-assignments.json"
  info "Fabric stand-in direct assignments saved (compare with pre-run snapshot)"
fi

echo "Snapshots: $OUT"
exit $fail

#!/usr/bin/env bash
# D1 lab teardown. DRY RUN by default: prints every command. Pass --apply to execute.
# Only touches names starting with "flz" in the personal lab tenant (tenant guard below).
#
# Usage:
#   LAB_TENANT_ID=<id> MGMT_SUB=<id> CONN_SUB=<id> OPERATOR_ID=<your-object-id> ./lab/d1/teardown.sh [--apply]
#
# Not covered here (do by hand):
#   - Bootstrap Terraform state: after this script, delete the Deploy-Accelerator output folder.
#   - GitHub: delete the lab repos (main + templates) and the approvers team in the lab org; revoke token 1.
#   - Budget alerts, if you want them gone.
set -euo pipefail

: "${LAB_TENANT_ID:?}"; : "${MGMT_SUB:?}"; : "${CONN_SUB:?}"; : "${OPERATOR_ID:?set OPERATOR_ID (your object id) to remove your temporary roles}"
INT_ROOT="${INT_ROOT:-flz-alz}"
LOC="${LOC:-eastus2}"
APPLY=0; [[ "${1:-}" == "--apply" ]] && APPLY=1
TRG="/providers/Microsoft.Management/managementGroups/${LAB_TENANT_ID}"

current="$(az account show --query tenantId -o tsv)"
[[ "$current" == "$LAB_TENANT_ID" ]] || { echo "REFUSING: wrong tenant." >&2; exit 2; }
[[ "$INT_ROOT" == flz* ]] || { echo "REFUSING: INT_ROOT must start with flz." >&2; exit 2; }

run() { echo "+ $*"; if (( APPLY )); then "$@" || echo "  (failed, continuing)"; fi; }
(( APPLY )) && echo "APPLY MODE: deleting lab resources" || echo "DRY RUN: nothing will change. Re-run with --apply."

# 1. Move lab subscriptions back under the Tenant Root Group (management groups can't be deleted with children).
for s in "$MGMT_SUB" "$CONN_SUB" ${CORP_SUB:-}; do   # CORP_SUB: the AI-agents-prod stand-in, if moved
  run az account management-group subscription add --name "$LAB_TENANT_ID" --subscription "$s"
done

# 2. Subscription-scope stacks (logging etc.) in the lab subscriptions, deleting what they manage.
for s in "$MGMT_SUB" "$CONN_SUB"; do
  for st in $(az stack sub list --subscription "$s" --query "[].name" -o tsv 2>/dev/null); do
    run az stack sub delete --subscription "$s" --name "$st" --action-on-unmanage deleteAll --yes
  done
done

# 3. Management-group stacks at the intermediate root. Several passes because child MGs must go before parents.
for pass in 1 2 3; do
  stacks="$(az stack mg list --management-group-id "$INT_ROOT" --query "[].name" -o tsv 2>/dev/null || true)"
  [[ -z "$stacks" ]] && break
  for st in $stacks; do
    run az stack mg delete --management-group-id "$INT_ROOT" --name "$st" --action-on-unmanage deleteAll --yes
  done
  (( APPLY )) || break
done

# 4. Any flz-* child management groups left, then the intermediate root (created by the bootstrap).
for mg in $(az account management-group list --query "[?starts_with(name,'flz-') && name!='$INT_ROOT'].name" -o tsv); do
  run az account management-group delete --name "$mg"
done
run az account management-group delete --name "$INT_ROOT"

# 5. Bootstrap resources: resource groups (identities) and the custom What If role.
for rg in $(az group list --subscription "$MGMT_SUB" --query "[?starts_with(name,'rg-flz-')].name" -o tsv); do
  run az group delete --subscription "$MGMT_SUB" --name "$rg" --yes --no-wait
done
for rd in $(az role definition list --custom-role-only true --query "[?contains(roleName,'(flz-mgmt)')].name" -o tsv); do
  run az role definition delete --name "$rd"
done

# 6. Last: remove temporary operator roles you added for this run. SKIP_OPERATOR=1 when they pre-existed
#    (lab tenant 2026-11-30: Contributor + UAA at "/" and Owner on subs were already standing — keep them).
if [[ "${SKIP_OPERATOR:-0}" != "1" ]]; then
run az role assignment delete --assignee "$OPERATOR_ID" --role "Owner" --scope "/subscriptions/$MGMT_SUB"
run az role assignment delete --assignee "$OPERATOR_ID" --role "Owner" --scope "/subscriptions/$CONN_SUB"
run az role assignment delete --assignee "$OPERATOR_ID" --role "Owner" --scope "$TRG"
run az role assignment delete --assignee "$OPERATOR_ID" --role "User Access Administrator" --scope "/"
else echo "Skipping operator role removal (pre-existing)."; fi

echo "Done. Verify: az account management-group list --query \"[?starts_with(name,'flz')]\" ; az role assignment list --scope / --query \"[?scope=='/']\""

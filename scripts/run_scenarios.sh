#!/usr/bin/env bash
# Run the evaluation scenarios one by one and save the real tool output.
#
# For each scenario:
#   1. Rebuild the database from the 3 SQL scripts   (DESTRUCTIVE: drops exposure_lab)
#   2. Apply the scenario's SQL file                  (the one deliberate mistake)
#   3. Run:  python -m exposure_check                 (saved to results/<timestamp>/<id>.txt)
# At the end the database is rebuilt once more, back to the secure state.
#
# Usage (from anywhere, in a normal terminal):
#   bash scripts/run_scenarios.sh            # all 12 scenarios
#   bash scripts/run_scenarios.sh c1 m1 m7   # only these
#
# You will be asked for: your Ubuntu password (sudo) and the lab_admin password.
# Close any psql sessions connected to exposure_lab first, or the DROP will fail.

set -u
cd "$(dirname "$0")/.." || exit 1

ALL_IDS="c1 c2 m1 m2 m3 m4 m5 m6 m7 m8 m9 m10"
IDS="${*:-$ALL_IDS}"

# --- check every requested scenario has exactly one SQL file ---------------------------
for id in $IDS; do
  matches=$(ls scenarios/"${id}"_*.sql 2>/dev/null | wc -l)
  if [ "$matches" -ne 1 ]; then
    echo "Problem: scenario '$id' should match exactly one file scenarios/${id}_*.sql (found $matches)."
    exit 1
  fi
done
[ -x .venv/bin/python ] || { echo "Problem: .venv/bin/python not found. Create the virtual environment first."; exit 1; }

# --- say what will happen and ask before anything destructive --------------------------
echo "Scenarios to run: $IDS"
echo "Each one DROPS and recreates the database 'exposure_lab' (synthetic data only)."
echo "At the end the database is rebuilt once more in its secure state."
read -r -p "Type yes to continue: " answer
[ "$answer" = "yes" ] || { echo "Cancelled. Nothing was changed."; exit 0; }

read -r -s -p "lab_admin password: " LAB_PW
echo
export PGPASSWORD="$LAB_PW"
export EXPOSURE_ADMIN_PASSWORD="$LAB_PW"
trap 'unset PGPASSWORD EXPOSURE_ADMIN_PASSWORD LAB_PW' EXIT

sudo -v || { echo "sudo failed."; exit 1; }

STAMP=$(date +%Y%m%d_%H%M%S)
OUT="results/$STAMP"
mkdir -p "$OUT"
SUMMARY="$OUT/summary.txt"
echo "Results folder: $OUT"

PSQL_LAB=(psql -q -h localhost -U lab_admin -d exposure_lab -v ON_ERROR_STOP=1)

rebuild() {   # $1 = log file
  sudo -v || return 1
  # 01 runs as the postgres superuser. cd / so postgres can read its working directory.
  (cd / && sudo -u postgres psql -q -v ON_ERROR_STOP=1) < sql/01_reset_roles_and_db.sql >>"$1" 2>&1 || return 1
  "${PSQL_LAB[@]}" -f sql/02_schema_data.sql >>"$1" 2>&1 || return 1
  "${PSQL_LAB[@]}" -f sql/03_security.sql   >>"$1" 2>&1 || return 1
}

for id in $IDS; do
  file=$(ls scenarios/"${id}"_*.sql)
  log="$OUT/$id.setup.log"
  echo
  echo "=== $id  ($file)"

  echo "  1/3 rebuilding database..."
  rebuild "$log" || { echo "  REBUILD FAILED. See $log"; echo "$id  REBUILD_FAILED" >> "$SUMMARY"; exit 1; }

  echo "  2/3 applying scenario..."
  "${PSQL_LAB[@]}" -f "$file" >>"$log" 2>&1 || { echo "  SCENARIO SQL FAILED. See $log"; echo "$id  SQL_FAILED" >> "$SUMMARY"; exit 1; }

  echo "  3/3 running the checker..."
  .venv/bin/python -m exposure_check > "$OUT/$id.txt" 2>&1
  code=$?   # 0 = clean, 1 = violations found (normal for a mistake), 2 = errors
  total=$(grep '^Total:' "$OUT/$id.txt" | tail -n 1)
  echo "  exit code $code | $total"
  echo "$id  exit=$code  $total" >> "$SUMMARY"
done

echo
echo "Rebuilding the secure database..."
rebuild "$OUT/final_rebuild.log" && echo "Done: database is back to the secure state." \
  || echo "Final rebuild FAILED. See $OUT/final_rebuild.log (rebuild by hand with the 3 SQL scripts)."

echo
echo "Summary ($SUMMARY):"
cat "$SUMMARY"

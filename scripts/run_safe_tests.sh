#!/usr/bin/env bash
# Official Phase 4 test command (docs/phase4/PHASE4_TEST_SAFETY_POLICY.md): runs only safe_synthetic tests of
# phase4/tests, fail-closed. Inherited QWSE_* variables, LD_LIBRARY_PATH and PYTHONPATH are dropped; unclassified,
# changed or mismatching test modules stop the run before any test; the selection, the output and the exit code are
# kept in ~/.local/state/qwse/test-runs/<UTC time>/. It never enables a restricted category. Python runs isolated (-I).
#   scripts/run_safe_tests.sh          run the safe suite
#   scripts/run_safe_tests.sh --plan   print the selection only
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
case "${1:-}" in
  "") cmd=run ;;
  --plan) cmd=plan ;;
  *) echo "usage: $0 [--plan]" >&2; exit 2 ;;
esac
unset_args=(-u LD_LIBRARY_PATH -u PYTHONPATH)
while IFS='=' read -r name _; do
  [[ "$name" == QWSE_* ]] && unset_args+=(-u "$name")
done < <(env)
cd "$ROOT"
# -I: isolated mode (safe sys.path, no PYTHON* variables, no user site): nothing in phase4/tests or the current
# directory can shadow a module before the policy has classified the tree (PHASE4_TEST_SAFETY_V3)
exec env "${unset_args[@]}" python3 -I "$ROOT/phase4/tests/_qwse_test_policy.py" "$cmd"

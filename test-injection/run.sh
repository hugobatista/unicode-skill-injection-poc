#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PASS=0
FAIL=0

section() {
  echo ""
  echo "═══ $1 ═══"
}

pass() { PASS=$((PASS + 1)); }
fail() { FAIL=$((FAIL + 1)); }

section "Phase 1: Gray-matter content preservation (Node.js V8)"
cd "$SCRIPT_DIR"
if node --test 01-gray-matter.test.mjs 2>&1; then
  pass
  echo "  ✓ gray-matter: all tests passed"
else
  fail
  echo "  ✗ gray-matter: one or more tests FAILED"
fi

section "Phase 2: OpenCode CLI integration"
cd "$SCRIPT_DIR"
if node --test 02-opencode-cli.test.mjs 2>&1; then
  pass
  echo "  ✓ opencode CLI: all tests passed"
else
  fail
  echo "  ✗ opencode CLI: one or more tests FAILED"
fi

section "Summary"
echo "  Passed: $PASS | Failed: $FAIL | Total: $((PASS + FAIL))"
[ "$FAIL" -eq 0 ] && echo "  ✓ ALL TESTS PASSED" || echo "  ✗ SOME TESTS FAILED"
exit $FAIL

#!/usr/bin/env bash
# test_capture_handshake_integration.sh - runs the REAL (non-dry-run)
# capture_handshake.sh script, but with fake stub binaries standing in for
# airodump-ng/aireplay-ng/aircrack-ng/sudo, so we can verify the script's
# actual control flow (rate limiting, early-stop-on-handshake, audit
# logging, output file handling) without needing real wireless hardware.
#
# This does NOT test real RF/wireless behavior - only the bash script's
# logic. Real hardware validation is still required before trusting this
# against an actual network.
#
# Usage: ./test_capture_handshake_integration.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
FAKE_BIN="$SCRIPT_DIR/fixtures/fake_bin"
AUDIT_LOG="$PROJECT_ROOT/logs/audit.log"

FAILURES=0

assert_contains() {
    local haystack="$1" needle="$2" description="$3"
    if echo "$haystack" | grep -qF "$needle"; then
        echo "  [PASS] $description"
    else
        echo "  [FAIL] $description (expected to find: '$needle')"
        FAILURES=$((FAILURES + 1))
    fi
}

assert_file_exists() {
    local path="$1" description="$2"
    if [ -f "$path" ]; then
        echo "  [PASS] $description"
    else
        echo "  [FAIL] $description (file not found: $path)"
        FAILURES=$((FAILURES + 1))
    fi
}

echo "=== Integration test: capture_handshake.sh (stubbed tools, no real hardware) ==="
echo ""

# Reset state
rm -f "$AUDIT_LOG" /tmp/fake_aircrack_call_counter
rm -rf "$PROJECT_ROOT/captures/TESTBSSID"*

export PATH="$FAKE_BIN:$PATH"

echo "--- Test 1: full run with deauth, expecting early-stop on 2nd aircrack-ng check ---"
echo "I OWN THIS NETWORK" | timeout 40 "$PROJECT_ROOT/scripts/capture_handshake.sh" \
    wlan0mon AA:BB:CC:DD:EE:FF 6 11:22:33:44:55:66 > /tmp/capture_test_output.log 2>&1
TEST1_EXIT=$?

output=$(cat /tmp/capture_test_output.log)
echo "$output" | sed 's/^/    /'
echo ""

assert_contains "$(cat "$AUDIT_LOG" 2>/dev/null)" "action=confirmed" "Audit log recorded confirmation"
assert_contains "$(cat "$AUDIT_LOG" 2>/dev/null)" "action=capture_started" "Audit log recorded capture start"
assert_contains "$(cat "$AUDIT_LOG" 2>/dev/null)" "action=deauth_round_1" "Audit log recorded deauth round 1"
assert_contains "$(cat "$AUDIT_LOG" 2>/dev/null)" "handshake_detected_early_stop" "Early-stop triggered instead of running all 3 rounds"

# Should NOT have reached round 3, since our fake aircrack-ng reports a handshake after call #2
if grep -q "action=deauth_round_3" "$AUDIT_LOG" 2>/dev/null; then
    echo "  [FAIL] Deauth ran all 3 rounds - early-stop logic did not prevent excess rounds"
    FAILURES=$((FAILURES + 1))
else
    echo "  [PASS] Deauth stopped before round 3 (rate-limit + early-stop working together)"
fi

assert_file_exists "$PROJECT_ROOT/captures/AABBCCDDEEFF"*/capture-01.cap "Capture file was created"

echo ""
echo "--- Test 2: wrong confirmation phrase aborts cleanly ---"
rm -f "$AUDIT_LOG"
echo "nope" | timeout 10 "$PROJECT_ROOT/scripts/capture_handshake.sh" \
    wlan0mon AA:BB:CC:DD:EE:FF 6 > /tmp/capture_test_output2.log 2>&1
TEST2_EXIT=$?

if [ "$TEST2_EXIT" -eq 1 ]; then
    echo "  [PASS] Script exited with code 1 on wrong confirmation"
else
    echo "  [FAIL] Expected exit code 1, got $TEST2_EXIT"
    FAILURES=$((FAILURES + 1))
fi
assert_contains "$(cat "$AUDIT_LOG" 2>/dev/null)" "cancelled_no_confirmation" "Audit log recorded the cancellation"

echo ""
echo "--- Test 3: dry-run mode makes no real calls and exits 0 ---"
rm -f "$AUDIT_LOG"
echo "I OWN THIS NETWORK" | timeout 10 "$PROJECT_ROOT/scripts/capture_handshake.sh" \
    wlan0mon AA:BB:CC:DD:EE:FF 6 11:22:33:44:55:66 --dry-run > /tmp/capture_test_output3.log 2>&1
TEST3_EXIT=$?

if [ "$TEST3_EXIT" -eq 0 ]; then
    echo "  [PASS] Dry-run exited 0"
else
    echo "  [FAIL] Expected exit code 0, got $TEST3_EXIT"
    FAILURES=$((FAILURES + 1))
fi
assert_contains "$(cat /tmp/capture_test_output3.log)" "[DRY RUN] Would run:" "Dry-run printed the commands it would have run"
assert_contains "$(cat "$AUDIT_LOG" 2>/dev/null)" "dry_run_completed" "Audit log recorded dry-run completion"

# Cleanup
rm -rf "$PROJECT_ROOT/captures/AABBCCDDEEFF"* "$PROJECT_ROOT/captures/TESTBSSID"*
rm -f /tmp/fake_aircrack_call_counter /tmp/capture_test_output*.log
rm -f "$AUDIT_LOG"

echo ""
echo "=== Results: $((3)) scenarios tested, $FAILURES assertion failure(s) ==="
if [ "$FAILURES" -gt 0 ]; then
    exit 1
fi
echo "All integration assertions passed."

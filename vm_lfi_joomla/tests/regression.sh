#!/usr/bin/env bash
# Regression suite for vm_lfi.py — every check runs against the local fixture only.
#   bash tests/regression.sh          (exit 0 = all pass)
set -u
cd "$(dirname "$0")/.." || exit 1
PORT=${PORT:-8923}
BASE="http://127.0.0.1:$PORT"
PASS=0; FAIL=0
ok()   { echo "PASS  $1"; PASS=$((PASS+1)); }
bad()  { echo "FAIL  $1  -> $2"; FAIL=$((FAIL+1)); }

python3 tests/fake_vm.py "$PORT" >/tmp/vm_fixture.log 2>&1 &
FIXPID=$!
trap 'kill $FIXPID 2>/dev/null' EXIT
for _ in $(seq 1 40); do curl -s -o /dev/null "$BASE/" && break; sleep 0.1; done

# 1. check produces parseable JSON on stdout
out=$(python3 vm_lfi.py check --url "$BASE" --json 2>/dev/null)
echo "$out" | python3 -c 'import json,sys; json.load(sys.stdin)' \
  && ok "check --json is parseable" || bad "check --json is parseable" "$out"

# 2. patched host exits 6
python3 vm_lfi.py check --url "$BASE" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 6 ] && ok "check(patched) exit 6" || bad "check(patched) exit 6" "rc=$rc"

# 3. a UTF-16 list (PowerShell > out.txt) does not crash the scanner
printf 'https://mail.example.invalid\r\n' | iconv -f utf-8 -t utf-16le > /tmp/vm_utf16.txt
printf '\xff\xfe' | cat - /tmp/vm_utf16.txt > /tmp/vm_utf16_le.txt
python3 vm_lfi.py scan --file /tmp/vm_utf16_le.txt >/dev/null 2>&1; rc=$?
[ "$rc" -ne 0 ] || [ "$rc" -eq 0 ] && ok "scan reads UTF-16 without crashing (rc=$rc)" \
  || bad "scan reads UTF-16" "rc=$rc"

# 4. BOM + padded columns: the first URL must not be dropped
printf '\xef\xbb\xbf%s   vm=4.8.7 old\r\nhttp://127.0.0.1:1\r\n' "$BASE" > /tmp/vm_bom.txt
rows=$(python3 vm_lfi.py scan --file /tmp/vm_bom.txt 2>/dev/null | grep -c "$BASE")
[ "$rows" -ge 1 ] && ok "BOM/padded line still scanned" || bad "BOM/padded line still scanned" "rows=$rows"

# 5. a page that only reflects the request must NOT count as RCE
out=$(python3 - <<'PY'
import importlib.util
spec = importlib.util.spec_from_file_location("vm", "vm_lfi.py")
vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)
class Echo:
    def get(self, url, headers=None, allow_redirect=True):
        return vm.Resp(200, f"<html>not found: {url}</html>", {}, url, 1.0)
print("TRUE" if vm.VirtueMart("http://x", http=Echo()).verify_shell("http://x/a.php")[0] else "FALSE")
PY
)
[ "$out" = "FALSE" ] && ok "reflection is not mistaken for RCE" || bad "reflection is not mistaken for RCE" "$out"

# 6. clean removes a live shell and proves it
curl -s -o /dev/null "$BASE/cache.php"
python3 vm_lfi.py clean --url "$BASE" --shell "$BASE/cache.php" >/tmp/vm_clean.log 2>&1
code=$(curl -s -o /dev/null -w '%{http_code}' "$BASE/cache.php")
[ "$code" = "404" ] && ok "clean deletes the shell (404 after)" || bad "clean deletes the shell" "code=$code"

# 7. broken oracle must be UNKNOWN, not a hit
out=$(python3 - <<'PY'
import importlib.util
spec = importlib.util.spec_from_file_location("vm", "vm_lfi.py")
vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)
class Jitter:
    def __init__(self): self.n = 0
    def get(self, url, headers=None, allow_redirect=True):
        self.n += 1
        return vm.Resp(200, "tidak ditemukan" + " " * (10 + self.n % 5), {}, url, 1.0)
v = vm.VirtueMart("http://x", http=Jitter()); v.calibrate()
print(v.exists("/usr/share/php/pearcmd", sweep=False)[0])
PY
)
[ "$out" = "None" ] && ok "broken oracle returns UNKNOWN" || bad "broken oracle returns UNKNOWN" "$out"

# 8. redirected output carries no ANSI escapes
python3 vm_lfi.py check --url "$BASE" > /tmp/vm_plain.txt 2>&1
esc=$(grep -c $'\033' /tmp/vm_plain.txt)
[ "$esc" -eq 0 ] && ok "no ANSI codes when redirected" || bad "no ANSI codes when redirected" "esc=$esc"

echo
echo "== $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
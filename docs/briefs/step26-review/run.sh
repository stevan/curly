#!/bin/bash
# Reruns every program of this review: perl 5.42 on the erasure (written to
# a file), today's compiler without and with CURLY_TYPE_CHECK_ALL, and the
# prototype of Q1 and Q2 (prototype/build.py, a copy under build/r26/tree)
# without and with the knob. Run from anywhere; writes under build/r26/run.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../../.." && pwd)"
perl="${CURLY_PERL:-perl}"; out="$root/build/r26/run"; mkdir -p "$out"
python3 "$here/prototype/build.py" >/dev/null || exit 2
proto="$root/build/r26/tree/bin/curlyc.ts"
show() { # name stdin-text env-for-prototype
  local f="$1" in="$2" penv="$3" n; n=$(basename "${f%.pl}")
  echo "=== ${f#$here/}"
  echo "--- perl on the erasure"
  node "$root/bin/curlyc.ts" --erase "$f" > "$out/$n.erased.pl"
  printf "$in" | "$perl" "$out/$n.erased.pl" 2>&1; echo "[exit $?]"
  if node "$root/bin/curlyc.ts" -o "$out/$n.today" "$f" > "$out/$n.today.log" 2>&1; then
    echo "--- today"; printf "$in" | "$out/$n.today" 2>&1; echo "[exit $?]"
    echo "--- today, CURLY_TYPE_CHECK_ALL=1"; printf "$in" | CURLY_TYPE_CHECK_ALL=1 "$out/$n.today" 2>&1; echo "[exit $?]"
  else echo "--- today: refused"; cat "$out/$n.today.log"; fi
  if env $penv R26_SHOW=1 node "$proto" -o "$out/$n.q2" "$f" > "$out/$n.q2.log" 2>&1; then
    echo "--- prototype ($penv): $(grep '^Q2' "$out/$n.q2.log" | tr '\n' ' ')"; printf "$in" | "$out/$n.q2" 2>&1; echo "[exit $?]"
    echo "--- prototype, CURLY_TYPE_CHECK_ALL=1"; printf "$in" | CURLY_TYPE_CHECK_ALL=1 "$out/$n.q2" 2>&1; echo "[exit $?]"
  else echo "--- prototype: refused"; cat "$out/$n.q2.log"; fi
  echo
}
for f in two predicate global moved; do show "$here/f1-match/$f.pl" "" "R26_Q1=1 R26_Q2=1"; done
show "$here/f1-match/stdin.pl" 'l1\nl2\n' "R26_Q1=1 R26_Q2=1"
show "$here/f2-last-call/say-last.pl" "" "R26_Q1=1 R26_Q2=1"
show "$here/f2-last-call/say-last.pl" "" "R26_Q1=1 R26_Q2=1 R26_LOOSE=1"
show "$here/f3-loop/bool.pl" "" "R26_Q1=1 R26_Q2=1"
show "$here/f3-loop/int.pl" "" "R26_Q1=1 R26_Q2=1"

# The type review's five annotated ports under the prototype, when its
# directory is given (git worktree add --detach build/r26/evidence
# origin/claude/serene-hopper-c0d4cz; S26_EVIDENCE=build/r26/evidence/docs/briefs/step26-evidence):
# how many `returns` sites Q2's rule proves, and each port's output
# against its expected file, without and with the knob.
if [ -n "${S26_EVIDENCE:-}" ]; then
  work="$root/build/r26/s26work"
  (cd "$S26_EVIDENCE" && S26_WORK="$work" ./setup.sh >/dev/null) || exit 2
  echo "=== the five ports, Q1 and Q2 prototyped"
  for p in "util_functional grey-util" "util_functional grey-functional" "vector grey-vector" "stream grey-stream" "executor grey-executor"; do
    set -- $p; cd "$work/$1"
    R26_SHOW=1 R26_Q1=1 R26_Q2=1 node "$proto" -o build/$2 examples/$2.pl 2> build/$2.q2 || { echo "$2 refused"; continue; }
    ./build/$2 > build/$2.out 2>&1; a=$?; CURLY_TYPE_CHECK_ALL=1 ./build/$2 > build/$2.kout 2>&1; b=$?
    cmp -s build/$2.out orig/$2.expected && s=same || s=DIFFERS; cmp -s build/$2.kout orig/$2.expected && k=same || k=DIFFERS
    echo "$2: returns sites proven $(grep -c proven build/$2.q2), tested $(grep -c tested build/$2.q2); exit $a, $s; knob exit $b, $k"
  done
fi

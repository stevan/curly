#!/bin/bash
# Rebuild the evidence's workspaces: the original programs from examples/, the annotated ones by applying
# the patches, and a check.sh in each. Needs `patch`. Usage: S26_WORK=/some/dir ./setup.sh
set -e
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../../.." && pwd)"; work="${S26_WORK:-/tmp/step26-work}"
# it deletes $work first, so it will only do that to a directory this script made (marked), or an empty or missing one
if [ -e "$work" ] && [ ! -f "$work/.step26-work" ] && [ -n "$(ls -A "$work" 2>/dev/null)" ]; then
  echo "setup.sh: $work exists, is not empty and is not one this script made; name another with S26_WORK" >&2; exit 2
fi
rm -rf "$work"; mkdir -p "$work"; touch "$work/.step26-work"
mkws() { # workspace-name, then the ports in it
  ws=$work/$1; shift; mkdir -p "$ws/examples" "$ws/build" "$ws/orig"
  for n in "$@"; do
    cp "$root/examples/$n.pl" "$ws/orig/$n.pl"; cp "$root/examples/$n.expected" "$ws/orig/$n.expected"
    patch -s -o "$ws/examples/$n.pl" "$ws/orig/$n.pl" < "$here/ports/$n.patch"
  done
  cat > "$ws/check.sh" <<CHK
#!/bin/bash
# ./check.sh NAME: compile examples/NAME.pl from this directory with a relative path (so die messages carry
# the path the project's tests give), run it, and compare stdout with orig/NAME.expected
cd "\$(dirname "\$0")"; n=\$1; rm -f build/\$n
if ! out=\$(node "$root/bin/curlyc.ts" -o build/\$n examples/\$n.pl 2>&1); then echo "REFUSED:"; echo "\$out" | head -6; exit 1; fi
./build/\$n > build/\$n.out 2> build/\$n.err; rc=\$?
if diff -q build/\$n.out orig/\$n.expected >/dev/null; then echo "OK: stdout matches orig/\$n.expected (exit \$rc)"; else echo "DIFFERS (exit \$rc)"; diff build/\$n.out orig/\$n.expected | head -6; head -3 build/\$n.err; fi
CHK
  chmod +x "$ws/check.sh"
}
mkws util_functional grey-util grey-functional
mkws vector grey-vector
mkws stream grey-stream
mkws executor grey-executor
# the six small programs of the first round: the annotated copies, named NAME.pl (their headers' comments were dropped)
mkdir -p "$work/procedural"
for n in gcd binsearch stats wordfreq pqueue inventory; do patch -s -o "$work/procedural/$n.pl" "$root/examples/$n.pl" < "$here/procedural/$n.patch"; done
echo "built under $work"

#!/bin/sh
# The driver, and then 22e as measure.py does it: the program's C with the
# operators renamed to rtfast.h's twins, recompiled as the driver compiles
# it (-O0 -Wall, $CURLY_CC, the same runtime), over the driver's binary.
# FAST=0 leaves the driver's binary alone (a control).
root=/home/user/curly
here=$root/docs/briefs/step22e-review/golden
node "$root/bin/curlyc.ts" "$@" || exit $?
out=
prev=
for a in "$@"; do [ "$prev" = "-o" ] && out=$a; prev=$a; done
[ "${FAST-1}" = 1 ] || exit 0
python3 "$here/fast.py" "$out.c" || exit 2
rt=${CURLY_RT_OBJ:-$out.rt.o}
${CURLY_CC:-cc} -Wall -I"$root/docs/briefs/step22e" -I"$root/runtime" -O0 -o "$out" "$out.c" "$rt" -lm || exit 2

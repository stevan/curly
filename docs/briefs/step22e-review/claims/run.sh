#!/bin/sh
# What the text says was measured and held, against what the generator
# writes. A `while`'s, a C-style `for`'s, an `unless`'s and a `||`'s test
# is rt_is_false, which measure.py's FAST does not rename, rtfast.h has no
# twin of, and equiv.c does not enumerate. `--` and `-=` (rt_dec,
# rt_sub_from) neither. And where the generator names the tests.
cd /home/user/curly || exit 2
here=docs/briefs/step22e-review/claims
node bin/curlyc.ts -o build/r22e/claims-loops $here/loops.pl && build/r22e/claims-loops
echo "--- the C's tests and operators"
grep -no 'rt_is_[a-z]*\|rt_inc\|rt_dec\|rt_sub_from\|rt_add_to\|rt_num_[a-z]*' build/r22e/claims-loops.c | tr '\n' ' '; echo
echo "--- the same C through measure.py's fast()"
cp build/r22e/claims-loops.c build/r22e/claims-loops-fast.c
python3 docs/briefs/step22e-review/golden/fast.py build/r22e/claims-loops-fast.c
grep -no 'rt_is_[a-z_]*\|rt_inc[a-z_]*\|rt_dec[a-z_]*\|rt_sub_from[a-z_]*\|rt_add_to[a-z_]*\|rt_num_[a-z_]*' build/r22e/claims-loops-fast.c | tr '\n' ' '; echo
echo "--- measure.py's FAST, and rtfast.h's and equiv.c's mentions of the rest"
grep -n '^FAST\|^        .rt_num_eq' docs/briefs/step22e/measure.py
for n in rt_is_false rt_dec rt_sub_from rt_neg rt_num_cmp; do
    printf '%-12s rtfast.h %s, equiv.c %s\n' $n "$(grep -c "$n" docs/briefs/step22e/rtfast.h)" "$(grep -c "$n" docs/briefs/step22e/equiv.c)"
done
echo "--- where the generator names the tests: codegen.ts's lines, then names.ts's rows"
grep -n 'rt_is_true\|rt_is_false' compiler/src/codegen.ts | wc -l
grep -n 'rt_is_true\|rt_is_false' compiler/src/names.ts
echo "--- how many tests of each kind bench/'s programs' C has"
for f in bench/*.pl; do
    n=$(basename $f .pl)
    node bin/curlyc.ts -o build/r22e/claims-b-$n $f >/dev/null 2>&1 || continue
    printf '%-18s rt_is_true %4s  rt_is_false %4s  rt_dec/rt_sub_from %3s\n' $n "$(grep -c 'rt_is_true(cx' build/r22e/claims-b-$n.c)" "$(grep -c 'rt_is_false(cx' build/r22e/claims-b-$n.c)" "$(grep -c 'rt_dec(cx\|rt_sub_from(cx' build/r22e/claims-b-$n.c)"
done

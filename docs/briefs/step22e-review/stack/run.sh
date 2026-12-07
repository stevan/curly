#!/bin/sh
# The limit on recursion (D68) under 22e: a sub that recurses until the
# limit faults today and dies by SIGSEGV with the operators inline, since
# at -O0 every inlined copy keeps stack slots of its own and the C frame
# outgrows what rt_enter counts for it. Then the threshold, by statements
# of `$x = $x + k;` (gen.py), and each binary's frame for sub_f.
root=/home/user/curly
cd "$root" || exit 2
here=docs/briefs/step22e-review/stack
both=docs/briefs/step22e-review/both.sh
echo "### natural.pl"
$both $here/natural.pl 2>&1 | grep -v '^Segmentation'
for n in 10 15 45 52 200 250; do
    python3 $here/gen.py $n > build/r22e/w-gen$n.pl
    echo "### gen.py $n: $n statements"
    $both build/r22e/w-gen$n.pl 2>&1 | grep -v '^Segmentation' | paste - - -
    for b in cc cc-fast clang clang-fast; do
        printf '  sub_f frame %-11s ' "$b"
        objdump -d --no-show-raw-insn build/r22e/both/w-gen$n-$b 2>/dev/null |
            awk '/^[0-9a-f]+ <sub_f>:$/{on=1;next} on && /sub +\$0x[0-9a-f]+,%rsp/{sub(/,%rsp/,"",$NF); print $NF; exit}'
    done
done

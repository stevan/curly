#!/bin/sh
# Step 8b's evidence: the programs of T1002, with the runtime as it is and
# with prototype.patch, under gcc and clang, each as the compiler builds it
# and with step 22e's operators in place (its review's golden/fast.py), run
# under a stack of 8176 KB (what macOS gives, and all rt_run asks for).
# Each line is the program, the compiler, the runtime, the build, and how
# it ended: `1` and the fault, or 139, a SIGSEGV, with nothing said.
#
#     sh docs/briefs/step8b/stack.sh
#
# Today's runtime is the check made to fail: under clang its crashes are
# the bug. Nothing in the tree is written; the work is under build/m8b/.
root=$(cd "$(dirname "$0")/../../.." && pwd)
cd "$root" || exit 2
w=build/m8b/stack
rm -rf $w && mkdir -p $w/proto
cp -r runtime $w/proto/
(cd $w/proto && patch -s -p0 < "$root/docs/briefs/step8b/prototype.patch") || exit 2
for c in cc clang; do
    $c -O1 -w -Iruntime -c -o $w/today-$c.o runtime/rt.c || exit 2
    $c -O1 -w -I$w/proto/runtime -c -o $w/proto-$c.o $w/proto/runtime/rt.c || exit 2
done
cp docs/briefs/step22e-review/stack/natural.pl $w/natural.pl
for n in 15 52 250 2000; do python3 docs/briefs/step22e-review/stack/gen.py $n > $w/gen$n.pl; done
cp t/944-fault-one-call-too-deep.pl $w/t944.pl
for p in t944 natural gen15 gen52 gen250 gen2000; do
    node bin/curlyc.ts -o $w/$p $w/$p.pl > /dev/null || exit 2
    cp $w/$p.c $w/$p-fast.c
    python3 docs/briefs/step22e-review/golden/fast.py $w/$p-fast.c
    for c in cc clang; do
        for rt in today proto; do
            inc=runtime; [ $rt = proto ] && inc=$w/proto/runtime
            for v in "" -fast; do
                $c -O0 -w -Idocs/briefs/step22e -I$inc -o $w/x $w/$p$v.c $w/$rt-$c.o -lm || exit 2
                status=$( (ulimit -s 8176; $w/x > $w/out 2> $w/err; echo $?) 2> /dev/null )
                printf '%-8s %-6s %-6s %-6s %s %s\n' $p $c $rt "${v:-as-is}" "$status" "$(tail -1 $w/err)"
            done
        done
    done
done

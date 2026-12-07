#!/bin/sh
# both.sh FILE.pl [ARGS...]: the program as the compiler builds it today
# ("as is") and with 22e as measure.py's fast() makes it ("fast"), under
# gcc and clang (or $COMPILERS), run as t/run.sh runs a test: the knobs of
# t/knobs.sh, env -i, an 8176 KB stack. Prints each run's output and exit.
root=/home/user/curly
cd "$root" || exit 2
. ./t/knobs.sh
src=$1; shift
name=$(basename "$src" .pl)
w=build/r22e/both
mkdir -p $w
for C in ${COMPILERS:-cc clang}; do
    tag=$(echo "$C" | tr -c 'a-z0-9\n' '_')
    CURLY_CC="$C" node bin/curlyc.ts -o $w/$name-$tag "$src" || { echo "compile failed"; continue; }
    cp $w/$name-$tag.c $w/$name-$tag-fast.c
    python3 docs/briefs/step22e-review/golden/fast.py $w/$name-$tag-fast.c
    $C -Wall -Idocs/briefs/step22e -Iruntime -O0 -o $w/$name-$tag-fast $w/$name-$tag-fast.c $w/$name-$tag.rt.o -lm || exit 2
    for v in "" -fast; do
        echo "== $C ${v:-as is}"
        ( ulimit -s 8176; env -i PATH=/usr/bin:/bin CURLY_GC_STRESS=$CURLY_GC_STRESS CURLY_GC_POISON=$CURLY_GC_POISON CURLY_HEAP_CAP=$CURLY_HEAP_CAP \
            CURLY_TIME=$CURLY_TIME CURLY_TYPE_CHECK_ALL=$CURLY_TYPE_CHECK_ALL TZ=UTC $w/$name-$tag$v "$@" 2>&1 </dev/null | tail -c 600; exit 0 )
        ( ulimit -s 8176; env -i PATH=/usr/bin:/bin CURLY_GC_STRESS=$CURLY_GC_STRESS CURLY_GC_POISON=$CURLY_GC_POISON CURLY_HEAP_CAP=$CURLY_HEAP_CAP \
            CURLY_TIME=$CURLY_TIME CURLY_TYPE_CHECK_ALL=$CURLY_TYPE_CHECK_ALL TZ=UTC $w/$name-$tag$v "$@" >/dev/null 2>&1 </dev/null; echo "exit: $?" )
    done
done

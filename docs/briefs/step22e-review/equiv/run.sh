#!/bin/sh
# equiv.c as the text describes it, under gcc and clang, whole and with
# each of its two breakages: the text's 9,309 cases, 0, 166 and 197.
cd /home/user/curly || exit 2
mkdir -p build/r22e
for C in cc clang; do for B in "" -DBREAK_MOD -DBREAK_OVERFLOW; do
    $C -O0 -w $B -I runtime -I docs/briefs/step22e -o build/r22e/equiv docs/briefs/step22e/equiv.c runtime/rt.c -lm &&
        echo "$C ${B:-whole}: $(build/r22e/equiv | tail -1)"
done; done

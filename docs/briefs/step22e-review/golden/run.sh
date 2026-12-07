#!/bin/sh
# The golden suite with 22e as measure.py's fast() makes it: run-golden.sh
# is t/run.sh with the driver replaced by curlyc-fast.sh (the driver, then
# the C renamed and recompiled as the driver compiles it, -O0 -Wall, over
# its binary) and its scratch moved to build/r22e/. First made to fail on
# purpose (the sign rule of `%` taken out: rtfast.h's RTF_MOD_SIGN=0), then
# the whole suite under gcc and clang, then the tests of arithmetic under
# UBSan and ASan. About an hour and a half on four cores.
cd /home/user/curly || exit 2
g=docs/briefs/step22e-review/golden
echo "### made to fail: RTF_MOD_SIGN=0, the tests that use %"
RUNTAG=-break CURLY_CC="cc -DRTF_MOD_SIGN=0" $g/run-golden.sh $(grep -ln ' % ' t/*.pl | head -20) 2>&1 | grep -E '^FAIL|tests,'
echo "### gcc"
RUNTAG=-gcc $g/run-golden.sh 2>&1 | grep -E '^FAIL|tests,'
echo "### clang"
RUNTAG=-clang CURLY_CC=clang $g/run-golden.sh 2>&1 | grep -E '^FAIL|tests,'
echo "### clang -fsanitize=undefined,address, the tests of arithmetic"
grep -lE '[^%]%[^=]? *[0-9$(]|\+\+|--|overflow|<=>| \* ' t/*.pl | while read f; do grep -q '^# kind: refused' $f || echo $f; done > build/r22e/san-list
RUNTAG=-san CURLY_CC="clang -fsanitize=undefined,address -fno-sanitize-recover=all" $g/run-golden.sh $(cat build/r22e/san-list) 2>&1 | grep -E '^FAIL|tests,'

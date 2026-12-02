#!/bin/sh
cd "$(dirname "$0")"; rm -rf lib; mkdir lib
python3 - <<'PY'
N=1000
for i in range(N):
    nxt=f"use M{i+1};\n" if i+1<N else ""
    open(f"lib/M{i}.pm","w").write(f"use v5.42;\npackage M{i};\n{nxt}sub f() {{ return {i}; }}\n1;\n")
open("main.pl","w").write("use v5.42;\nuse M0;\nsay M0::f();\n")
PY
. /home/user/curly/t/knobs.sh
$CURLY_PERL -I lib main.pl 2>&1 | head -3; echo "perl exit $?"
node /home/user/curly/bin/curlyc.ts -I lib -o out main.pl && ./out; echo "curly exit $?"

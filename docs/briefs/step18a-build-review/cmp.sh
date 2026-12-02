#!/bin/bash
# usage: cmp.sh DIR [perl]   (DIR has main.pl and lib/); runs in DIR
d=$1; P=${2:-$CURLY_PERL}
cd "$d" || exit 9
. /home/user/curly/t/knobs.sh
INC=${INC:--I lib}
STDIN=${STDIN:-/dev/null}
$P $INC main.pl >p.out 2>p.err <$STDIN; echo "exit: $?" >>p.out
node /home/user/curly/bin/curlyc.ts $INC -o out main.pl >c.cc 2>&1; cs=$?
if [ $cs -ne 0 ]; then echo "[$d] COMPILE exit $cs: $(head -3 c.cc)"; echo "   perl: $(head -3 p.out | tr '\n' '|') err: $(head -2 p.err| tr '\n' '|')"; exit 1; fi
[ -s c.cc ] && { echo "[$d] COMPILER OUTPUT:"; head -5 c.cc; }
./out >c.out 2>c.err <$STDIN; echo "exit: $?" >>c.out
if cmp -s p.out c.out && cmp -s p.err c.err; then echo "[$d] same"; else
 if grep -q '^fault:' c.err; then echo "[$d] FAULT: $(grep '^fault:' c.err)"; else echo "[$d] DIFF"; diff p.out c.out; diff p.err c.err; fi; fi

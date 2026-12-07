#!/bin/bash
# go.sh TAG: every probe under perl and under the compiler as the tree is, binaries named NAME.TAG
C=/tmp/claude-0/s/894065001491/scratchpad/cyc
cd $C
for f in *.pl; do
  n=${f%.pl}
  d=$(mktemp -d ./p.XXXX)
  p=$(cd $d && bash -c "ulimit -n 256; /opt/perl-5.42/bin/perl ../$f 2>&1" | sed 's/ at \.\..*line/ at line/' | tr '\n' ' ')
  (cd /home/user/curly && node bin/curlyc.ts -o $C/$n.$1 $C/$f 2>&1 | head -2)
  e=$(mktemp -d ./c.XXXX)
  c=$(cd $e && bash -c "ulimit -n 256; CURLY_GC_STRESS=1 CURLY_GC_POISON=1 ../$n.$1 2>&1" | sed 's/ at \/.*line/ at line/' | tr '\n' ' ')
  [ "$p" = "$c" ] && s=same || s=DIFF
  printf '%-5s %-30s perl: %-10s curly: %s\n' "$s" "$n" "$p" "$c"
done

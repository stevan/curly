#!/bin/bash
# run.sh PROBE.pl...: each under perl 5.42 and under the prototype (stress 1 and 0), in fresh directories.
# Lines: SAME (all three agree), HELD (perl says size 0 and the prototype faults -s: agreement), LOUD (the prototype faults where perl answers), WRONG (no fault and a different answer).
ROOT=/home/user/curly
W=${W:-/tmp/claude-0/s/894065001491/scratchpad/rev}
CC=${CURLYC:-$ROOT/build/proto21d/bin/curlyc.ts}
mkdir -p $W
for f in "$@"; do
  f=$(realpath $f); n=$(basename $f .pl)
  d=$(mktemp -d $W/p.XXXXXX)
  PERL=/opt/perl-5.42/bin/perl; grep -q '^role ' $f && PERL=/opt/perl-5.42-roles/bin/perl
  p=$(cd $d && bash -c "ulimit -n 256; $PERL $f 2>&1; echo \"exit \$?\"; [ -e f ] && echo \"file [\$(cat f)]\"" | sed 's/ at \/[^ ]* line/ at line/' | tr '\n' ' ')
  if ! (cd $ROOT && node $CC -o $W/$n.bin $f 2>$W/$n.err); then
    printf '%-7s %-28s perl: %s\n        refused: %s\n' REFUSED "$n" "$p" "$(head -1 $W/$n.err)"; continue
  fi
  out=""; verdict=SAME
  for s in 1 0; do
    e=$(mktemp -d $W/c.XXXXXX)
    c=$(cd $e && bash -c "ulimit -n 256; CURLY_GC_STRESS=$s CURLY_GC_POISON=${POISON:-1} $W/$n.bin 2>&1; echo \"exit \$?\"; [ -e f ] && echo \"file [\$(cat f)]\"" | sed 's/ at \/[^ ]* line/ at line/' | tr '\n' ' ')
    if [ "$p" != "$c" ]; then
      case "$p|$c" in
        *"size 0"*"|fault: the size of a file the program has open for writing"*) [ $verdict = SAME ] && verdict=HELD;;
        *"|"*fault:*) [ $verdict != WRONG ] && verdict=LOUD;;
        *) verdict=WRONG;; esac
    fi
    out="$out
        stress=$s: $c"
  done
  printf '%-7s %-28s perl: %s%s\n' $verdict "$n" "$p" "$out"
done

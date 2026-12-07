#!/bin/sh
# measure.py's fast() is a rename over the C's text, and it renames inside
# a string literal too: the evidence's transform, not 22e as the generator
# would write it, but it is what the measurement and this review ran.
cd /home/user/curly || exit 2
COMPILERS=cc docs/briefs/step22e-review/both.sh docs/briefs/step22e-review/transform/literal.pl
grep -h 'rt_str s1 ' build/r22e/both/literal-cc.c build/r22e/both/literal-cc-fast.c

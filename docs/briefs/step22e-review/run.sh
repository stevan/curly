#!/bin/sh
# Every run of this review, in order; OUTPUT.txt is what it printed.
# golden/run.sh is long (about an hour and a half); SKIP_GOLDEN=1 leaves it out.
d=/home/user/curly/docs/briefs/step22e-review
for s in stack claims transform equiv; do echo "######## $s"; $d/$s/run.sh 2>&1; done
[ -n "$SKIP_GOLDEN" ] || { echo "######## golden"; $d/golden/run.sh 2>&1; }

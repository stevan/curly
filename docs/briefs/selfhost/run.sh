#!/bin/sh
# Holds the port, trans.pl, and trans-classes.pl, the same with its records
# as classes, to compiler/src/trans.ts: every tr and y the
# lexer finds in t/, examples/ and the census's probes, and N generated
# (N each way, default 6000), through the TypeScript, through trans.pl
# under perl, and through trans.pl compiled by curlyc; the three outputs
# diffed, and each timed. Run from the repository's root:
#
#     sh docs/briefs/selfhost/run.sh [N]
#
# Writes under build/selfhost/. Exits 1 if any two outputs differ.
set -e
D=docs/briefs/selfhost
W=build/selfhost
N=${1:-6000}
PERL=${CURLY_PERL:-perl}
mkdir -p $W
node $D/cases.ts "$N" > $W/cases.txt
CLEAN=1 node $D/cases.ts "$N" 2> /dev/null > $W/clean.txt
sort -u $W/cases.txt $W/clean.txt > $W/all.txt
echo "$(wc -l < $W/all.txt) distinct cases"
node bin/curlyc.ts -o $W/trans $D/trans.pl
node bin/curlyc.ts -o $W/trans-classes $D/trans-classes.pl
ms() { s=$(date +%s%N); "$@" < $W/all.txt > $W/out; e=$(date +%s%N); echo $(( (e - s) / 1000000 )); }
t=$(ms node $D/dump.ts); mv $W/out $W/ts.out; echo "TypeScript under Node: $t ms"
t=$(ms "$PERL" $D/trans.pl); mv $W/out $W/perl.out; echo "the port under perl: $t ms"
t=$(ms $W/trans); mv $W/out $W/native.out; echo "the port compiled by curlyc: $t ms"
t=$(ms "$PERL" $D/trans-classes.pl); mv $W/out $W/classes-perl.out; echo "the port with classes, under perl: $t ms"
t=$(ms $W/trans-classes); mv $W/out $W/classes-native.out; echo "the port with classes, compiled: $t ms"
echo "$(grep -c '^ok' $W/ts.out) tables, $(grep -c '^refused' $W/ts.out) refusals"
bad=0
for w in perl native classes-perl classes-native; do
    n=$(diff $W/ts.out $W/$w.out | grep -c '^<' || true)
    echo "TypeScript against $w: $n differ"
    [ "$n" = 0 ] || bad=1
done
exit $bad

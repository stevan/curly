#!/bin/sh
cd "$(dirname "$0")"
. /home/user/curly/t/knobs.sh
$CURLY_PERL_ROLES -I lib main.pl; echo "perl exit $?"
node /home/user/curly/bin/curlyc.ts -I lib -o out main.pl && ./out; echo "curly exit $?"

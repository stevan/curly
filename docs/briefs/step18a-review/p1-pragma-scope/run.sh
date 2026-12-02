cd "$(dirname "$0")"; for m in m1 m2 m3; do echo "== $m"; $CURLY_PERL -I lib $m.pl 2>&1 | head -4; done

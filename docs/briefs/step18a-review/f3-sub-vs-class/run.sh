cd "$(dirname "$0")"
for m in main main2 main3; do echo "== $m"; $CURLY_PERL -I lib $m.pl; echo "exit $?"; done

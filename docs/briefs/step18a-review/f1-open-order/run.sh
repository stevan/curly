cd "$(dirname "$0")"
for m in main main2 main3 main4; do echo "== $m"; $CURLY_PERL -I lib $m.pl | od -c | head -5; echo "exit $?"; done

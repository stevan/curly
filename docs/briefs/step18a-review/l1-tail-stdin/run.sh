cd "$(dirname "$0")"
printf 'a\nb\n' | $CURLY_PERL -I lib main.pl; echo "exit $?"
printf 'x\nb\n' | $CURLY_PERL -I lib main.pl; echo "exit $?"
$CURLY_PERL -I lib main2.pl; echo "exit $?"

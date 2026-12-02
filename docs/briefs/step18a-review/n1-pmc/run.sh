cd "$(dirname "$0")"
$CURLY_PERL -I lib main.pl; echo "exit $?"
echo "== a directory called Menu.pm in the first -I, the file in the second"
$CURLY_PERL -I lib2 -I lib main.pl; echo "exit $?"

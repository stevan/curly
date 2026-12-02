cd "$(dirname "$0")"
$CURLY_PERL -I lib main.pl; echo "exit $?"; od -c data2.txt

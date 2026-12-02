cd "$(dirname "$0")"
$CURLY_PERL_ROLES -I lib main.pl; echo "exit $?"

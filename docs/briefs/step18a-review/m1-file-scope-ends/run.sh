cd "$(dirname "$0")"
rm -f made.txt; echo "== two files"; $CURLY_PERL -I lib main.pl; echo "exit $?"
rm -f made.txt; echo "== the same statements in one file"; $CURLY_PERL single.pl; echo "exit $?"

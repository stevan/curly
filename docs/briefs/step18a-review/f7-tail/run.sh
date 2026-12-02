cd "$(dirname "$0")"
for m in Out Obj Nl Empty Caught Warny; do echo "== $m"; $CURLY_PERL -I lib m$m.pl; echo "exit $?"; done

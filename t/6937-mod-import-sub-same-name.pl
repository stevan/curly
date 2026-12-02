# kind: refused
# inc: t/6937-mod-import-sub-same-name.lib
# T881: perl warns "Subroutine ok redefined", calls this sub for ok(...) in this file, and makes no main::ok.
use v5.42;
use Test qw(ok);
sub ok ($a, $b) {
    say "mine";
    return;
}
ok(1, "which");

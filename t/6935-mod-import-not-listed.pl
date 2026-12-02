# kind: refused
# inc: t/6935-mod-import-not-listed.lib
# perl dies as it runs: Undefined subroutine &main::is called.
use v5.42;
use Test qw(ok);
ok(1, "one");
is(1, 1, "two");

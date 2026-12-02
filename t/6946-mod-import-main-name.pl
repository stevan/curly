# kind: refused
# inc: t/6946-mod-import-main-name.lib
# perl dies as it runs: Undefined subroutine &main::ok called; nothing is made in the using package.
use v5.42;
use Test qw(ok);
main::ok(1, "x");

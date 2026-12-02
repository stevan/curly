# inc: t/6925-mod-import-module-uses.lib
# D350: a module imports from another and exports its own; the count is the one Test, whoever calls.
use v5.42;
use Check qw(check);
use Test qw(ok);
ok(1, "main first");
check(4);
ok(1, "main again");

# inc: t/6930-mod-import-two-modules.lib
# D350: two modules with a sub of one name, one imported and the other called by its whole name.
use v5.42;
use Test qw(ok);
use Other;
ok(1, "Test's");
say Other::ok(2);

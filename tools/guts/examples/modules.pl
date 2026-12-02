use v5.42;
use Util;
use Test qw(ok);
ok(Util::twice(2) == 4, "twice");
say "calls: ", Util::calls();

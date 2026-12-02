# kind: refused
# inc: t/6938-mod-import-two-of-a-name.lib
# perl takes the later import, silently.
use v5.42;
use Test qw(ok);
use Other qw(ok);
say ok(1);

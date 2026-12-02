# kind: refused
# inc: t/6934-mod-import-no-such-sub.lib
# The referee dies as perl compiles the line: "nope" is not exported by Test.
use v5.42;
use Test 'ok', 'nope';

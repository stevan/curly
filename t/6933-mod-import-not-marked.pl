# kind: refused
# inc: t/6933-mod-import-not-marked.lib
# The referee dies as perl compiles the line: "hidden" is not exported by Test.
use v5.42;
use Test qw(ok hidden);

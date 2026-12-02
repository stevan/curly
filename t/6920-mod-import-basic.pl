# inc: t/6920-mod-import-basic.lib
# D350: a sub marked :export, listed on the use, called by its bare name; the whole name still names it, and one not marked.
use v5.42;
use Test qw(ok is);
ok(1, "one");
is("a", "a", "two");
is("a", "b", "three");
Test::ok(1, "by its whole name");
say Test::hidden(3);
my $r = ok(0, "the value of a call");
say $r ? "true" : "false";

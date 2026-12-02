# inc: t/6790-mod-closures.lib
# Closures made as a module loads, over its own variable; a reference to a module's sub; its sort and map blocks.
use v5.42;
use Fn;
my @fs = Fn::makers();
say $_->() for @fs;
say $_->() for @fs;
my $r = Fn::ref_of();
say $r->(3);
say $r == \&Fn::twice ? "the same sub" : "another";
say join ",", Fn::sorted(3, 1, 2);
say join ",", map { Fn::twice($_) } 1 .. 3;

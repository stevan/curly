# inc: t/6705-mod-lexicals.lib
# T853: a my at a file's top level is the file's.
use v5.42;
use A;
use B;
my $x = "main";
say $x, " ", A::show(), " ", B::show();
A::set("a2");
say $x, " ", A::show(), " ", B::show();

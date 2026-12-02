# kind: refused
# inc: t/6741-mod-unseen-subref.lib
# perl takes it: B was loaded by A.
use v5.42;
use A;
my $r = \&B::g;

# kind: refused
# inc: t/6745-mod-unseen-isa.lib
# perl answers it.
use v5.42;
use experimental 'class';
use A;
my $x = 1;
say $x isa Base ? 1 : 0;

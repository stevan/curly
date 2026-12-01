# kind: refused
# the roles perl does not compile it, as for isa.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
my $o = C->new;
my $x = 2 < $o does R;

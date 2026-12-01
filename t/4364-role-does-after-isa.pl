# kind: refused
# the roles perl does not compile it.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
my $o = C->new;
my $x = $o isa C does R;

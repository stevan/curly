use v5.42;
use experimental "class";
# A parent's ADJUST, and a method it calls, read a child's typed reader.
sub note($s) { say $s; return 5 }
class A { field $q = main::note("A field"); method n() returns Int { return 1 } method hello() { my Int $k = $self->n; say "k $k"; } ADJUST { say "A adjust"; my Int $j = $self->n; $self->hello } }
class B :isa(A) { field Int $n :reader = main::note("B field"); ADJUST { say "B adjust" } }
my $o = B->new; say $o->n;

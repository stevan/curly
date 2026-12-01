# kind: refused
# perl prints 1 (T838-object): every object of perl's class isa OBJECT.
use v5.42;
use experimental 'class';
class A { }
my $x = A->new;
say $x isa OBJECT ? 1 : 0;

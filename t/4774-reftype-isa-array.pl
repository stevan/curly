# kind: refused
# perl prints 0 here, and 1 for any blessed array (T838): isa of a reftype's name is no question of class.
use v5.42;
use experimental 'class';
class A { }
my $x = A->new;
say $x isa ARRAY ? 1 : 0;

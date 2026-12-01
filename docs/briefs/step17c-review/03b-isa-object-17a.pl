use v5.42;
use experimental 'class';

# 17a, as built today: a class named OBJECT, and `isa` of it.
class OBJECT { }
class A { }
my $x = A->new;
say $x isa OBJECT ? "yes" : "no";

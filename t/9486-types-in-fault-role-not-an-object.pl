# kind: fault
# What is no object does no role: a type's fault, in a type's words (D378).
use v5.42;
use experimental "class";
role Named { }
class Rock :does(Named) { }
my Named @n = (Rock->new);
my $s = "x";
say scalar(@n);
push @n, $s;
say "after";

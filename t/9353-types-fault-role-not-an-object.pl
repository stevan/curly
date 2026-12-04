# kind: fault
# What is no object does no role: a type's fault, in a type's words.
use v5.42;
use experimental "class";
role Named { }
my $s = "x";
say "before";
my Named $x = $s;
say "after";

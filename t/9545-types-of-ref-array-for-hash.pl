# kind: refused
# An array is no hash.
use v5.42;
my Int @a;
my HashRef[Int] $h = \@a;

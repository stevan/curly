# kind: refused
# A typed array's reference is an ArrayRef, and no HashRef.
use v5.42;
my Int @a;
my HashRef $h = \@a;

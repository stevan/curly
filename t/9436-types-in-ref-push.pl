# kind: refused
# A plain value pushed where it cannot go (D379).
use v5.42;
my Int @a;
push @a, 1, "x";

# kind: refused
# A type is of a variable: a slurpy parameter with no name has none (D374).
use v5.42;
sub f(Int @) { return 1; }

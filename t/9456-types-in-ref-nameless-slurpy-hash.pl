# kind: refused
# A type is of a variable: a slurpy hash with no name has none (D374).
use v5.42;
sub f(Str %) { return 1; }

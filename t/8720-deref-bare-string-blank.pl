# kind: fault
# perl dies: Not a SCALAR reference; the blank ends the variable in a string (T795, D328).
use v5.42;
my $r = [1, 2];
say "$$r [1]";

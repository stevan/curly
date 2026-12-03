# kind: refused
# perl splits $_, which is undef there, with a warning.
use v5.42;
my @w = split /,/;

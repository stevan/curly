# perl: 2 4, map EXPR, LIST (D330).
use v5.42;
my @r = map $_ * 2, 1, 2;
say "@r";

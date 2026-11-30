# perl: 2, grep EXPR, LIST (D328).
use v5.42;
my @r = grep $_ > 1, 1, 2;
say "@r";

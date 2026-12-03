# kind: refused
# perl's count takes a group a quantifier gave back for one that holds something: 2 for a list of 1 (T912).
use v5.42;
my $n = split /(\d)?\d/, "x1";

# kind: fault
# $n /= 1 is $n = $n / 1, a Num (T950).
use v5.42;
my Int $q = 6;
say $q;
$q /= 2;
say "after";

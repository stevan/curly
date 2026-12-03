# kind: fault
# $n += e with e Any is a Num at most (T950).
use v5.42;
my Int $n = 1;
my $half = 0.5;
$n += 1;
say $n;
$n += $half;
say "after";

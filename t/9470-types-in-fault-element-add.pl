# kind: fault
# $a[0] += e stores what the sum is (D374, T950).
use v5.42;
my Int @a = (1);
my $half = 0.5;
$a[0] += 1;
say "@a";
$a[0] += $half;
say "after";

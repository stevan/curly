# bench/arith.pl with its variables typed (step 26's measurement,
# measure.py): the same work, and perl, given the erasure, prints the same.
use v5.42;

my Int $n = 0 + (shift(@ARGV) // 1000);
my Int $s = 0;
my Int $x = 1;
for my $i (1 .. $n) {
    $x = ($x * 48271 + $i) % 2147483647;
    $s += $x % 7 if $x > 1000;
}
say $s;

# bench/calls.pl with its subs and variables typed (step 26's measurement,
# measure.py): the same work, and perl, given the erasure, prints the same.
use v5.42;

sub fib (Int $n) returns Int { return $n < 2 ? $n : fib($n - 1) + fib($n - 2); }
sub mix (Int $x, Int $y) returns Int { return ($x * 31 + $y) % 1000003; }

my Int $n = 0 + (shift(@ARGV) // 10);
my Int $t = 0;
for my $i (1 .. $n) {
    $t = mix($t, fib(15) + $i);
}
say $t;

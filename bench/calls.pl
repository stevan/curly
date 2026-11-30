# bench: micro
# sizes: 400 800 1600
# Sub calls: a recursive fib(15) (1,973 calls), the size times over,
# and a pair of small subs with signatures between.
use v5.42;

sub fib ($n) { return $n < 2 ? $n : fib($n - 1) + fib($n - 2); }
sub mix ($x, $y) { return ($x * 31 + $y) % 1000003; }

my $n = 0 + (shift(@ARGV) // 10);
my $t = 0;
for my $i (1 .. $n) {
    $t = mix($t, fib(15) + $i);
}
say $t;

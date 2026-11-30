# bench: micro
# sizes: 1000000 2000000 4000000
# Floating-point arithmetic: the midpoint rule for the integral of
# 4 / (1 + x*x) over [0, 1], and the alternating series for pi.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my $h = 1.0 / $n;
my $sum = 0.0;
for my $i (0 .. $n - 1) {
    my $x = ($i + 0.5) * $h;
    $sum += 4.0 / (1.0 + $x * $x);
}
printf "%.10f\n", $sum * $h;
my ($pi, $sign) = (0.0, 1.0);
for my $k (0 .. $n - 1) {
    $pi += $sign / (2 * $k + 1);
    $sign = -$sign;
}
printf "%.10f\n", 4 * $pi;

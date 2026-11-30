# bench: micro
# sizes: 2000000 4000000 8000000
# Integer arithmetic in a counted loop: add, multiply, modulus and a
# comparison, every value an Int that stays well inside 64 bits.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my ($s, $x) = (0, 1);
for my $i (1 .. $n) {
    $x = ($x * 48271 + $i) % 2147483647;
    $s += $x % 7 if $x > 1000;
}
say $s;

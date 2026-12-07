# D410: a whole result below 10^15 is an Int, where an Int is wanted.
use v5.42;
my Int $n = floor(2.5);
my Int $m = ceil(2.5);
say $n + $m;
my @a = (10, 20, 30, 40);
say 1 << floor(2.5);
say $a[ceil(1.2)];
say "x" x floor(3.9);
say join(",", 1 .. ceil(2.1));
say floor(7.5) % 4;
say substr("abcdef", floor(1.5), ceil(1.5));
say floor(2.5) | 1;
my Int $neg = floor(-2.5);
say $neg;

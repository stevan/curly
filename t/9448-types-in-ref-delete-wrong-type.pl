# kind: refused
# What delete gives is an element too (D376).
use v5.42;
my Int %h = (a => 1);
my Bool $b1 = delete $h{a};

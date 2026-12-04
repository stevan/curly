# kind: fault
# int gives a Num past the Ints (T947).
use v5.42;
my Num $big = 1e20;
say "before";
my Int $n = int($big);
say "after";

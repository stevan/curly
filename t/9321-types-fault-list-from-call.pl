# kind: fault
# What a call gives a list assignment is known as it runs (T943).
use v5.42;
sub pair() { return (1, "two"); }
my (Int $a1, Int $b1) = pair();
say "after";

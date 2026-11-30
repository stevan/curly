# kind: fault
# perl prints rest: %$r after a value is the modulus by the address (T797, D328, D112).
use v5.42;
my $r = [1];
my $n = 5;
say $n %$r ? "rest" : "none";

# kind: fault
# D410, D48: undef; perl warns and says 0.
use v5.42;
my $u;
say floor($u);

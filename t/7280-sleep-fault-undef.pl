# kind: fault
# D409, D48: undef; perl warns and does not sleep.
use v5.42;
my $u;
sleep($u);

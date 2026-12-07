# kind: fault
# D403, D48: undef for a name; perl warns and gives 0.
use v5.42;
my $u;
say unlink($u);

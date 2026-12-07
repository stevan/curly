# kind: fault
# D407, D48: undef for a time; perl warns and takes 0.
use v5.42;
my $u;
say scalar(gmtime($u));

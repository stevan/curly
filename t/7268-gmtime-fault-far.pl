# kind: fault
# D407, T985: a Num far beyond; perl warns, gmtime(1e+30) too large, and gives undef.
use v5.42;
my $s = gmtime(1e30);
say defined($s) ? $s : "undef";

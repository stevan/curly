# kind: fault
# D404, D271: the variable holds a string; perl makes a handle named for it, or dies under strict refs.
use v5.42;
my $d = "x";
opendir($d, ".") or die "no dir\n";

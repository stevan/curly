# kind: fault
# D404: readdir of a string; perl dies under strict refs.
use v5.42;
my $d = "x";
my $n = readdir($d);

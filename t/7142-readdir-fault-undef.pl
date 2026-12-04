# kind: fault
# D404: readdir of undef; perl dies, Can't use an undefined value as a symbol reference.
use v5.42;
my $d;
my $n = readdir($d);

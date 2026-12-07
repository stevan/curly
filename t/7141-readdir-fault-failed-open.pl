# kind: fault
# D404: readdir of a handle whose opendir failed, the program not having looked; perl warns and gives nothing.
use v5.42;
my $d;
opendir($d, "nope");
my @n = readdir($d);
say scalar(@n);

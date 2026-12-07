# kind: fault
# D404, D277: a print to a directory's handle; perl warns, print() on unopened filehandle.
use v5.42;
opendir(my $d, ".") or die "no dir\n";
print $d "x";

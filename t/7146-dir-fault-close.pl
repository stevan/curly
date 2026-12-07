# kind: fault
# D404, D277: close of a directory's handle; perl gives false, in silence, and the directory stays open.
use v5.42;
opendir(my $d, ".") or die "no dir\n";
close($d);
say "closed";

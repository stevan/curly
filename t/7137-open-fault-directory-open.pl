# kind: fault
# D404, T984: open of a handle whose directory is open; perl dies, Cannot open $d as a filehandle: it is already open as a dirhandle.
use v5.42;
opendir(my $d, ".") or die "no dir\n";
open($d, ">", "a") or die "no\n";

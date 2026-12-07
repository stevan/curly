# kind: fault
# D404, T984: opendir of a handle whose file is open; perl dies, Cannot open $f as a dirhandle: it is already open as a filehandle.
use v5.42;
open(my $f, ">", "a") or die "no\n";
say "open";
opendir($f, ".") or die "no dir\n";

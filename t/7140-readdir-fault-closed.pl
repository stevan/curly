# kind: fault
# D404: readdir after closedir; perl warns, readdir() attempted on invalid dirhandle $d, and gives nothing.
use v5.42;
opendir(my $d, ".") or die "no dir\n";
closedir($d);
say "closed";
my @n = readdir($d);
say scalar(@n);

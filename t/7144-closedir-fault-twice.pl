# kind: fault
# D404: closedir of a handle with no directory open; perl warns and gives undef, errno 9.
use v5.42;
opendir(my $d, ".") or die "no dir\n";
say closedir($d);
my $again = closedir($d);

# kind: refused
# perl tests it with defined.
use v5.42;
opendir(my $d, ".") or die "no\n";
my $n;
my $k = 0;
$k++ while $n = readdir($d);

# kind: refused
# perl reads a name.
use v5.42;
opendir(my $d, ".") or die "no\n";
my $n = readdir $d;

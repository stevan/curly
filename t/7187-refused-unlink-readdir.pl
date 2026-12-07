# kind: refused
# perl removes every name the directory has left.
use v5.42;
opendir(my $d, ".") or die "no\n";
say unlink(readdir($d));

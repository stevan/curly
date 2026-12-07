# kind: refused
# perl closes the directory, and adds 1 to what closedir gave.
use v5.42;
opendir(my $d, ".") or die "no\n";
my $x = closedir $d + 1;

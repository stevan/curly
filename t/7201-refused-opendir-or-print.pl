# kind: refused
# perl opens the directory, and prints nothing.
use v5.42;
opendir(my $d, ".") or print "no\n";

# kind: refused
# perl takes * 2 for its argument, a glob.
use v5.42;
my $s = gmtime * 2;

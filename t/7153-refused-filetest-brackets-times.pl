# kind: refused
# perl asks the size of a file called 0.
use v5.42;
my $n = "a";
my $kb = -s ($n) * 2;

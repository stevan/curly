# kind: refused
# perl asks the size of a file called 1: -s(($n) + 1) (T976).
use v5.42;
my $n = "a";
say -s($n) + 1;

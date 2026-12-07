# kind: refused
# perl tests one file twice, and says 1 for a file that is there (T976).
use v5.42;
my $n = "a";
say -f -e $n;

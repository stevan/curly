# kind: refused
# perl warns: Useless use of split in void context (T921).
use v5.42;
my $s = "a,b";
split /,/, $s;

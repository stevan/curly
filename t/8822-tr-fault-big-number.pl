# kind: fault
# D36: a whole float from 10^15 prints two ways in perl, by what it was used as; perl counts "1e+15" here.
use v5.42;
my $x = 1e15;
my $n = ($x =~ tr/1//);
say $n;

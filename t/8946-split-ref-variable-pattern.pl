# kind: refused
# perl takes the variable's value for a pattern made as the program runs.
use v5.42;
my $s = "a,b";
my $sep = ",";
my @f = split $sep, $s;

# kind: fault
# T908: a limit that is a string of digits, which perl takes for the number.
use v5.42;
my $l = "2";
my @f = split /,/, "a,b,c", $l;
say scalar(@f);

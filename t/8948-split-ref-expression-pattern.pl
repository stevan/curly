# kind: refused
# perl takes the concatenation's value for a pattern, and splits $s on a comma.
use v5.42;
my $s = "a,b";
for ("q,r") {
    my @f = split "," . "", $s;
}

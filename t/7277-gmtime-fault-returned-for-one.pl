# kind: fault
# D407, D18: a sub gives a gmtime back to a caller that wants one value; perl gives its string there.
use v5.42;
sub parts($t) {
    return gmtime($t);
}
my @p = parts(0);
say scalar(@p);
my $s = parts(0);
say $s;

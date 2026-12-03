# kind: fault
# T912, D359: a sub gives back a split whose pattern captures to a caller that wants one value; perl's count may not be its list's.
use v5.42;
sub fields ($s) {
    return split /(,)/, $s;
}
my @l = fields("a,b");
say scalar(@l);
my $n = fields("a,b");
say $n;

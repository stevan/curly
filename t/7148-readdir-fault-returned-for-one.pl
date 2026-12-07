# kind: fault
# D404, D18: a sub gives a readdir back to a caller that wants one value; perl reads one name there.
use v5.42;
sub names($d) {
    opendir(my $dh, $d) or die "no $d\n";
    return readdir($dh);
}
my @all = names(".");
say scalar(@all) >= 2 ? "list" : "short";
my $one = names(".");
say $one;

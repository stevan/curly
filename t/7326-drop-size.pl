# kind: fault
# D413, D402: -s of a file a sub wrote and did not close. perl: 5.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("f");
    return 1;
}
w();
say "written";
my $n = -s "f";
say "size $n";

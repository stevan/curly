# kind: fault
# D413, D402: and -z. perl: not empty.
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
say -z "f" ? "empty" : "not empty";

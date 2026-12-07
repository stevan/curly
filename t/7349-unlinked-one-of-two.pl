# kind: fault
# D413: a file unlinked is forgotten, and no other.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w($n) {
    my $fh = mk($n);
    return 1;
}
w("f");
w("g");
say unlink("f");
open(my $r, "<", "g") or die "no\n";

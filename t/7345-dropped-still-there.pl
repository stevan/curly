# D413: -e, -f and -d do not turn on what is written, and a file whose handle was dropped is unlinked and renamed as any is.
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
say -e "f" ? "e" : "none";
say -f "f" ? "f" : "none";
say -d "f" ? "d" : "no d";
say unlink("f");
say -e "f" ? "e" : "gone";
say rename("g", "h");
say -e "h" ? "e" : "gone";

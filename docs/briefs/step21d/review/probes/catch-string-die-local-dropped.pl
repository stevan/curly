use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub thrower() { my $fh = mk("f"); die "x\n"; }
sub w() {
    try { thrower(); } catch ($e) {
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();

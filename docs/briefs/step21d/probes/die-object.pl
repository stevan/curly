use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    try {
        die { fh => mk("f") };
    } catch ($e) {
        my $k = 1;
    }
    return 1;
}
w();
my $n = -s "f";
say "size $n";

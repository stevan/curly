use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @a = (mk("f"));
    for my $x (@a) {
        my $k = 1;
    }
    return 1;
}
w();
my $n = -s "f";
say "size $n";

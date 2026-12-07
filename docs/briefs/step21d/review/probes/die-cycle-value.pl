use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    try {
        my $h = { fh => mk("f") };
        $h->{self} = $h;
        die $h;
    } catch ($e) {
        my $k = 1;
    }
    return 1;
}
w();
my $n = -s "f";
say "size $n";

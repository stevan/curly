use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    for my $i (1 .. 3) {
        my $h = { fh => mk("f") };
        if ($i == 1) { return 1; }
    }
    return 2;
}
w();
my $n = -s "f";
say "size $n";

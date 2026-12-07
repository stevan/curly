use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    my $outer = sub () { if (0) { my $in = sub () { return $h; }; } return 1; };
    $h->{o} = $outer;
    return 1;
}
w();
my $n = -s "f";
say "size $n";

use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("f");
    my $x = $fh;
    my $y = \$x;
    $x = [$y, $fh];
    return 1;
}
w();
my $n = -s "f";
say "size $n";

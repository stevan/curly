use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { };
    my $fh = mk("f");
    my $one = sub () { return $h; };
    my $two = sub () { return $fh; };
    $h->{one} = $one;
    return 1;
}
w();
my $n = -s "f";
say "size $n";

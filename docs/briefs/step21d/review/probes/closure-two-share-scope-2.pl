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
    my $two = sub () { return $fh; };
    my $one = sub () { return $h; };
    $h->{one} = $one;
    return $two;
}
my $t = w();
$t = undef;
my $n = -s "f";
say "size $n";

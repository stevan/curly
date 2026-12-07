use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $x;
    my $f;
    $f = sub ($v) { my $k = $f; $x = $v; return 1; };
    $f->(mk("f"));
    return 1;
}
w();
my $n = -s "f";
say "size $n";

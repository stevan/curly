use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("f");
    my $fact;
    $fact = sub ($n) { return $n < 2 ? 1 : $n * $fact->($n - 1); };
    my $r = $fact->(3);
    my $hold = sub () { return [$fh, $fact]; };
    return $r;
}
w();
my $n = -s "f";
say "size $n";

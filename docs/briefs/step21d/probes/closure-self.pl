use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("f");
    my $f;
    $f = sub () { my $g = $f; return $fh; };
    return 1;
}
w();
my $n = -s "f";
say "size $n";

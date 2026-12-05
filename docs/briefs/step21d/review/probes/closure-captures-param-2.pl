use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w($fh) {
    my $f;
    $f = sub () { my $k = $f; return $fh; };
    return 1;
}
w(mk("f"));
my $n = -s "f";
say "size $n";

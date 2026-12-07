use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub inner() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    die "oops\n";
}
sub w() {
    try { inner(); } catch ($e) { my $k = 1; }
    return 1;
}
w();
my $n = -s "f";
say "size $n";

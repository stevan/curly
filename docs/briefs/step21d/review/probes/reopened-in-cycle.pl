use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("g");
    my $h = { fh => $fh };
    $h->{self} = $h;
    open($fh, ">", "f") or die "no\n";
    print $fh "hello";
    return 1;
}
w();
my $n = -s "g";
say "g $n";
my $n = -s "f";
say "size $n";

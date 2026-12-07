# kind: fault
# T990: a hash that holds itself and the handle. perl: size 0.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();
my $n = -s "f";
say "size $n";

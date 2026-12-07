use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return $h->{fh};
}
my $fh = w();
for my $i (1 .. 4) { my $big = "x" x 1000000; }
$fh = undef;
my $n = -s "f";
say "size $n";

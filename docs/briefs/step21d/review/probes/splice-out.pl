use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @l = (1, { fh => mk("f") }, 3);
    my $c = { l => \@l };
    $c->{self} = $c;
    splice(@l, 1, 1);
    return 1;
}
w();
my $n = -s "f";
say "size $n";

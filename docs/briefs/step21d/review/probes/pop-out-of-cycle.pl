use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @l = (mk("f"));
    push(@l, \@l);
    pop(@l);
    pop(@l);
    return 1;
}
w();
my $n = -s "f";
say "size $n";

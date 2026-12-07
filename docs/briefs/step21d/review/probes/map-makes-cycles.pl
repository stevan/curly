use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @l = map { my $h = { fh => $_ == 2 ? mk("f") : undef }; $h->{self} = $h; 1 } (1, 2, 3);
    return scalar(@l);
}
w();
my $n = -s "f";
say "size $n";

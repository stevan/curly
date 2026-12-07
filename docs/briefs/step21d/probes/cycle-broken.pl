use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    delete $h->{self};
    return 1;
}
w();
my $n = -s "f";
say "size $n";

use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $leaf = { fh => mk("f") };
    my $c = { leaf => $leaf };
    $c->{self} = $c;
    return 1;
}
w();
my $n = -s "f";
say "size $n";

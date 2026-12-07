use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
for my $i (1 .. 2) {
    my $fh = mk("f");
}
my $n = -s "f";
say "size $n";

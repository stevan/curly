use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @a = ([1, mk("f")], [2, 0]);
    my @s = sort { $a->[0] <=> $b->[0] } @a;
    return 1;
}
w();
my $n = -s "f";
say "size $n";

use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub take($h) {
    return 1;
}
take(mk("f"));
my $n = -s "f";
say "size $n";

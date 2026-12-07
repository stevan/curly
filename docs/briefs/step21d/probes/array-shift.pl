use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my @a = (mk("f"));
shift @a;
my $n = -s "f";
say "size $n";

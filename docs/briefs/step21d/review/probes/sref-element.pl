use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @a = (mk("f"));
    my $r = \$a[0];
    my $c = { r => $r };
    $c->{self} = $c;
    @a = ();
    return 1;
}
w();
my $n = -s "f";
say "size $n";

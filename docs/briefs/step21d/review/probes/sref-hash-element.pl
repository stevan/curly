use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my %h = (fh => mk("f"));
    my $r = \$h{fh};
    my $c = { r => $r };
    $c->{self} = $c;
    delete $h{fh};
    return 1;
}
w();
my $n = -s "f";
say "size $n";

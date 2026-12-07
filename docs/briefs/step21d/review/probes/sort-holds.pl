use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @l = sort { $a->{k} <=> $b->{k} } ({ k => 2, fh => mk("f") }, { k => 1 });
    @l = ();
    return 1;
}
w();
my $n = -s "f";
say "size $n";

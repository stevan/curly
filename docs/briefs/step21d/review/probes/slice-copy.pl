use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my %h = (fh => mk("f"), k => 1);
    my @v = @h{"fh", "k"};
    my $c = { v => \@v };
    $c->{self} = $c;
    @v = ();
    return 1;
}
w();
my $n = -s "f";
say "size $n";

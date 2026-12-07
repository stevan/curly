use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
use feature "current_sub";
sub w() {
    my $fh = mk("f");
    my $fact = sub ($n) { my $k = $fh; return $n < 2 ? 1 : $n * __SUB__->($n - 1); };
    return $fact->(3);
}
w();
my $n = -s "f";
say "size $n";

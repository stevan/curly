use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $v = do { my $fh = mk("f"); 3; };
my $n = -s "f";
say "size $n";

use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $k = 1 if (my $fh = mk("f"));
my $n = -s "f";
say "size $n";

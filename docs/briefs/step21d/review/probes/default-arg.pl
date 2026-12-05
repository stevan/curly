use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub d($x = mk("f")) { return 1; }
d();
my $n = -s "f";
say "size $n";

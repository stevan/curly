use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub keep($x) { state $k = $x; return 1; }
keep(mk("f"));
my $n = -s "f";
say "size $n";

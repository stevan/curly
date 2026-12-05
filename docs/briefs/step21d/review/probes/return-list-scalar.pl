use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub two() { return (mk("f"), 2); }
my ($p, $q) = two();
$p = undef;
my $n = -s "f";
say "size $n";

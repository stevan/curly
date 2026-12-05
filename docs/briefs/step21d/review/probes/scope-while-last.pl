use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $one = 1;
while ($one) { my $fh = mk("f"); last if $one; }
my $n = -s "f";
say "size $n";

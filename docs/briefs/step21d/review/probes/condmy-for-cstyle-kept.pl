use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $go = 1;
for (my $x = mk("f"); $go; $go = 0) { my $k = 1; }
my $n = -s "f";
say "size $n";

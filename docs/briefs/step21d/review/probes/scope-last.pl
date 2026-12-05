use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
for my $i (1 .. 1) { my $fh = mk("f"); last; }
my $n = -s "f";
say "size $n";

use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
for (my $x = mk("f"); defined($x); $x = undef) { my $k = 1; }
my $n = -s "f";
say "size $n";

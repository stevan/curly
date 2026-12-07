use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $s = join(",", map { ref($_) } (mk("f"), [1]));
my $n = -s "f";
say "size $n";

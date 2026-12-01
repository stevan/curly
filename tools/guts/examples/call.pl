use v5.42;
sub add ($p, $q) {
    return $p + $q;
}
my $x = 10;
my $y = add($x, 2) * 3;
say $y;

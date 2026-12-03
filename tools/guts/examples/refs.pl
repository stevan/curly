use v5.42;
sub mk () {
    my $x  = 10;            # a cell from the start: something below takes \$x
    my $sr = \$x;
    my $c  = sub { $x + 1 };
    my @a  = (1, 2);
    my $r  = \@a;
    $$sr = 41;
    return $c->() . " " . scalar(@$r);
}
say mk();

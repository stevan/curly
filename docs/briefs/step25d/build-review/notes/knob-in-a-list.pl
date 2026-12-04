# Run under a copy of the build with a rule broken (generators/broken.py m4,
# where A || B true says what A says): the real build refuses this program.
# Each line of f reads $m, wrongly narrowed, where the knob does not look.
use v5.42;
sub take(Int $x) returns Int { return $x; }
sub plain($x) { return defined $x ? "def" : "undef"; }
sub f(Maybe[Int] $m, $c) {
    my Int @ints = (1);
    if (defined $m || $c) {
        say plain($m);
        my $r = [$m]; say plain($r->[0]);
        @ints = ($m); say plain($ints[0]);
        push @ints, $m; say plain($ints[1]);
        my ($p, $q) = ($m, 1); say plain($p);
        say plain(take($m));
    }
    return 0;
}
f(undef, 1);

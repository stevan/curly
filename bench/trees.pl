# bench: macro
# sizes: 500 1000 2000
# Binary trees, the collector's test: the size in short-lived trees of
# array references, of depths 4 to 10 in turn, each built and walked,
# beside one long-lived tree of depth 14.
use v5.42;

sub make ($d) {
    return $d == 0 ? [] : [make($d - 1), make($d - 1)];
}
sub check ($t) {
    return 1 unless $t->@*;
    return 1 + check($t->[0]) + check($t->[1]);
}

my $n = 0 + (shift(@ARGV) // 10);
my $long = make(14);
my @sums = (0) x 11;
for my $i (1 .. $n) {
    my $d = 4 + $i % 7;
    $sums[$d] += check(make($d));
}
say "depth $_: $sums[$_]" for 4 .. 10;
say "long-lived tree of depth 14: ", check($long);

# bench: macro
# sizes: 100 200 400
# The game of life on a 64 by 64 torus, from a pseudo-random start, for
# the size in generations: arrays of arrays, indexing and counting.
use v5.42;

my $gens = 0 + (shift(@ARGV) // 5);
my $N = 64;
my $x = 12345;
my @grid;
for my $r (0 .. $N - 1) {
    for my $c (0 .. $N - 1) {
        $x = ($x * 1103515245 + 12345) % 2147483648;
        $grid[$r][$c] = int($x / 65536) % 3 == 0 ? 1 : 0;
    }
}
for my $g (1 .. $gens) {
    my @next;
    for my $r (0 .. $N - 1) {
        my ($up, $row, $down) = ($grid[($r - 1) % $N], $grid[$r], $grid[($r + 1) % $N]);
        for my $c (0 .. $N - 1) {
            my ($l, $rt) = (($c - 1) % $N, ($c + 1) % $N);
            my $k = $up->[$l] + $up->[$c] + $up->[$rt] + $row->[$l] + $row->[$rt]
                  + $down->[$l] + $down->[$c] + $down->[$rt];
            $next[$r][$c] = ($k == 3 || ($k == 2 && $row->[$c])) ? 1 : 0;
        }
    }
    @grid = @next;
}
my $alive = 0;
for my $row (@grid) {
    $alive += $_ for $row->@*;
}
say "after $gens generations: $alive alive";
say join "", map { $_ ? "#" : "." } $grid[0]->@*;

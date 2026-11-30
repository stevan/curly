# D330: @$_ and $$_[0], in a map, a grep and a sort.
use v5.42;
my @rows = ([3, "c"], [1, "a"], [2, "b"]);
say join " ", map { "$$_[0]$$_[1]" } sort { $$a[0] <=> $$b[0] } @rows;
say join ",", map { scalar @$_ } [1], [1, 2], [];
my $long = grep { @$_ > 1 } map { [1 .. $_] } 1 .. 3;
say $long;
my $grid = [[1, 2], [3, 4]];
say $$grid[1][0];
say "$$grid[1][0] $$grid[0]->[1]";
for my $row (@$grid) {
    say join "", @$row;
}

# kind: fault
# A store through an element that makes a container stores a reference there (T956, D374).
use v5.42;
my ArrayRef @rows = ([1]);
$rows[1][0] = 5;
say scalar(@rows);
my Int @grid;
$grid[0][1] = 1;
say "after";

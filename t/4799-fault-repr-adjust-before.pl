# kind: fault
# The count is found before any ADJUST runs: the referee dies before the ADJUST too.
use v5.42;
use experimental 'class';
class Box :repr(SCALAR) { ADJUST { say "adjust" } }
say "before";
Box->new(1, 2);

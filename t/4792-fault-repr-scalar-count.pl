# kind: fault
# The referee dies: a SCALAR's new takes one value (D340).
use v5.42;
use experimental 'class';
class Box :repr(SCALAR) { }
say "before";
Box->new(1, 2);

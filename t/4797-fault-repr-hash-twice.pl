# kind: fault
# The referee dies; perl's hash assignment keeps the last value in silence (T833).
use v5.42;
use experimental 'class';
class Record :repr(HASH) { }
say "before";
Record->new(a => 1, b => 2, a => 3);

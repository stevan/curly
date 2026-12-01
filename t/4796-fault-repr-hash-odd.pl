# kind: fault
# The referee dies; perl's hash assignment warns and takes the last key's value as undef (T833).
use v5.42;
use experimental 'class';
class Record :repr(HASH) { }
say "before";
Record->new(a => 1, "b");

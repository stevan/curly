# kind: fault
# A hash assigned a list: each value (D374).
use v5.42;
my @pairs = (a => 1, b => [2]);
say "before";
my Str %h = @pairs;
say "after";

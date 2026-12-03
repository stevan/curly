# kind: fault
# An element that is not there is undef.
use v5.42;
my %h = (k => 1);
my Int $n = $h{k};
say $n;
my Int $m = $h{zz};
say "after";

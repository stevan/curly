# kind: fault
# A key that is not there (D376).
use v5.42;
my Str %h = (k => "v");
my Str $v = $h{k};
say $v;
my Str $w = $h{zz};
say "after";

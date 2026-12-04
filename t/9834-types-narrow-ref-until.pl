# kind: refused
# until narrows by its test false (D394).
use v5.42;
my Maybe[Int] $m;
until (defined $m) { my Int $n = $m; }

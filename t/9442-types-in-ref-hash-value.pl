# kind: refused
# A plain value stored in a hash where it cannot go (D379).
use v5.42;
my Int %h;
$h{k} = "v";

# kind: fault
# A hash's value stored (D374).
use v5.42;
my Int %h;
my $v = "s";
$h{a} = 1;
say $h{a};
$h{k} = $v;
say "after";

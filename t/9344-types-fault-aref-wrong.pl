# kind: fault
# One reference is not another.
use v5.42;
sub pass($o) { return $o; }
my ArrayRef $one = pass([1]);
say scalar(@$one);
my ArrayRef $two = pass({});
say "after";

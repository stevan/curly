# kind: refused
# A reference to a typed array passed where another type is wanted (D373, D379).
use v5.42;
sub total(ArrayRef[Int] $xs) { return 1; }
my Str @strs;
say total(\@strs);

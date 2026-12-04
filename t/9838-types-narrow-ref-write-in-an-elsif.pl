# kind: refused
# A write in an elsif's test ends what the tests before it said (T970).
use v5.42;
my Maybe[Int] $m = 3;
if (!defined $m) { say "none"; } elsif (defined($m = undef)) { say "set"; } else { my Int $n = $m; }

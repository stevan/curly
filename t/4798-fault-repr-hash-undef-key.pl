# kind: fault
# The referee dies; perl warns and makes the key the empty string (T839).
use v5.42;
use experimental 'class';
class Record :repr(HASH) { }
say "before";
my $k;
Record->new($k, 1);

# kind: fault
# An array is no hash.
use v5.42;
sub pass($x) { return $x; }
my Int @a;
say "before";
my HashRef[Int] $r = pass(\@a);
say "after";

# kind: fault
# A string is no CodeRef.
use v5.42;
sub pass($o) { return $o; }
my CodeRef $c = pass(sub { 3 });
say $c->();
my CodeRef $d = pass("f");
say "after";

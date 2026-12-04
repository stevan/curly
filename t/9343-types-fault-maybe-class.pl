# kind: fault
# A Maybe of a class holds undef, and nothing else that is no object of it.
use v5.42;
use experimental "class";
class A { }
sub pass($o) { return $o; }
my Maybe[A] $a1 = pass(undef);
say defined($a1) ? "a" : "undef";
my Maybe[A] $a2 = pass("A");
say "after";

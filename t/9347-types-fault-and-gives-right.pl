# kind: fault
# && gives one operand or the other, not a Bool (T953).
use v5.42;
my Bool $t = true;
my Bool $f = false;
my Bool $r = $f && 5;
say $r ? "t" : "f";
my Bool $q = $t && 5;
say "after";

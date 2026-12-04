# kind: fault
# A store to the scalar through an undef variable makes a reference in it (T956).
use v5.42;
my Maybe[Str] $m;
say "before";
$$m = 5;
say "after";

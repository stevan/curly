# kind: fault
# split gives strings (D379).
use v5.42;
say "before";
my Int @n = split /,/, "1,2,3";
say "after";

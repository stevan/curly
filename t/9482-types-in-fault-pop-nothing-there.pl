# kind: fault
# pop of nothing is undef (D376).
use v5.42;
my Int @a = (1);
my Int $p = pop @a;
say $p;
my Int $z = pop @a;
say "after";

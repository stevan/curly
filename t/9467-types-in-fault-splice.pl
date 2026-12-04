# kind: fault
# What splice puts in (D374).
use v5.42;
my Int @a = (1, 2, 3);
my @x = ("s");
splice(@a, 1, 1, 8);
say "@a";
splice(@a, 0, 0, @x);
say "after";

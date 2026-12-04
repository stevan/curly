# kind: fault
# unshift (D374).
use v5.42;
my Int @a = (1);
my @more = ("z");
say "before";
unshift @a, @more;
say "after";

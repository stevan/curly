# kind: fault
# An array last in a list assignment (D374).
use v5.42;
my ($first, Int @rest) = (1, 2, 3);
say "$first @rest";
my ($head, Int @tail) = (1, 2, "x");
say "after";

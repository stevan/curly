# kind: fault
# A whole list assigned: each value (D374).
use v5.42;
my @from = (1, 2, "three");
say "before";
my Int @a = @from;
say "after";

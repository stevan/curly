# kind: fault
# An element stored (D374).
use v5.42;
my Int @a = (1);
my $v = 2.5;
$a[0] = 2;
say "@a";
$a[1] = $v;
say "after";

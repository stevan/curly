# kind: fault
# A hole is undef, and no Int (D375, D376).
use v5.42;
my Int @a;
$a[2] = 5;
say scalar(@a);
for my Int $n (@a) {
    say $n;
}

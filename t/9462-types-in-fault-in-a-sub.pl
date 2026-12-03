# kind: fault
# A sub handed the reference is held too, at its own line (D374).
use v5.42;
sub add($list, $v) {
    push @$list, $v;
    return scalar(@$list);
}
my Num @n = (1.5);
say add(\@n, 2);
say add(\@n, "three");

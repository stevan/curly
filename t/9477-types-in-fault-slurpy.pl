# kind: fault
# A typed slurpy parameter is stamped and then filled; the fault names the call's line (D380).
use v5.42;
sub total(Int @rest) {
    return scalar(@rest);
}
my @m = (1, "x");
say total(1, 2);
say total(@m);

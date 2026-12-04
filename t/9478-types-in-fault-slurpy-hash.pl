# kind: fault
# A typed slurpy hash (D380).
use v5.42;
sub labels(Str %of) {
    return join ",", sort keys %of;
}
say labels(a => 1);
say labels(a => [1]);

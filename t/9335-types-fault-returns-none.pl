# kind: fault
# A sub with returns gives one value, and not none (T951).
use v5.42;
sub none() { return; }
sub one() returns Int {
    return none();
}
say "before";
my @r = one();
say "after";

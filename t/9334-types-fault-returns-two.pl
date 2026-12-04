# kind: fault
# A sub with returns gives one value, wherever it is called (T943).
use v5.42;
sub pair() { return (1, 2); }
sub one() returns Int {
    return pair();
}
say "before";
my @r = one();
say "after";

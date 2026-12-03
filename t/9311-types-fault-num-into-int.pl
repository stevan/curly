# kind: fault
# / gives a Num, whatever its value: tested, and a Num is no Int (D367, T947).
use v5.42;
say "before";
my Int $n = 10 / 2;
say "after $n";

# kind: fault
# D409: a time below zero; perl warns, sleep() with negative argument, and gives 0.
use v5.42;
say "before";
say sleep(-1);

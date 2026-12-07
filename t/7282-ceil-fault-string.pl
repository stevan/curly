# kind: fault
# D410, D40: a string that is no number; perl warns and says 0.
use v5.42;
say ceil("abc");

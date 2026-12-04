# kind: fault
# D403: a mode that is not whole; perl cuts it.
use v5.42;
say mkdir("d", 448.5);

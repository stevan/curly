# kind: fault
# D403: a mode that is a string; perl takes "0755" for 755, which is 01363.
use v5.42;
say mkdir("d", "0755");

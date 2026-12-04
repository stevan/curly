# kind: fault
# D403: a mode below zero; perl sets every bit.
use v5.42;
say mkdir("d", -1);

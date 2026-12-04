# kind: fault
# D410, T989: a whole result from 10^15 below 2^53 is a float, to perl, which prints 1e+15; the language has one way to print it and faults.
use v5.42;
say floor(999999999999999.5);
say floor(1e15) + 0;
say floor(1e15);

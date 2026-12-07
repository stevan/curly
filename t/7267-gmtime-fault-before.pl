# kind: fault
# D407: the last second before the year 0; perl says Fri Dec 31 23:59:59 -1.
use v5.42;
my @p = gmtime(-62167219201);
say "@p";

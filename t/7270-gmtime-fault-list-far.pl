# kind: fault
# D407: where a list is wanted too; perl warns and gives no values.
use v5.42;
my @p = gmtime(-1e30);
say scalar(@p);

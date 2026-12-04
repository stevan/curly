# kind: fault
# D407: the first second of the year 10000; perl says Sat Jan  1 00:00:00 10000.
use v5.42;
say scalar(gmtime(253402300799));
say scalar(gmtime(253402300800));

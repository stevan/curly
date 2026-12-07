# kind: fault
# D408: the same bounds, on the time and not on the zone's year; perl says a date in the year 10000.
use v5.42;
say scalar(localtime(253402300799));
say scalar(localtime(253402300800));

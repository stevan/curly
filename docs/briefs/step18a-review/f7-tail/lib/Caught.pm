use v5.42;
try { die "inner\n"; } catch ($e) { print "caught $e"; die "again: $e"; }

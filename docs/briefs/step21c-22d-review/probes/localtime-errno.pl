use v5.42;
# run with TZ='EST5EDT,M3.2.0,M11.1.0' (the proposal's own form for a test of another zone)
my @t = localtime(0);
say "hour $t[2]";
die "stop\n";

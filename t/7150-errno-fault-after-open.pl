# kind: fault
# D405, D273: $! after an open that worked, whatever failed before it; perl gives Inappropriate ioctl for device.
use v5.42;
rmdir("nope");
open(my $f, ">", "a") or die "no\n";
my $why = "$!";
say $why;

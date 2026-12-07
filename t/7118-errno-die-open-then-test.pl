# kind: warns
# D405, D272: an open that works leaves ENOTTY, and a test that works after it leaves that: 25.
use v5.42;
open(my $f, ">", "a") or die "open\n";
close($f);
say -s "a";
say unlink("a");
die "stopped\n";

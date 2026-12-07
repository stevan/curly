# kind: warns
# D405, D272: and which a mkdir over a directory left: 17.
use v5.42;
mkdir("d") or die "first\n";
mkdir("d");
die "stopped\n";

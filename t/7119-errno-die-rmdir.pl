# kind: warns
# D405: the die of rmdir(...) or die, with its reason's number: 2.
use v5.42;
rmdir("nope") or die "cannot rmdir\n";

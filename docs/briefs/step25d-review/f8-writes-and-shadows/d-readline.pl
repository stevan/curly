use v5.42;
my Maybe[Str] $m = "x"; if (defined $m) { $m = <STDIN>; say defined($m) ? "still" : "gone"; }

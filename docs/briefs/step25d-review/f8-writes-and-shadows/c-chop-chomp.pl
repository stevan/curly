use v5.42;
my Maybe[Str] $m = "a"; if (defined $m) { chop($m); chomp($m); say defined($m) ? "still [$m]" : "gone"; }

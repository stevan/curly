use v5.42;
my Maybe[Int] $m = 3; if (!defined $m) { say "undef"; } elsif (defined($m = undef)) { say "no"; } else { say defined($m) ? "still" : "gone"; }

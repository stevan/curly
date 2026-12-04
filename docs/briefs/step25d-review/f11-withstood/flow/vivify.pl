use v5.42;
my Maybe[ArrayRef] $m = [1]; if ($m) { $m->[0] = 2; push @$m, 3; say defined($m) ? "still" : "gone"; }

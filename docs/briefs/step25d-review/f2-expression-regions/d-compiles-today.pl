use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { $m = undef; } $m = 3; my $r = defined($m) ? ($m = undef) : 0; $m = 3; my $q = defined($m) && !defined($m = undef); say "ok";

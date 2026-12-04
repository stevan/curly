use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my @r = map { my $was = defined($m) ? "still" : "gone"; $m = undef; $was } (1, 2); say "@r"; }

use v5.42;
my @a = (1, 2, 3); my $r = \@a; push @$r, "four"; say "@a";

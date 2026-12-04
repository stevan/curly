use v5.42;
my @a = (1, 2); pop @a; pop @a; my $z = pop @a; say defined($z) ? "defined" : "undef"; my $s = shift @a; say defined($s) ? "defined" : "undef";

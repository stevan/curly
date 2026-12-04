use v5.42;
my Int $n = 3; my $s = "abc"; $s =~ s/b/$n = "str"/e; say defined($n) ? "n=$n" : "undef";

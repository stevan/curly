use v5.42;
my Int $n = 35; my $c = ($n =~ tr/5/x/); say defined($n) ? "n=$n" : "undef";

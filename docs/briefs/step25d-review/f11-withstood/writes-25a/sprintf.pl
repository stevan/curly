use v5.42;
my Int $n = 3; my $l = "x"; ($l, $n) = split(/,/, "a,b"); say defined($n) ? "n=$n" : "undef";

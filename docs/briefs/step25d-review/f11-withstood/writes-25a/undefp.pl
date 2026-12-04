use v5.42;
my Int $n = 3; undef($n); say defined($n) ? "n=$n" : "undef";

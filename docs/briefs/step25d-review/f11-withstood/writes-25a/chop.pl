use v5.42;
my Int $n = 12; chop($n); say defined($n) ? "n=$n" : "undef"; say $n + 1;

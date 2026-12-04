use v5.42;
my Int $n = 3; ($n = 5) =~ tr/5/x/; say defined($n) ? "n=$n" : "undef";

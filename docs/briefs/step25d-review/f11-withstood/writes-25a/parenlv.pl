use v5.42;
my Int $n = 3; ($n) = ("str"); say defined($n) ? "n=$n" : "undef";

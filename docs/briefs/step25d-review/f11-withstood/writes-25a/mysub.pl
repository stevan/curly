use v5.42;
(my Int $n = 5) =~ s/5/x/; say defined($n) ? "n=$n" : "undef";

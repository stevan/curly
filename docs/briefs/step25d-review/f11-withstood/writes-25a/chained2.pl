use v5.42;
my Int $n = 3; my Str $z = "a"; $n = $z = "str"; say defined($n) ? "n=$n" : "undef";

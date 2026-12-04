use v5.42;
my Int $n = 3; my @s = map { $n = "str"; $_ } (2, 1); say defined($n) ? "n=$n" : "undef";

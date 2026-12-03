use v5.42;
my @a = ("3", 1, 2.5); for my Int $n (sort { $a <=> $b } @a) { say $n }

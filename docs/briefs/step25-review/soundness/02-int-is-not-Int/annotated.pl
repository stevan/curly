use v5.42;
my Num $big = 1e20;
my Int $n = int($big);
say $n;
my Int $m = int(-9223372036854775808.0);
say $m;
my Int $ok = int(10 / 2);
say $ok;

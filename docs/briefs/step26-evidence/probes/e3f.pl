use v5.42;
my Maybe[Int] $cache = 3;
sub bump { $cache = 5 }
bump();
my Int $v = $cache;
say $v;

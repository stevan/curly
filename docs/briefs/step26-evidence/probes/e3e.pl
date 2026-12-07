use v5.42;
my Maybe[Int] $cache = 3;
sub bump { $cache = 5 }
sub show { my Int $v = $cache; say $v }
bump();
show();

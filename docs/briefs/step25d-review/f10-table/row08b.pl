use v5.42;
my Maybe[Int] $m = 0; my Int $k = defined $m ? $m : 7; say "$k";

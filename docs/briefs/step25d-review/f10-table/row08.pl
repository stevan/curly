use v5.42;
my Maybe[Int] $m = 0; my Int $n = $m ? $m : 7; my Int $k = defined $m ? $m : 7; say "$n $k";

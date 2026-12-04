use v5.42;
use experimental "class";
role Named { method name() { return "n" } } class K { } my Maybe[K] $k; say $k does Named ? "y" : "n"; my Maybe[Int] $i = 3; say $i isa K ? "y" : "n";

use v5.42;
use experimental "class"; my Int $n = 3; class K { field $x = ($n = "str"); } K->new; say defined($n) ? "n=$n" : "undef";

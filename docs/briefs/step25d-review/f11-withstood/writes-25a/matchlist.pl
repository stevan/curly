use v5.42;
my Maybe[Int] $n = 3; ($n) = ("abc" =~ /(z)?b/); say defined($n) ? "n=$n" : "undef";

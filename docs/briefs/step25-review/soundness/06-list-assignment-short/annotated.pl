use v5.42;
my (Int $p, Int $q) = (1);
say defined($q) ? "q is defined" : "q is undef";
my Int $x = 1;
my Int $y = 2;
($x, $y) = (7);
say defined($y) ? "y is defined" : "y is undef";
($x) = ();
say defined($x) ? "x is defined" : "x is undef";

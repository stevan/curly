use v5.42;
my Int $n = 3; sub f($p = ($n = "str")) { return 1 } f(); say defined($n) ? "n=$n" : "undef";

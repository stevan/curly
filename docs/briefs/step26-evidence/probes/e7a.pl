use v5.42;
sub odd(Int $n) returns Bool { return $n % 2 }
say odd(3) ? "odd" : "even";

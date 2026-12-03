use v5.42;
first();
my Int $n = 5;
say peek();
sub peek() returns Int { return $n; }
sub first() { my Int $m = peek(); say defined $m ? "defined" : "undef"; }

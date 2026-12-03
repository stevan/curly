use v5.42;
first();
my     $n = 5;
say peek();
sub peek()             { return $n; }
sub first() { my     $m = peek(); say defined $m ? "defined" : "undef"; }

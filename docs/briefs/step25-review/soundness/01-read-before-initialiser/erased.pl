use v5.42;
my     $first = peek();
my     $n = 5;
sub peek()             { return $n; }
say defined($first) ? "first is defined" : "first is undef";
say defined(peek()) ? "now defined" : "now undef";

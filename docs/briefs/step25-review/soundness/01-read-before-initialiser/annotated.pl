use v5.42;
my Int $first = peek();
my Int $n = 5;
sub peek() returns Int { return $n; }
say defined($first) ? "first is defined" : "first is undef";
say defined(peek()) ? "now defined" : "now undef";

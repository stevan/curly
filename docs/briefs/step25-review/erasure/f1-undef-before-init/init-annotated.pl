use v5.42;
my Int $n = init();
say $n;
sub peek() returns Int { return $n; }
sub init() returns Int { my Int $m = peek(); say defined $m ? "defined" : "undef"; return 5; }

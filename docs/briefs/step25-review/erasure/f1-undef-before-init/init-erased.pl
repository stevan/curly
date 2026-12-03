use v5.42;
my     $n = init();
say $n;
sub peek()             { return $n; }
sub init()             { my     $m = peek(); say defined $m ? "defined" : "undef"; return 5; }

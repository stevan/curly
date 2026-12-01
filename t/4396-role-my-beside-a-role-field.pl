# kind: refused
# the roles perl runs it: the my hides the role's field (37).
use v5.42;
use experimental 'class';
role R { field $x = 1; method m($y) { my $x = $y; return $x; } }

use v5.42;
use experimental "class";
class Point { sub max { 3 } } sub f($a, $b = $a --> Point->max) { "$a [$b]" } say f(5); say f(2);

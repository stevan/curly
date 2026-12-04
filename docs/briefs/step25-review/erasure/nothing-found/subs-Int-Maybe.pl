use v5.42;
use experimental "class";
sub Int($x) { int($x) } sub Maybe($x) { $x } say Int(3.5); say Maybe(2);

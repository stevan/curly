use v5.42;
use experimental "class";
sub returns($x) { $x + 1 } say returns(3); my %h = (returns => 1, Int => 2); say $h{returns} + $h{Int};

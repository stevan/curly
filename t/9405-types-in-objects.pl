# A class's and a role's name as an element's type: an object of it, of a class below it, or that does it (D378).
use v5.42;
use experimental "class";
role Named {
    method name { return "a " . ref($self); }
}
class Shape :does(Named) {
    method area { return 0; }
}
class Square :isa(Shape) {
    field $side :param;
    method area { return $side * $side; }
}
class Rock :does(Named) {
}
my Shape @shapes = (Shape->new, Square->new(side => 2));
push @shapes, Square->new(side => 3);
my Named %by_name = (rock => Rock->new);
$by_name{square} = $shapes[1];
say join " ", map { $_->area } @shapes;
say join ", ", map { $by_name{$_}->name } sort keys %by_name;
my Shape $first = $shapes[0];
for my Shape $s (@shapes) {
    say $s->name;
}
say $first->area;

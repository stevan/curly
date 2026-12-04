# A class's and a role's name in a reference's type: the stamp is the class or the role, and what is stored may be of a class below it (D377, D378).
use v5.42;
use experimental "class";
role Named {
    method name;
}
class Shape :does(Named) {
    method name() { return "shape"; }
    method area() { return 0; }
}
class Square :isa(Shape) {
    field Int $side :param;
    method name() { return "square"; }
    method area() { return $side * $side; }
}
sub areas(ArrayRef[Shape] $shapes) returns Int {
    my Int $t = 0;
    $t += $_->area for @$shapes;
    return $t;
}
sub names(HashRef[Named] $of) returns Str {
    return join ",", map { $_ . "=" . $of->{$_}->name } sort keys %$of;
}
my Shape @shapes = (Shape->new, Square->new(side => 2));
push @shapes, Square->new(side => 3);
say areas(\@shapes), " ", areas([Square->new(side => 4)]);
my Named %who = (a => Shape->new);
$who{b} = Square->new(side => 1);
say names(\%who), " ", names({ z => Square->new(side => 1) });

use v5.42;
use experimental "class";
# D384: no type here was written, and nothing is refused.
class Shape { method area() { return 1 } method twin() { return __CLASS__->new } method me() { return $self } sub make($class) { return $class->new } }
class Square :isa(Shape) { method side() { return 3 } }
class Circle :isa(Shape) { method side() { return 4 } }
class Mid :isa(Square) { }
my $c = 1; my $d = 0; my $u;
say +($c ? Square->new : Shape->new)->side;
say +($c ? Square->new : Circle->new)->side;
say +($c ? Mid->new : $c ? Circle->new : Square->new)->side;
say +($u // Square->new)->side;
say +(Square->new // Shape->new)->side;
say +($c && Square->new)->side;
say +(Square->new || Circle->new)->side;
say +($c ? Square->new : undef)->side;
say Shape->new->side if $d;
say Shape->make->side if $d;
say Shape->new->twin->side if $d;
say Shape->new->me->side if $d;
say +($c ? Shape->new : undef)->side if $d;
say +(Shape->new // Shape->new)->side if $d;
say "end";

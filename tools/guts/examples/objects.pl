use v5.42;
use experimental 'class';
role Counter {
    field $count :param = 0;
    method bump { ++$count }
}
class Shape {
    field $name :param :reader;
    field @tags;
    method describe { "shape " . $name }
}
class Square :isa(Shape) :does(Counter) {
    field $side :param = 1;
    method area { $side * $side }
    method describe { "square " . $self->name }
}
my $sq = Square->new(name => "sq", side => 3);
$sq->bump;
say $sq->area, " ", $sq->describe, " ", ($sq does Counter ? 1 : 0);

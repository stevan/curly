# A parent's class method makes an object of the class it was called on
# (D323): the shape of grey-static's Tensor, whose ones, zeros and
# initialize are inherited by Vector and Matrix.
use v5.42;
use experimental 'class';

class Grid {
    field $shape :param :reader;
    field $data  :param :reader;

    sub initialize ($class, $shape, $fill) {
        return $class->new(shape => [ ref $shape ? $shape->@* : $shape ], data => $fill);
    }
    sub ones  ($class, $shape) { $class->initialize($shape, 1) }
    sub zeros ($class, $shape) { $class->initialize($shape, 0) }
    method like ($fill) { return __CLASS__->initialize($shape, $fill) }
    method describe { return ref($self) . "[" . join("x", $shape->@*) . "] of $data" }
}

class Row :isa(Grid) {
    sub initialize ($class, $shape, $fill) {
        return $class->new(shape => [ 1, ref $shape ? $shape->@* : $shape ], data => $fill);
    }
}

class Square :isa(Grid) { }

say Grid->ones([2, 3])->describe;
say Square->zeros([2, 2])->describe;
say Row->ones(4)->describe;
say Row->zeros(4)->like(7)->describe;
say Square->ones(3)->like(9)->describe;

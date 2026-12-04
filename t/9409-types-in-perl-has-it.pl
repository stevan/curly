# my CLASS @a is Perl before it is erased, and means the same when what is stored is of the class (T963, D371's fifth check).
use v5.42;
use experimental "class";
class Point {
    field $x :param :reader;
}
my Point @ps = (Point->new(x => 1), Point->new(x => 2));
my Point %named = (origin => Point->new(x => 0));
say join ",", map { $_->x } @ps, $named{origin};

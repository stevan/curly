# A file whose only types are classes' is Perl before it is erased, and means the same (D371's fifth check).
use v5.42;
use experimental "class";
class Point {
    field $x :param :reader;
}
my Point $p = Point->new(x => 3);
for my Point $q (Point->new(x => 4), Point->new(x => 5)) {
    say $q->x;
}
say $p->x;

# kind: refused
# inc: t/6945-mod-import-class-name.lib
# T890: perl calls the import for the bare name: Point->new->hi prints Other hi.
use v5.42;
use experimental 'class';
use Shapes qw(Point);
class Point {
    method hi {
        return "Point hi";
    }
}
class Other {
    method hi {
        return "Other hi";
    }
}
say Point->new->hi;

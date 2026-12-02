# kind: refused
# perl calls it with no class first (T874).
use v5.42;
use experimental 'class';
class Shape {
    sub make($class) {
        return $class->new;
    }
}
say Shape::make("Shape");

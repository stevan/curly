use v5.42;
use experimental 'class';
class Shape {
    sub make($class) { return $class->new; }
    sub label($class) { return "label of $class"; }
    method name() { return "shape"; }
}
class Other { method name() { return "other"; } }

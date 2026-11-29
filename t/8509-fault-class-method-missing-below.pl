# kind: fault
# perl dies: Can't locate object method "label" via package "P" (D323).
use v5.42;
use experimental 'class';
class P { sub show ($class) { return $class->label } }
class Q :isa(P) { sub label ($class) { return "Q's" } }
say Q->show;
say P->show;

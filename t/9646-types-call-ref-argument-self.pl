# kind: refused
# Through $self too (D386).
use v5.42;
use experimental "class";
class C {
    method twice(Int $n) returns Int { return $n * 2; }
    method go() { return $self->twice("x"); }
}

# kind: refused
# $self is of its class to a call (D383).
use v5.42;
use experimental "class";
class C {
    method name() returns Str { return "c"; }
    method n() returns Int { return $self->name; }
}

# kind: refused
# A my method is one sub exactly (D383).
use v5.42;
use experimental "class";
class C {
    my method half() returns Num { return 0.5; }
    method go() { my Bool $ok = $self->&half; return 1; }
}

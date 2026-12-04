# kind: refused
# A requirement is written on one line (D388).
use v5.42;
use experimental "class";
role Named {
    method name returns Str
    ;
}

# kind: refused
# perl dies at the call: Undefined subroutine &Nope::f.
use v5.42;
say Nope::f();

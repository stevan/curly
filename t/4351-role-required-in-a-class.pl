# kind: refused
# perl runs it (T419), and the call dies: Undefined subroutine &C::m.
use v5.42;
use experimental 'class';
class C { method m; }

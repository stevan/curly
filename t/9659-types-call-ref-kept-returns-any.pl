# kind: refused
# returns Any is no returns (D385, D373).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { method m() returns Any { return 2; } }

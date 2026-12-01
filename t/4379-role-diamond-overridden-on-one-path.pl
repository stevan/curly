# kind: refused
# the mended roles perl dies (T814, D336): Method 'm' conflicts between "L" and "B".
use v5.42;
use experimental 'class';
role B { method m { "B" } }
role L :does(B) { method m { "L" } }
role R :does(B) { }
class C :does(L, R) { }

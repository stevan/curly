# kind: refused
# the mended roles perl dies (T821, D336): Field '$x' conflicts between "C" and "B"; the branch before it printed 12.
use v5.42;
use experimental 'class';
role B { field $x = 1; }
role L :does(B) { }
class C :does(L) { field $x = 2; }

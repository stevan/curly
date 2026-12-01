use v5.42; use experimental 'class';
role A { field $x; }
role B { field $x; }
role L :does(A, B) { }
say "hi";

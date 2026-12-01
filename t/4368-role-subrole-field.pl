# kind: refused
# the roles perl runs it (T824), and reads undef with a warning.
use v5.42;
use experimental 'class';
role B { field $fb = 1; }
role L :does(B) { method m { $fb } }

# kind: refused
# the roles perl runs it (T809-attr).
use v5.42;
use experimental 'class';
role R { method m :lvalue; }

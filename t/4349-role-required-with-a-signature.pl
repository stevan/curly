# kind: refused
# the roles perl does not compile it (T809): syntax error.
use v5.42;
use experimental 'class';
role R { method m($x); }

# kind: refused
# the roles perl dies (T809-lexical): Method 'm' is required but not provided.
use v5.42;
use experimental 'class';
role R { method m; }
class C :does(R) { my method m { 1 } }

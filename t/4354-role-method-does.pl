# kind: refused
# the roles perl runs it (T806-method): a method called does.
use v5.42;
use experimental 'class';
class C { method does { 1 } }

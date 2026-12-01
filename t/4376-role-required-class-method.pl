# kind: refused
# the roles perl runs it (T823): a parent's class method meets the requirement.
use v5.42;
use experimental 'class';
role R { method v; }
class P { sub v($c) { 1 } }
class C :isa(P) :does(R) { }

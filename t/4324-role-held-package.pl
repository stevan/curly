# kind: refused
# the roles perl dies: Cannot create role Carp as it already has a non-empty @ISA.
use v5.42;
use experimental 'class';
role Carp { }

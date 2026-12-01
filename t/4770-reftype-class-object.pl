# kind: refused
# perl prints yes (T838-object): every object of perl's class isa OBJECT, whatever its class; 17a printed no.
use v5.42;
use experimental 'class';
class OBJECT { }
class A { }
say A->new isa OBJECT ? "yes" : "no";

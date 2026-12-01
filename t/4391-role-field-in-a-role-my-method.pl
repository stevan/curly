# kind: refused
# the roles perl reads another's field (T827): A's field.
use v5.42;
use experimental 'class';
role A { field $fa = "A"; }
role B { field $fb = "B"; my method get { $fb } method via { $self->&get } }
class C :does(A, B) { }

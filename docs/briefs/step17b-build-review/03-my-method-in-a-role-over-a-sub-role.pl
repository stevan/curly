use v5.42;
use experimental 'class';
role A { field $fa = "A's field"; }
role B :does(A) {
  field $fb = "B's field";
  my method get { $fb }
  method via { $self->&get }
}
class C :does(B) { }
say C->new->via;

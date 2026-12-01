use v5.42;
use experimental 'class';
role A { field $fa = "A's field"; method a { $fa } }
role B {
  field $fb = "B's field";
  my method get { $fb }
  method via { $self->&get }
}
class C :does(A, B) { }
my $c = C->new;
say $c->via;

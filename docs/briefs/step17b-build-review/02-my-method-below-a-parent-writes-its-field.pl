use v5.42;
use experimental 'class';
role B {
  field $fb = "B's field";
  my method get { $fb }
  my method put ($v) { $fb = $v }
  method via { $self->&get }
  method set ($v) { $self->&put($v) }
  method direct { $fb }
}
class P { field $p = "P's field"; method p { $p } }
class C :isa(P) :does(B) { }
my $c = C->new;
$c->set("changed");
say $c->via, " / ", $c->direct, " / ", $c->p;

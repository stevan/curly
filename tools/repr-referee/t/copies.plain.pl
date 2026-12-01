use v5.42;

package S { sub new ($c, $v) { bless \$v, $c } sub set ($self, $v) { $$self = $v; return } }
package A { sub new ($c, @v) { bless [@v], $c } sub set ($self, $i, $v) { $self->[$i] = $v; return } }
package H { sub new ($c, %v) { bless {%v}, $c } sub set ($self, $k, $v) { $self->{$k} = $v; return } }

my $v = "v";
my @a = (1, 2);
my %h = (k => 1);
my $s = S->new($v);
my $x = A->new(@a);
my $y = H->new(%h);
$s->set("w");
$x->set(0, 9);
$y->set(k => 9);
say "$v @a $h{k}";
say "$$s @$x $y->{k}";
my $z = A->new(@a);
say $x == $z ? "one" : "two";

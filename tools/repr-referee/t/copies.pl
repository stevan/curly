use v5.42;
use experimental 'class';

# Each instance is a copy of what `new` was given: writing to it writes to
# nothing of the caller's.
class S :repr(SCALAR) { method set ($v) { $$self = $v; return } }
class A :repr(ARRAY) { method set ($i, $v) { $self->[$i] = $v; return } }
class H :repr(HASH) { method set ($k, $v) { $self->{$k} = $v; return } }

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

use v5.42;
use experimental 'class';
class A :repr(ARRAY) {
    ADJUST { push @$self, "A1" }
    ADJUST { push @$self, "A2" }
    method who () { "A" }
    method hello () { "hello from " . $self->who . " " . __CLASS__ }
    method clone () { return __CLASS__->new(@$self) }
    sub make ($class, @x) { return $class->new(@x) }
}
class B :isa(A) {
    ADJUST { push @$self, "B" }
    method who () { "B:" . $self->SUPER::who() }
}
class C :isa(B) {
    ADJUST { push @$self, "C"; @$self = reverse @$self }
    method who () { "C:" . $self->SUPER::who() }
}
my $c = C->new(1, 2);
say "@$c";
say $c->hello;
my $d = $c->clone;
say ref $d, " @$d";
my $e = C->make("x");
say ref $e, " @$e";
my $f = A->make();
say ref $f, " @$f";
say $c isa A ? "yes" : "no";
say $f isa C ? "yes" : "no";

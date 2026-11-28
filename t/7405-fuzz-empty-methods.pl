# kind: same
# What D321 leaves as it was (T781): an empty method with a signature, an
# empty method with no signature for nothing and for one value, `return;`,
# a method a subclass reaches through SUPER, and an empty sub.
use v5.42;
use experimental 'class';
class A {
    method e0 { }
    method e1() { }
    method e2($p) { }
    method e7 { return; }
}
class B :isa(A) {
    method two { my @l = $self->SUPER::e1(); return scalar(@l) }
}
sub f0 { }
my $o = A->new;
my @l = $o->e1;
say "e1 ", scalar(@l);
@l = $o->e2(5);
say "e2 ", scalar(@l);
@l = $o->e7;
say "e7 ", scalar(@l);
$o->e0;
my $s = $o->e0;
say "e0 ", defined($s) ? "defined" : "undef";
say "two ", B->new->two;
@l = f0();
say "f0 ", scalar(@l);
my $f = sub { };
@l = $f->();
say "anon ", scalar(@l);

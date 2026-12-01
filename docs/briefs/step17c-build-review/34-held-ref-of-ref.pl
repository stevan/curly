use v5.42;
use experimental 'class';
class Obj { }
class Box :repr(SCALAR) { method kind () { reftype $self } method inner () { ref $$self } }
class Fn :repr(CODE) { }
open(my $fh, '<', 'docs/briefs/step17c-build-review/34-held-ref-of-ref.pl') or die;
for my $v (Obj->new, Fn->new(sub { 1 }), Box->new(1), sub { 2 }, $fh, [1], {}) {
    my $bx = Box->new($v);
    say $bx->kind, " ", $bx->inner;
}

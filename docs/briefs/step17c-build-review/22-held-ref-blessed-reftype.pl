use v5.42;
use experimental 'class';
class Box :repr(SCALAR) {
    method set ($v) { $$self = $v; return $self }
    method get () { $$self }
    method kind () { reftype $self }
}
class Fn :repr(CODE) { }
class Bag :repr(HASH) { }
class Row :repr(ARRAY) { }
my $bx = Box->new(5);
say ref $bx, " ", blessed $bx, " ", reftype $bx, " ", $bx->kind;
$bx->set([1,2]);
say ref $bx, " ", reftype $bx, " ", ref $$bx;
$bx->set(undef);
say reftype $bx, " ", defined($$bx) ? "def" : "undef";
my $inner = Box->new(1);
$bx->set($inner);
say reftype $bx, " ", ref $$bx, " ", ${$$bx};
my $f = Fn->new(sub { 42 });
say ref $f, " ", reftype $f, " ", blessed($f);
say refaddr($f) == refaddr($f) ? "ok" : "no";
my $f2 = Fn->new($f);
say ref $f2, " ", $f2->();
say $f == $f2 ? "same" : "diff";
my $h = Bag->new();
say ref $h, " ", reftype $h, " ", scalar(%$h) ? "full" : "empty";
my $r = Row->new();
say ref $r, " ", scalar(@$r);
say $r ? "true" : "false";
say defined $r ? "def" : "undef";
say $r isa Row ? "isa" : "not";
say [] isa Row ? "isa" : "not";
say blessed([]) // "undef";
say reftype(\$bx), " ", ref(\$bx);
say ref \$f;
my @l = ($bx, $f, $h, $r);
say join " ", map { ref } @l;
say join " ", map { reftype $_ } @l;

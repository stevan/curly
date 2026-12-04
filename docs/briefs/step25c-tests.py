#!/usr/bin/env python3
# Writes step 25c's golden tests (method calls through a typed receiver,
# overrides, a requirement's return: D383 to D389; T964 to T969) from
# tables written by hand, as step 25b's are (docs/briefs/step25b-tests.py,
# whose words on each kind hold here). Nothing here asks the compiler.
#
#     python3 docs/briefs/step25c-tests.py 9600
#
# The numbers: SAME from the first, REFUSED from first + 30, FAULT from
# first + 80, and from first + 110 D385's own table (D389): who gives a
# class the method it ends with, against who declares the type it is held
# to, each row a program that keeps to the declaration, which perl
# referees, and one that does not, refused.
import sys

CLASS = 'use experimental "class";\n'
SAME, REFUSED, FAULT, KEPT = [], [], [], []
def same(name, why, body, kind='same'):
    SAME.append((name, why, body, kind))
def r(name, why, body, at, message, nth=1):
    REFUSED.append((name, why, body, at, message, nth))
def f(name, why, body, printed, at, message, nth=1):
    FAULT.append((name, why, body, printed, at, message, nth))

SHAPES = CLASS + '''class Shape {
    field Num $w :param :reader;
    method area() returns Num { return $w * $w; }
    method scale(Num $by) returns Num { return $w * $by; }
    method name() returns Str { return "shape"; }
}
class Square :isa(Shape) {
    method area() returns Int { return 4; }
    method name() returns Str { return "square"; }
    method side() returns Num { return 2; }
}
'''

# ---------------------------------------------------------------- SAME
same('calls', 'A call through a typed receiver has the type its method declares, whichever class the object is of (D383, D385).', SHAPES + '''my Shape $s = Square->new(w => 3);
my Num $area = $s->area;
my Num $w = $s->w;
my Str $name = $s->name;
my Num $twice = $s->scale(2);
say "$area $w $name $twice";
my Shape $plain = Shape->new(w => 1.5);
my Num $other = $plain->area;
my Str $both = $plain->name . "/" . $s->name;
say "$other $both";
my Shape @all = ($s, $plain);
my Num $first = $all[0]->area;
say $first + $all[1]->area;''')
same('exact', 'SUPER::, a my method and a class method called on a class\'s name name one sub exactly, and have its type (D383).', CLASS + '''class Shape {
    field Num $w :param;
    sub unit($class) returns Shape { return $class->new(w => 1); }
    sub sized($class, Num $w) returns Shape { return $class->new(w => $w); }
    my method half() returns Num { return $w / 2; }
    method area() returns Num { return $w * $w; }
    method quarter() returns Num { my Num $h = $self->&half; return $h / 2; }
}
class Square :isa(Shape) {
    method area() returns Num { my Num $base = $self->SUPER::area; return $base + 1; }
}
my Shape $u = Shape->unit;
my Shape $big = Square->sized(4);
my Num $a1 = $u->area;
my Num $a2 = $big->area;
my Num $q = $big->quarter;
say "$a1 $a2 $q ", Shape->sized(3)->area;''')
same('maybe-receiver', 'A Maybe[C] receiver is called as a C (D387).', CLASS + '''class Node {
    field Int $value :param :reader;
    field Maybe[Node] $next :param :reader = undef;
    method total() returns Int {
        my Int $rest = defined($next) ? $next->total : 0;
        return $value + $rest;
    }
}
my Node $list = Node->new(value => 1, next => Node->new(value => 2, next => Node->new(value => 3)));
my Maybe[Node] $at = $list;
my Int $sum = 0;
while (defined($at)) {
    my Int $v = $at->value;
    $sum += $v;
    $at = $at->next;
}
say $sum, " ", $list->total;''')
same('arguments', 'A [ ... ] given to a method, or among the pairs of new, is at a typed place and is made with its stamp (D386, D382).', CLASS + '''class Bag {
    field ArrayRef[Int] $items :param;
    field HashRef[Str] $labels :param = {};
    field Int $limit :param //= 10;
    method count() returns Int { return scalar(@$items); }
    method add(ArrayRef[Int] $more) returns Int {
        push @$items, @$more;
        return scalar(@$items);
    }
    method label(Str $k, Str $v ||= "none") returns Str { $labels->{$k} = $v; return $v; }
    method limit() returns Int { return $limit; }
    sub of($class, ArrayRef[Int] $xs) returns Bag { my Bag $made = $class->new(items => $xs); return $made; }
}
my Bag $bag = Bag->new(items => [1, 2], labels => { a => "x" });
say $bag->count, " ", $bag->add([3, 4, 5]), " ", $bag->label("k", "v"), " ", $bag->label("z", 0);
my Bag $other = Bag->new("items", [7], limit => undef);
say $other->count, " ", $other->limit, " ", Bag->of([8, 9])->count;
my @more = (6);
say Bag->new(items => [@more])->add([map { $_ * 2 } @more]);''')
same('list-among-pairs', 'A list among the values of new moves every pair after it, and nothing after it is held (T968).', CLASS + '''class P {
    field $x :param; field $u :param = 0; field $w :param = 0; field $s :param = 0;
    field Int $n :param :reader = 7; field $y :param = 0;
}
sub g() { return ("u", "w") }
my $p = P->new(x => g(), n => "s", y => g());
say $p->n;''')
same('self', '$self is of the class its method is written in: a method it has is typed, and one its subclasses supply is called as ever (D383, D384).', CLASS + '''class Shape {
    method name() returns Str { return "shape"; }
    method describe() returns Str {
        my Str $n = $self->name;
        return $n . " of area " . $self->area;
    }
}
class Square :isa(Shape) {
    field Num $side :param;
    method area() returns Num { return $side * $side; }
    method name() returns Str { return "square"; }
}
say Square->new(side => 3)->describe;''')
same('no-annotation', 'What nobody gave a type refuses no method: a program with no annotation compiles as it did (T969).', CLASS + '''class Shape {
    method area { return 1 }
    sub make($class) { return $class->new }
    method twin { return __CLASS__->new }
}
class Square :isa(Shape) { method side { return 3 } }
my $debug = 0;
say Shape->new->side if $debug;
say Square->make->side;
say Square->new->twin->side;
say "ran";''')
same('requirement', "A role's requirement says what it returns, and a call through the role has that type (D388).", CLASS + '''role Named {
    method name returns Str;
    method greet(Str $who) returns Str {
        my Str $n = $self->name;
        return "hi $who from $n";
    }
}
role Sized {
    method size returns Int;
}
role Counted :does(Sized) {
    method name returns Str;
}
class Rock :does(Named) {
    method name() returns Str { return "rock"; }
}
class Pile :does(Named, Counted) {
    field Int $size :param :reader;
    field Str $name :param :reader;
}
my Named $n = Rock->new;
my Str $got = $n->name;
my Counted $c = Pile->new(size => 3, name => "pile");
my Int $size = $c->size;
my Named $also = Pile->new(size => 1, name => "heap");
say "$got $size ", $n->greet("you"), " / ", $also->greet("me"), " / ", $c->name;''')
same('requirement-alone', "A file whose one annotation is on a requirement is erased for perl like any other (D388, D371).", CLASS + '''role Named {
    method name returns Str;
    method greet { return "hi from " . $self->name; }
}
class Rock {
    method name { return "rock"; }
}
say Rock->new->name;''')
same('untyped-receiver', 'A receiver with no type calls whatever its object has, as ever; and a file\'s typed variable read in a named sub is one (D384, D373).', SHAPES + '''my Shape $s = Square->new(w => 3);
my $any = $s;
say $any->side;
sub side_of_s() { return $s->side; }
say side_of_s();
sub side_of($o) { return $o->side; }
say side_of($s);''')
same('added-below', 'Types may be added below a declaration that has none, and a return may be a type under the declared one (D385).', CLASS + '''class Base {
    method value() { return "anything"; }
    method num() returns Num { return 1.5; }
    method list() returns ArrayRef { return [1, "two"]; }
    method opt() returns Maybe[Int] { return undef; }
    method take($x, Int $n) returns Int { return $n; }
}
class Below :isa(Base) {
    method value() returns Int { return 7; }
    method num() returns Int { return 2; }
    method list() returns ArrayRef[Int] { return [1, 2]; }
    method opt() returns Int { return 5; }
    method take(Str $x, Int $n, $more = 0) returns Int { return $n + $more; }
}
my Base $base = Below->new;
my Num $n = $base->num;
my ArrayRef $l = $base->list;
my Maybe[Int] $o = $base->opt;
say $base->value, " $n ", scalar(@$l), " ", $o // "undef", " ", $base->take("x", 3);
my Below $below = Below->new;
my Int $v = $below->value;
my ArrayRef[Int] $ints = $below->list;
say $v + scalar(@$ints);''')
same('value-like-a-key', "A value that is a field's name is a value: the pairs are counted from the first (D386).", CLASS + '''class P {
    field Str $kind :param :reader;
    field Int $n :param :reader;
}
my $p = P->new(kind => "n", n => 5);
say $p->kind, " ", $p->n;''')

# ------------------------------------------------------------- REFUSED
IS = '{} is {}, and this is {}{} (D368)'
STR_HINT = ': a string is made a number by + 0, and a whole one by int(...)'
BOOL_HINT = ': the Bools are true and false, and what a comparison, ! or defined gives'
def NONE(of, name, a, have): return f'->{name}: {of} has no method {name}, and this is {a} {of} by its type (D384); {have} one: a variable with no type calls whatever its object has'

# ---- what a call is (D383)
r('result', "A call's type is its method's (D383).", SHAPES + 'my Shape $s = Square->new(w => 3);\nmy Bool $ok = $s->area;', '= $s->area', IS.format('$ok', 'Bool', 'a Num', BOOL_HINT))
r('result-reader', "A typed scalar field's reader returns the field's type (D383).", SHAPES + 'my Shape $s = Square->new(w => 3);\nmy Bool $wide = $s->w;', '= $s->w', IS.format('$wide', 'Bool', 'a Num', BOOL_HINT))
r('result-of-new', 'What new gives is of its class, and its methods have their types (D383).', SHAPES + 'my Str $n = "x";\nmy Bool $ok = Shape->new(w => 1)->name;', '= Shape', IS.format('$ok', 'Bool', 'a Str', BOOL_HINT))
r('result-self', '$self is of its class to a call (D383).', CLASS + 'class C {\n    method name() returns Str { return "c"; }\n    method n() returns Int { return $self->name; }\n}', 'name; }', IS.format('what C->n returns', 'Int', 'a Str', STR_HINT))
r('result-super', 'SUPER:: names one method (D383).', CLASS + 'class A { method m() returns Str { return "a"; } }\nclass B :isa(A) {\n    method m() returns Int { my Int $n = $self->SUPER::m; return 1; }\n}', '= $self', IS.format('$n', 'Int', 'a Str', STR_HINT))
r('result-lexical', 'A my method is one sub exactly (D383).', CLASS + 'class C {\n    my method half() returns Num { return 0.5; }\n    method go() { my Bool $ok = $self->&half; return 1; }\n}', '= $self', IS.format('$ok', 'Bool', 'a Num', BOOL_HINT))
r('result-class-method', 'A class method called on a class\'s name names one sub (D383).', CLASS + 'class A { sub kind($class) returns Str { return "a"; } }\nmy Int $k = A->kind;', '= A', IS.format('$k', 'Int', 'a Str', STR_HINT))
r('result-maybe', 'A Maybe[C] receiver is called as a C (D387).', SHAPES + 'my Maybe[Shape] $m = Shape->new(w => 1);\nmy Bool $ok = $m->name;', '= $m', IS.format('$ok', 'Bool', 'a Str', BOOL_HINT))
r('result-requirement', "A requirement's return is a call's type through the role (D388).", CLASS + 'role Named { method name returns Str; }\nclass Rock :does(Named) { method name() returns Str { return "r"; } }\nmy Named $n = Rock->new;\nmy Int $k = $n->name;', '= $n', IS.format('$k', 'Int', 'a Str', STR_HINT))
# ---- a method the receiver's type does not have (D384)
r('no-method', 'A method the receiver\'s type does not have, the type written (D384).', SHAPES + 'my Shape $s = Square->new(w => 3);\nsay $s->side;', 'side;', NONE('Shape', 'side', 'a', 'Square has'))
r('no-method-returned', 'A call\'s returns is a written type (D384).', CLASS + 'class Shape { sub unit($class) returns Shape { return $class->new; } }\nclass Square :isa(Shape) { method side() { return 1; } }\nsay Square->unit->side;', 'side;', NONE('Shape', 'side', 'a', 'Square has'))
r('no-method-element', 'An element of a typed container is of a written type (D384).', SHAPES + 'my Shape @all = (Square->new(w => 3));\nsay $all[0]->side;', 'side;', NONE('Shape', 'side', 'a', 'Square has'))
r('no-method-maybe', 'Through a Maybe[C] as through a C (D387).', SHAPES + 'my Maybe[Shape] $m = Square->new(w => 3);\nsay $m->side;', 'side;', NONE('Shape', 'side', 'a', 'Square has'))
r('no-method-role', 'A role-typed receiver has what the role gives or requires (D384).', CLASS + 'role Named { method name returns Str; }\nclass Rock :does(Named) {\n    method name() returns Str { return "r"; }\n    method weight() { return 9; }\n}\nmy Named $n = Rock->new;\nsay $n->weight;', 'weight;', '->weight: the role Named neither gives nor requires a method weight, and this is a Named by its type (D384); Rock has one: a variable with no type calls whatever its object has')
r('no-method-fluent', 'No type says "what I was called on": a method that returns its class ends a chain to a subclass\'s methods (D384).', CLASS + 'class Shape { method me() returns Shape { return $self; } }\nclass Square :isa(Shape) { method side() { return 1; } }\nsay Square->new->me->side;', 'side;', NONE('Shape', 'side', 'a', 'Square has'))
# ---- arguments (D386)
r('argument', 'A plain value that cannot fit a method\'s parameter (D386).', SHAPES + 'my Shape $s = Square->new(w => 3);\nsay $s->scale("x");', '"x"', IS.format('the parameter $by of Shape->scale', 'Num', 'a Str', STR_HINT))
r('argument-self', 'Through $self too (D386).', CLASS + 'class C {\n    method twice(Int $n) returns Int { return $n * 2; }\n    method go() { return $self->twice("x"); }\n}', '"x"', IS.format('the parameter $n of C->twice', 'Int', 'a Str', STR_HINT))
r('argument-writer', "A typed field's writer takes the field's type (D383, D386).", CLASS + 'class C { field Int $n :writer(set_n) = 0; }\nmy C $c = C->new;\n$c->set_n("x");', '"x"', IS.format('the field $n of C', 'Int', 'a Str', STR_HINT))
r('argument-class-method', "A class method's parameters come after the class (D386).", CLASS + 'class C { sub make($class, Int $n) { return $class->new; } }\nC->make("x");', '"x"', IS.format('the parameter $n of C->make', 'Int', 'a Str', STR_HINT))
r('argument-item', 'A plain value in a [ ... ] at a method\'s typed parameter (D386, D379).', CLASS + 'class Bag { method add(ArrayRef[Int] $xs) { return 1; } }\nmy Bag $bag = Bag->new;\n$bag->add([1, "two"]);', '"two"', IS.format('an element of this ArrayRef[Int]', 'Int', 'a Str', STR_HINT))
r('argument-reference', 'A reference whose own type cannot fit (D386, D379).', CLASS + 'class Bag { method add(ArrayRef[Int] $xs) { return 1; } }\nmy Bag $bag = Bag->new;\nmy Str @strs;\n$bag->add(\\@strs);', '\\@strs)', IS.format('the parameter $xs of Bag->add', 'ArrayRef[Int]', 'an ArrayRef[Str]', ": a reference's type is its array's, exactly (D377); a copy is made with this type where [ @$x ] is written straight at a place of it, my ArrayRef[Int] $copy = [ @$x ], each element tested as it is stored"))
r('new-pair', 'A value among the pairs of new that cannot fit its field (D386).', CLASS + 'class P { field Int $n :param; }\nmy $p = P->new(n => "x");', '"x"', IS.format('the field $n of P', 'Int', 'a Str', STR_HINT))
r('new-pair-string-key', 'A key written as a string (D386).', CLASS + 'class P { field $a1 :param; field Int $n :param; }\nmy $p = P->new("a1", 1, \'n\', true);', 'true', IS.format('the field $n of P', 'Int', 'a Bool', ': a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0'))
r('new-pair-parent', "A parent's field (D386).", CLASS + 'class A { field Num $w :param; }\nclass B :isa(A) { field $x :param = 0; }\nmy $p = B->new(x => 1, w => "wide");', '"wide"', IS.format('the field $w of A', 'Num', 'a Str', STR_HINT))
r('new-pair-item', 'A [ ... ] among the pairs of new is at a typed place (D386, D379).', CLASS + 'class P { field ArrayRef[Int] $xs :param; }\nmy $p = P->new(xs => [1, "two"]);', '"two"', IS.format('an element of this ArrayRef[Int]', 'Int', 'a Str', STR_HINT))
# ---- how a requirement is written (D388)
r('requirement-signature', 'A requirement takes no signature: perl has nowhere to write one (D388, T809).', CLASS + 'role Named { method name() returns Str; }', '; }', "expected '{' after the signature, found ';'")
r('requirement-lines', 'A requirement is written on one line (D388).', CLASS + 'role Named {\n    method name returns Str\n    ;\n}', ';\n}', 'method name returns Str on one line and its ; on another: a requirement is written on one line (D388)')
r('requirement-in-class', 'A class requires nothing.', CLASS + 'class C { method name returns Str; }', '; }', "expected '{' after the signature, found ';'")
# ---- an override, beyond the table below (D385)
def KEEP(owner, kind, name, whence, got, theirs, t, mend='write returns'): return f'{owner}: the {kind} {name}, {whence}, {got}, and {theirs} returns {t}: what a class ends with keeps to every declaration it is under (D385); {mend} {t}, or a type under it'
def UNDER(owner, kind, name, whence, s, theirs, t): return f'{owner}: the {kind} {name}, {whence}, returns {s}, and {theirs} returns {t}: what a class ends with returns the declared type or one under it (D385)'
def TAKES(owner, name, whence, got, theirs, t, k=1): return f"{owner}: the method {name}, {whence}, {got}, and {theirs} takes {t} as parameter {k}: a parameter's type is the declaration's, exactly (D385)"
A_INT = 'class A { method m() returns Int { return 1; } }\n'
r('kept-no-returns', 'An override with no returns of a method that has one (D385).', CLASS + A_INT + 'class C :isa(A) { method m() { return 2; } }', 'm() {', KEEP('class C', 'method', 'm', 'its own', 'has no returns', "class A's m", 'Int'))
r('kept-returns-any', 'returns Any is no returns (D385, D373).', CLASS + A_INT + 'class C :isa(A) { method m() returns Any { return 2; } }', 'm() returns Any', KEEP('class C', 'method', 'm', 'its own', 'has no returns', "class A's m", 'Int'))
r('kept-list-reader', "An array's reader gives a list (D385, T965).", CLASS + A_INT + 'class C :isa(A) { field Int @m :reader; }', 'reader', KEEP('class C', 'reader', 'm', 'its own', 'gives a list', "class A's m", 'Int', 'give C a method of its own that returns'))
r('kept-writer', 'A writer gives back its object (D385).', CLASS + A_INT + 'class C :isa(A) { field Int $v :writer(m) = 0; }', 'm) = 0', KEEP('class C', 'writer', 'm', 'its own', 'gives its object', "class A's m", 'Int', 'give C a method of its own that returns'))
r('kept-wider', 'A return may not be wider than the declared one (D385).', CLASS + A_INT + 'class C :isa(A) { method m() returns Num { return 2; } }', 'm() returns Num', UNDER('class C', 'method', 'm', 'its own', 'Num', "class A's m", 'Int'))
r('kept-maybe', 'Nor a Maybe of it (D385).', CLASS + A_INT + 'class C :isa(A) { method m() returns Maybe[Int] { return 2; } }', 'm() returns Maybe', UNDER('class C', 'method', 'm', 'its own', 'Maybe[Int]', "class A's m", 'Int'))
r('kept-reference', "A reference's type is exact here as anywhere (D385, D377).", CLASS + 'class A { method m() returns ArrayRef[Num] { return []; } }\nclass C :isa(A) { method m() returns ArrayRef[Int] { return []; } }', 'm() returns ArrayRef[Int]', UNDER('class C', 'method', 'm', 'its own', 'ArrayRef[Int]', "class A's m", 'ArrayRef[Num]'))
r('kept-inherited-requirement', 'A requirement met by a parent\'s method with no annotation, in a class with an empty block (T966).', CLASS + 'role Named { method name returns Str; }\nclass P { method name() { return [1]; } }\nclass C :isa(P) :does(Named) { }', 'C :isa', KEEP('class C', 'method', 'name', "class P's", 'has no returns', "role Named's required name", 'Str'))
A_TAKES = 'class A { method m(Int $x) returns Int { return $x; } }\n'
for name, why, sig, got in [
    ('other-type', 'another type', '(Str $x) returns Int { return 1; }', 'takes a Str there'),
    ('no-type', 'no type', '($x) returns Int { return 1; }', 'gives it no type'),
    ('no-name', 'no name for it', '($) returns Int { return 1; }', 'has no name for it'),
    ('slurpy', 'a slurpy parameter across it', '(@rest) returns Int { return 1; }', 'takes a slurpy parameter there'),
    ('no-signature', 'no signature', ' returns Int { return 1; }', 'has no signature'),
    ('fewer', 'no such parameter', '() returns Int { return 1; }', 'has no such parameter'),
]:
    r(f'kept-parameter-{name}', f"A typed parameter's place in an override with {why} (D385).", CLASS + A_TAKES + f'class C :isa(A) {{ method m{sig} }}', f'm{sig[:6]}', TAKES('class C', 'm', 'its own', got, "class A's m", 'an Int'))
r('kept-parameter-second', 'Each typed position is held, a free one before it or not (D385).', CLASS + 'class A { method m($x, Num $y) { return $y; } }\nclass C :isa(A) { method m(Int $x, Int $y) { return $y; } }', 'm(Int', TAKES('class C', 'm', 'its own', 'takes an Int there', "class A's m", 'a Num', 2))
r('kept-parameter-slurpy-before', 'A slurpy parameter before a typed place is across it (D385).', CLASS + 'class A { method m($x, Num $y) { return $y; } }\nclass C :isa(A) { method m(@rest) { return 1; } }', 'm(@rest)', TAKES('class C', 'm', 'its own', 'takes a slurpy parameter there', "class A's m", 'a Num', 2))
r('kept-parameter-maybe', "A parameter's type is the declaration's, exactly: a Maybe of another type is another (D385).", CLASS + 'class A { method m(Maybe[Int] $x) { return 1; } }\nclass C :isa(A) { method m(Maybe[Str] $x) { return 1; } }', 'm(Maybe[Str]', TAKES('class C', 'm', 'its own', 'takes a Maybe[Str] there', "class A's m", 'a Maybe[Int]'))
r('kept-parameter-reference', "And a reference to another container (D385, T968).", CLASS + 'class A { method m(ArrayRef[Int] $xs) { return 1; } }\nclass C :isa(A) { method m(ArrayRef[Num] $xs) { return 1; } }', 'm(ArrayRef[Num]', TAKES('class C', 'm', 'its own', 'takes an ArrayRef[Num] there', "class A's m", 'an ArrayRef[Int]'))
r('kept-writer-parameter', "A typed field's writer takes the field's type, and so does a method over it (D385).", CLASS + 'class A { field Int $v :writer(set) = 0; }\nclass C :isa(A) { method set($x) { return $self; } }', 'set($x)', TAKES('class C', 'set', 'its own', 'gives it no type', "class A's set", 'an Int'))
r('kept-untyped-reader', "A reader of a field with no type has no returns, and the mend is the field's type (D385).", CLASS + A_INT + 'class C :isa(A) { field $m :reader = 2; }', 'reader', KEEP('class C', 'reader', 'm', 'its own', 'has no returns', "class A's m", 'Int', 'give the field $m the type'))

# --------------------------------------------------------------- FAULT
GIVEN = 'type: {} is {}, and was given {}'
NO_ARRAY = 'an ArrayRef whose array has no type'
f('undef-receiver', 'A Maybe[C] receiver that is undef is the fault it was (D387).', SHAPES + 'my Maybe[Shape] $m = Shape->new(w => 2);\nsay $m->area;\n$m = undef;\nsay $m->area;', '4\n', 'say $m->area', 'undef where an object is wanted', 2)
f('class-method-found-late', 'A class method called on a class method\'s first parameter is found as the program runs, and its value is tested where it lands (T967).', CLASS + 'class A {\n    sub kind($class) returns Int { return 1; }\n    sub show($class) {\n        my Int $k = $class->kind;\n        return "kind $k";\n    }\n}\nclass B :isa(A) {\n    sub kind($class) returns Str { return "b"; }\n}\nsay A->show;\nsay B->show;', 'kind 1\n', 'my Int $k', GIVEN.format('$k', 'Int', 'a Str'))
f('new-on-a-parameter', 'The pairs of $class->new are as they were: a [ ... ] there has no stamp (D386).', CLASS + 'class Bag {\n    field ArrayRef[Int] $items :param;\n    sub empty($class) { return $class->new(items => []); }\n}\nsay "before";\nBag->empty;\nsay "after";', 'before\n', 'field ArrayRef[Int] $items', GIVEN.format('the field $items of Bag', 'ArrayRef[Int]', NO_ARRAY))
f('after-a-call', 'A [ ... ] after an argument that is a call is at no place the compiler knows (D386, D373).', CLASS + 'class Bag { method add(Str $label, ArrayRef[Int] $xs) returns Int { return scalar(@$xs); } }\nmy Bag $bag = Bag->new;\nsay $bag->add("a" . "b", [1, 2]);\nsay $bag->add(uc("ab"), [1, 2]);', '2\n', 'say $bag->add(uc', GIVEN.format('the parameter $xs of Bag->add', 'ArrayRef[Int]', NO_ARRAY))
f('untyped-receiver', 'Through a receiver with no type nothing is held where the call is written, and the method tests its own (D383, T952).', SHAPES + 'my $any = Square->new(w => 3);\nmy $x = "x";\nsay $any->scale(2);\nsay $any->scale($x);', '6\n', 'say $any->scale($x)', GIVEN.format('the parameter $by of Shape->scale', 'Num', 'a Str'))
f('type-added-below', 'A type added below a declaration that has none is the method\'s own to test (D385).', CLASS + 'class A { method take($x) { return 1; } }\nclass B :isa(A) { method take(Int $x) { return 2; } }\nmy A $o = B->new;\nmy $v = "s";\nsay $o->take(5);\nsay $o->take($v);', '2\n', 'say $o->take($v)', GIVEN.format('the parameter $x of B->take', 'Int', 'a Str'))
f('soft-parameter', 'A //= parameter takes undef where the call is written, and a wrong value is the method\'s to fault (D386).', CLASS + 'class C { method n(Int $n //= 5) returns Int { return $n; } }\nmy C $c = C->new;\nmy $s = "x";\nsay $c->n(undef);\nsay $c->n($s);', '5\n', 'say $c->n($s)', GIVEN.format('the parameter $n of C->n', 'Int', 'a Str'))
f('new-pair-any', 'A value of no known type among the pairs of new is tested as the object is made (D386).', CLASS + 'class P {\n    field Int $n :param :reader;\n}\nmy $v = "x";\nsay P->new(n => 3)->n;\nP->new(n => $v);', '3\n', 'field Int $n', GIVEN.format('the field $n of P', 'Int', 'a Str'))

# ------------------------------------------------- D385's table (D389)
# Each row: who declares, who gives the class its method, the program with
# {T} the type the giver says and {V} a value of it, the receiver's type
# for the call that shows it, whether perl needs its roles, and for the
# program that does not keep to the declaration its refusal: the owner,
# the method's kind, where it came from, whose declaration, and the text
# the refusal stands at.
A = 'class A { method m() returns Int { return 1; } }\n'
AR = 'class A { field Int $m :reader = 1; }\n'
def kept(name, why, body, recv, made, owner, kind, whence, theirs, at):
    KEPT.append((name, why, body, recv, made, owner, kind, whence, theirs, at))
kept('parent-own', "a parent's method, and the class's own over it", A + 'class C :isa(A) { method m() returns {T} { return {V}; } }\n', 'A', 'C->new', 'class C', 'method', 'its own', "class A's m", 'm() returns {T} { return {V}; } }')
kept('parent-reader', "a parent's method, and the class's reader over it", A + 'class C :isa(A) { field {T} $m :reader = {V}; }\n', 'A', 'C->new', 'class C', 'reader', 'its own', "class A's m", 'reader = {V}')
kept('parent-role', "a parent's method, and a role's over it, the class's block empty (T964)", 'role R { method m() returns {T} { return {V}; } }\n' + A + 'class C :isa(A) :does(R) { }\n', 'A', 'C->new', 'class C', 'method', "role R's", "class A's m", 'C :isa')
kept('parent-role-reader', "a parent's method, and a role's reader over it", 'role R { field {T} $m :reader = {V}; }\n' + A + 'class C :isa(A) :does(R) { }\n', 'A', 'C->new', 'class C', 'reader', "role R's", "class A's m", 'C :isa')
kept('reader-own', "a parent's reader, and the class's method over it (T965)", AR + 'class C :isa(A) { method m() returns {T} { return {V}; } }\n', 'A', 'C->new', 'class C', 'method', 'its own', "class A's m", 'm() returns {T} { return {V}; } }')
kept('reader-reader', "a parent's reader, and the reader of the class's own field of the name", AR + 'class C :isa(A) { field {T} $m :reader = {V}; }\n', 'A', 'C->new', 'class C', 'reader', 'its own', "class A's m", 'reader = {V}')
kept('role-own', "a role's method, and the class's own over it", 'role R { method m() returns Int { return 1; } }\nclass C :does(R) { method m() returns {T} { return {V}; } }\n', 'R', 'C->new', 'class C', 'method', 'its own', "role R's m", 'm() returns {T} { return {V}; } }')
kept('required-own', "a role's requirement, and the class's method that meets it", 'role R { method m returns Int; }\nclass C :does(R) { method m() returns {T} { return {V}; } }\n', 'R', 'C->new', 'class C', 'method', 'its own', "role R's required m", 'm() returns {T} { return {V}; } }')
kept('required-reader', "a role's requirement, and the class's reader that meets it (T966)", 'role R { method m returns Int; }\nclass C :does(R) { field {T} $m :reader = {V}; }\n', 'R', 'C->new', 'class C', 'reader', 'its own', "role R's required m", 'reader = {V}')
kept('required-inherited', "a role's requirement, and a parent's method that meets it (T966)", 'role R { method m returns Int; }\nclass P { method m() returns {T} { return {V}; } }\nclass C :isa(P) :does(R) { }\n', 'R', 'C->new', 'class C', 'method', "class P's", "role R's required m", 'C :isa')
kept('required-other-role', "a role's requirement, and another role's method that meets it (T966)", 'role R { method m returns Int; }\nrole Q { method m() returns {T} { return {V}; } }\nclass C :does(R, Q) { }\n', 'R', 'C->new', 'class C', 'method', "role Q's", "role R's required m", 'C :does')
kept('subrole-role', "a role's role's method, and the role's own over it (T964)", 'role S { method m() returns Int { return 1; } }\nrole R :does(S) { method m() returns {T} { return {V}; } }\nclass C :does(R) { }\n', 'S', 'C->new', 'role R', 'method', "role R's", "role S's m", 'R :does')
kept('subrole-required', "a role's role's requirement, and the role's method that meets it", 'role S { method m returns Int; }\nrole R :does(S) { method m() returns {T} { return {V}; } }\nclass C :does(R) { }\n', 'S', 'C->new', 'role R', 'method', "role R's", "role S's required m", 'R :does')
kept('parents-role-own', "a parent's role's method, and the class's own over it", 'role R { method m() returns Int { return 1; } }\nclass P :does(R) { }\nclass C :isa(P) { method m() returns {T} { return {V}; } }\n', 'R', 'C->new', 'class C', 'method', 'its own', "role R's m", 'm() returns {T} { return {V}; } }')
kept('grandparent-own', "a method two classes up, and the class's own over it", A + 'class B :isa(A) { }\nclass C :isa(B) { method m() returns {T} { return {V}; } }\n', 'A', 'C->new', 'class C', 'method', 'its own', "class A's m", 'm() returns {T} { return {V}; } }')
kept('below-a-role', "a method a parent got from a role, and the class's own over it (T964)", 'role R { method m() returns Int { return 1; } }\nclass B :does(R) { }\nclass C :isa(B) { method m() returns {T} { return {V}; } }\n', 'B', 'C->new', 'class C', 'method', 'its own', "role R's m", 'm() returns {T} { return {V}; } }')


def write(first):
    assert len(SAME) <= 30 and len(REFUSED) <= 50 and len(FAULT) <= 30
    n = first
    for name, why, body, kind in SAME:
        head = '' if kind == 'same' else f'# kind: {kind}\n'
        open(f't/{n}-types-call-{name}.pl', 'w', encoding='utf-8').write(f'{head}# {why}\nuse v5.42;\n{body}\n')
        n += 1
    def refused(path, why, body, at, message, nth=1):
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            assert at in program[k + 1:], (path, at)
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
    n = first + 30
    for name, why, body, at, message, nth in REFUSED:
        refused(f't/{n}-types-call-ref-{name}', why, body, at, message, nth)
        n += 1
    n = first + 80
    for name, why, body, printed, at, message, nth in FAULT:
        program = f'# kind: fault\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-call-fault-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{printed}fault: {message} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    n = first + 110
    for name, why, body, recv, made, owner, kind, whence, theirs, at in KEPT:
        fill = lambda text, t, v: text.replace('{T}', t).replace('{V}', v)
        call = f'my {recv} $o = {made};\nmy Int $n = $o->m;\nsay $n + 1;'
        open(f't/{n}-types-kept-{name}.pl', 'w', encoding='utf-8').write(f'# Held to {why}: it keeps to the declaration (D385).\nuse v5.42;\n{CLASS}{fill(body, "Int", "7")}{call}\n')
        refused(f't/{n + 1}-types-kept-ref-{name}', f'Held to {why}: it does not keep to the declaration (D385).', CLASS + fill(body, 'Str', '"s"') + call, fill(at, 'Str', '"s"'), UNDER(owner, kind, 'm', whence, 'Str', theirs, 'Int'))
        n += 2
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)

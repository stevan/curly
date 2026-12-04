import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lex } from '../src/lexer.ts';
import { parse } from '../src/parser.ts';
import { check } from '../src/checker.ts';
import { compose } from '../src/compose.ts';
import { resolve } from '../src/resolver.ts';
import { typecheck } from '../src/types.ts';
import { erase } from '../src/erase.ts';
import { CompileError } from '../src/errors.ts';

// Step 25a (D365 to D372). The driver's order: names, the rules, the types.
const typed = (src: string) => {
    const program = compose(parse(lex(src)));
    const names = resolve(program);
    check(program, names);
    return typecheck(program, names).types!;
};
const refused = (src: string, message: RegExp) =>
    assert.throws(() => typed(src), (e: unknown) => {
        assert.ok(e instanceof CompileError, String(e));
        assert.match(e.message, message);
        return true;
    });
const V = 'use v5.42;\n';

test('a program with no annotation asks for no test', () => {
    const t = typed(V + 'my $n = 5;\nsub f($x) { return $x + $n; }\nsay f(1);');
    assert.deepEqual([t.after.size, t.decls.size, t.returns.size], [0, 0, 0]);
});

test('a subtype is proven, an Any and a Num into an Int are tested, and the rest is refused (D368)', () => {
    const tests = (src: string) => [...typed(V + src).after.values()].flat().map(x => [x.test.what, x.test.shown, x.test.proven]);
    assert.deepEqual(tests('my Int $n = 5;'), [['$n', 'Int', true]]);
    assert.deepEqual(tests('my Num $x = 5;'), [['$x', 'Num', true]]);
    assert.deepEqual(tests('my $u = 5;\nmy Int $n = $u;'), [['$n', 'Int', false]]);
    assert.deepEqual(tests('my Int $n = 10 / 2;'), [['$n', 'Int', false]]);
    assert.deepEqual(tests('my Maybe[Int] $m = 10 / 2;'), [['$m', 'Maybe[Int]', false]]);
    refused(V + 'my Int $n = "5";', /^\$n is Int, and this is a Str/);
    refused(V + 'my Bool $b1 = 1;', /^\$b1 is Bool, and this is an Int/);
    refused(V + 'my Str $s = true;', /^\$s is Str, and this is a Bool/);
});

test('the tags a type may hold (D367)', () => {
    const mask = (type: string, value: string) => [...typed(V + `my ${type} $v = ${value};`).after.values()][0]![0]!.test.mask;
    assert.deepEqual(mask('Int', '1'), ['INT']);
    assert.deepEqual(mask('Num', '1'), ['INT', 'NUM']);
    assert.deepEqual(mask('Str', '1'), ['INT', 'NUM', 'STR']);
    assert.deepEqual(mask('Bool', 'true'), ['BOOL']);
    assert.deepEqual(mask('Maybe[Str]', 'undef'), ['INT', 'NUM', 'STR', 'UNDEF']);
    assert.deepEqual(mask('ArrayRef', '[]'), ['AREF']);
    assert.deepEqual(mask('CodeRef', 'sub { 1 }'), ['CODE', 'FN']);
});

test('a class is under its parents and the roles it does (D366)', () => {
    const C = V + 'use experimental "class";\nrole R { }\nclass A :does(R) { }\nclass B :isa(A) { }\nclass C { }\n';
    typed(C + 'my A $x = B->new;\nmy R $y = B->new;\nmy Maybe[A] $z = B->new;');
    refused(C + 'my B $x = A->new;', /^\$x is B, and this is an A/);
    refused(C + 'my R $x = C->new;', /^\$x is R, and this is a C/);
    const t = [...typed(C + 'my $u = 1;\nmy R $x = $u;').after.values()].flat()[0]!.test;
    assert.deepEqual([t.mask, t.role, t.shown, t.proven], [[], true, 'R', false]);
});

test('a typed variable of the file reads as Any in a named sub (T942)', () => {
    const t = typed(V + 'my Int $n = 5;\nsub f() { my Int $m = $n; return $m; }\nmy $g = sub { my Int $k = $n; return $k; };');
    const proven = Object.fromEntries([...t.after.values()].flat().map(x => [x.test.what, x.test.proven]));
    assert.deepEqual(proven, { $n: true, $m: false, $k: true });
});

test('parameters, fields, loop variables and returns are places (T943, T951, T952)', () => {
    const t = typed(V + 'use experimental "class";\nclass P { field Int $n :param; method m(Str $s) returns Str { return $s; } }\nsub f(Int $x) returns Int { return $x; }\nfor my Int $i (1, 2) { say f($i); }');
    assert.deepEqual([...t.decls.values()].map(d => d.what).sort(), ['$i', 'the field $n of P', 'the parameter $s of P->m', 'the parameter $x of f']);
    assert.deepEqual([...t.returns.values()].map(d => [d.what, d.shown]).sort(), [['P->m', 'Str'], ['f', 'Int']]);
});

test('the erasure is each token of an annotation made blanks (D365, T944)', () => {
    const erased = (src: string) => erase(src, parse(lex(src)).erased ?? []);
    assert.equal(erased(V + 'my Int $n = 5;'), V + 'my     $n = 5;');
    assert.equal(erased(V + 'sub f(Maybe[Str] $s, Int $n = 2) returns Bool { 1 }'), V + 'sub f(           $s,     $n = 2)              { 1 }');
    assert.equal(erased(V + 'sub f($x)\n    returns # what\n    Int\n{ $x }'), V + 'sub f($x)\n            # what\n       \n{ $x }');
    // (Columns count code points: a character past ASCII, and one past U+FFFF, before the type.)
    assert.equal(erased(V + 'use utf8;\nsay "é𝄞"; my Int $n = 1;'), V + 'use utf8;\nsay "é𝄞"; my     $n = 1;');
    const plain = V + 'my %h = (Int => 1, returns => 2);\nsub returns($x) { return "Int $x"; }\nsay returns(1);';
    assert.equal(erased(plain), plain);
    assert.equal(parse(lex(plain)).erased, undefined);
});

// Step 25b-i (D374 to D376, D378, D379).
test('a typed array and a typed hash have a stamp, by their declarations (D374, D378)', () => {
    const t = typed(V + 'use experimental "class";\nclass P { }\nmy Int @a;\nmy Str %h;\nmy P @ps;\nmy @plain;\nmy Any @any;\nsub f(Num @rest) { return 1; }');
    assert.deepEqual([...t.stamps.values()].map(s => [s.what, s.shown, s.mask, s.cls !== undefined]).sort(),
        [['%h', 'Str', ['INT', 'NUM', 'STR'], false], ['@a', 'Int', ['INT'], false], ['@ps', 'P', [], true], ['@rest', 'Num', ['INT', 'NUM'], false]]);
    refused(V + 'my Maybe[Int] @a;', /^my Maybe\[\.\.\.\] @a: an element of a typed array is of its type or undef already/);
});

test('a read of an element is a Maybe[T], tested where it is written at a typed place (D376, T958)', () => {
    const tests = (src: string) => [...typed(V + 'my Int @a = (1);\nmy Str %h;\n' + src).after.values()].flat().map(x => [x.test.what, x.test.shown, x.test.proven]);
    assert.deepEqual(tests('my Int $x = $a[0];'), [['$x', 'Int', false]]);
    assert.deepEqual(tests('my Int $x = pop @a;'), [['$x', 'Int', false]]);
    assert.deepEqual(tests('my Str $s = delete $h{k};'), [['$s', 'Str', false]]);
    assert.deepEqual(tests('my Int $x = $a[0] // 0;'), [['$x', 'Int', true]]);
    assert.deepEqual(tests('my Maybe[Int] $m = $a[0];'), [['$m', 'Maybe[Int]', true]]);
    assert.deepEqual(tests('my Str $s = $a[0];'), [['$s', 'Str', false]]);
    refused(V + 'my Int @a = (1);\nmy $c = 1;\nmy Int $x = $c ? $a[5] : 0;', /^\$x is Int, and this is a Maybe\[Int\]/);
    refused(V + 'my Int @a = (1);\nmy Int $y = $a[5] || $a[6];', /^\$y is Int, and this is a Maybe\[Int\]/);
    refused(V + 'my Int @a = (1);\nmy Bool $b1 = $a[0];', /^\$b1 is Bool, and this is an Int/);
});

test('a plain value stored where it cannot go is refused, and undef never is (D375, D379)', () => {
    typed(V + 'my Int @a = (1, undef, 2);\npush @a, undef;\n$a[0] = undef;\nmy $any = "x";\npush @a, $any;\nmy Int @b = (1, $any);');
    refused(V + 'my Int @a = (1, "two");', /^an element of @a is Int, and this is a Str/);
    refused(V + 'my Int @a;\npush @a, 1, "x";', /^an element of @a is Int, and this is a Str/);
    refused(V + 'my Int %h = (a => 1, b => "two");', /^an element of %h is Int, and this is a Str/);
    typed(V + 'my Int %h = ("a" => 1, "b" => 2);');
});

// Step 25b-ii (D377, D382).
test('a reference to a typed container is of its stamp, exactly (D377)', () => {
    const tests = (src: string) => [...typed(V + 'my Int @a = (1);\nmy Str %h;\nmy @plain;\n' + src).after.values()].flat().map(x => [x.test.what, x.test.shown, x.test.mask, x.test.ref, x.test.undef, x.test.proven]);
    assert.deepEqual(tests('my ArrayRef[Int] $r = \\@a;'), [['$r', 'ArrayRef[Int]', ['INT'], 'array', false, true]]);
    assert.deepEqual(tests('my HashRef[Str] $r = \\%h;'), [['$r', 'HashRef[Str]', ['INT', 'NUM', 'STR'], 'hash', false, true]]);
    assert.deepEqual(tests('my Maybe[ArrayRef[Int]] $r = \\@a;'), [['$r', 'Maybe[ArrayRef[Int]]', ['INT'], 'array', true, true]]);
    // What is not known as it compiles is asked as the program runs.
    assert.deepEqual(tests('my ArrayRef[Int] $r = \\@plain;'), [['$r', 'ArrayRef[Int]', ['INT'], 'array', false, false]]);
    assert.deepEqual(tests('my $x = \\@a;\nmy ArrayRef[Int] $r = $x;'), [['$r', 'ArrayRef[Int]', ['INT'], 'array', false, false]]);
    // A typed reference is a reference; ArrayRef[Any] is ArrayRef.
    assert.deepEqual(tests('my ArrayRef $r = \\@a;\nmy ArrayRef[Any] $s = \\@plain;').map(t => [t[0], t[1], t[3], t[5]]), [['$r', 'ArrayRef', undefined, true], ['$s', 'ArrayRef', undefined, true]]);
    refused(V + 'my Int @a;\nmy ArrayRef[Num] $r = \\@a;', /^\$r is ArrayRef\[Num\], and this is an ArrayRef\[Int\]: a reference's type is its array's, exactly \(D377\)/);
    refused(V + 'my Int @a;\nmy HashRef[Int] $r = \\@a;', /^\$r is HashRef\[Int\], and this is an ArrayRef\[Int\] \(D368\)/);
    refused(V + 'use experimental "class";\nclass P { }\nclass Q :isa(P) { }\nmy Q @qs;\nmy ArrayRef[P] $r = \\@qs;', /^\$r is ArrayRef\[P\], and this is an ArrayRef\[Q\]/);
    refused(V + 'my ArrayRef[ArrayRef[Int]] $r = [];', /^ArrayRef\[ArrayRef\[\.\.\.\]\]: no type inside a type yet \(D379\)/);
    refused(V + 'my ArrayRef[Maybe[Int]] $r = [];', /^ArrayRef\[Maybe\[\.\.\.\]\]: an element of a typed array is of its type or undef already \(D375\)/);
    refused(V + 'my ArrayRef[Int] @rows;', /^ArrayRef\[Int\] as the type of an element: no type inside a type yet \(D379\)/);
});

test('[ ... ] and { ... } written at a typed place are made with its stamp, and nowhere else (D377)', () => {
    const made = (src: string) => [...typed(V + src).made.values()].map(m => [m.what, m.shown, m.mask]);
    assert.deepEqual(made('my ArrayRef[Int] $r = [1, 2];'), [['ArrayRef[Int]', 'Int', ['INT']]]);
    // And it is of the place's type to the checker: its test is proven.
    assert.deepEqual([...typed(V + 'my ArrayRef[Int] $r = [1, 2];\nmy Maybe[HashRef[Str]] $h = {};').after.values()].flat().map(x => [x.test.what, x.test.proven]), [['$r', true], ['$h', true]]);
    assert.deepEqual(made('my HashRef[Str] $h = { a => "b" };\n$h = {};'), [['HashRef[Str]', 'Str', ['INT', 'NUM', 'STR']], ['HashRef[Str]', 'Str', ['INT', 'NUM', 'STR']]]);
    assert.deepEqual(made('my Maybe[ArrayRef[Int]] $m;\n$m //= [1];\n$m ||= [2];').length, 2);
    assert.deepEqual(made('sub f(ArrayRef[Int] $xs = [1]) returns ArrayRef[Num] { return [1.5]; }\nsub g() returns ArrayRef[Str] { ["a"] }\nf([2]);').map(m => m[0]).sort(), ['ArrayRef[Int]', 'ArrayRef[Int]', 'ArrayRef[Num]', 'ArrayRef[Str]']);
    // Not at a typed place: through ?:, a variable, an untyped parameter, a list assigned.
    assert.deepEqual(made('my $c = 1;\nmy ArrayRef[Int] $r = $c ? [1] : [2];\nmy $x = [3];\nsub f($xs) { return 1; }\nf([4]);\nmy (ArrayRef[Int] $a1) = ([5]);\nmy ArrayRef $plain = [6];'), []);
    refused(V + 'my ArrayRef[Int] $r = [1, "two"];', /^an element of this ArrayRef\[Int\] is Int, and this is a Str/);
    refused(V + 'my HashRef[Int] $h = { a => 1, b => "two" };', /^an element of this HashRef\[Int\] is Int, and this is a Str/);
    refused(V + 'my HashRef[Int] $h = [1];', /^\$h is HashRef\[Int\], and this is an ArrayRef/);
    typed(V + 'my $any = "x";\nmy ArrayRef[Int] $r = [1, undef, $any];\nmy HashRef[Int] $h = { "a" => 1 };');
});

// Step 25c (D383 to D388).
const C = V + 'use experimental "class";\n';
test('a call through a typed receiver has its method\'s type, proven (D383, D387)', () => {
    const shapes = C + 'class Shape { field Num $w :param :reader; method area() returns Num { return 1; } method plain() { return 1; } }\nclass Square :isa(Shape) { method area() returns Int { return 4; } }\n';
    const calls = (src: string) => [...typed(shapes + src).calls.values()].map(t => [t.what, t.shown, t.proven]);
    assert.deepEqual(calls('my Shape $s = Square->new(w => 1);\nmy Num $n = $s->area;\nmy Num $w = $s->w;'), [['what Shape->area returns', 'Num', true], ['what Shape->w returns', 'Num', true]]);
    assert.deepEqual(calls('my Square $s = Square->new(w => 1);\nmy Int $n = $s->area;'), [['what Square->area returns', 'Int', true]]);
    assert.deepEqual(calls('my Maybe[Shape] $s;\nmy $n = $s->area;'), [['what Shape->area returns', 'Num', true]]);
    // No returns, and a receiver with no type: an Any, and no test.
    assert.deepEqual(calls('my Shape $s = Square->new(w => 1);\nmy $p = $s->plain;\nmy $any = $s;\nmy $n = $any->area;'), []);
    refused(shapes + 'my Shape $s = Square->new(w => 1);\nmy Bool $ok = $s->area;', /^\$ok is Bool, and this is a Num/);
});

test('a method the receiver\'s type has not is refused when the type was written, and never of $self or new (D384, T969)', () => {
    const shapes = C + 'class Shape { method me() returns Shape { return $self; } method go() { return $self->side; } }\nclass Square :isa(Shape) { method side() { return 1; } }\n';
    typed(shapes + 'say Shape->new->side;\nmy $any = Shape->new;\nsay $any->side;');
    refused(shapes + 'my Shape $s = Square->new;\nsay $s->side;', /^->side: Shape has no method side, and this is a Shape by its type \(D384\); Square has one/);
    refused(shapes + 'say Square->new->me->side;', /^->side: Shape has no method side/);
});

test('a class keeps every declaration it is under, whoever wrote its method (D385, T964)', () => {
    typed(C + 'class A { method m(Int $x) returns Num { return 1; } }\nclass B :isa(A) { method m(Int $x, $more = 0) returns Int { return 1; } }');
    refused(C + 'class A { method m() returns Int { return 1; } }\nclass B :isa(A) { method m() { return 1; } }', /^class B: the method m, its own, has no returns, and class A's m returns Int: .*write returns Int/);
    refused(C + 'class A { method m() returns Int { return 1; } }\nrole R { method m() returns Str { return "x"; } }\nclass B :isa(A) :does(R) { }', /^class B: the method m, role R's, returns Str, and class A's m returns Int/);
    refused(C + 'role R { method m returns Int; }\nclass B :does(R) { field Str $m :reader = "s"; }', /^class B: the reader m, its own, returns Str, and role R's required m returns Int/);
    refused(C + 'class A { method m(Int $x) { return 1; } }\nclass B :isa(A) { method m($x) { return 1; } }', /^class B: the method m, its own, gives it no type, and class A's m takes an Int as parameter 1/);
});

test('arguments and the pairs of new are held where they are written, and a [ ... ] there is made with the stamp (D386, T968)', () => {
    const bag = C + 'class Bag { field ArrayRef[Int] $items :param; field Int $n :param //= 1; method add(ArrayRef[Int] $xs, Int $k //= 0) { return 1; } }\nsub two() { return (1, 2); }\n';
    const made = (src: string) => [...typed(bag + src).made.values()].map(m => m.what);
    assert.deepEqual(made('my Bag $b1 = Bag->new(items => [1], n => undef);\n$b1->add([2], undef);'), ['ArrayRef[Int]', 'ArrayRef[Int]']);
    // After a list nothing is held; through a receiver with no type neither.
    assert.deepEqual(made('my $any = Bag->new(two(), items => [1]);\n$any->add([2]);'), []);
    refused(bag + 'my Bag $b1 = Bag->new(items => 5);', /^the field \$items of Bag is ArrayRef\[Int\], and this is an Int/);
    refused(bag + 'my Bag $b1 = Bag->new(items => []);\n$b1->add("x");', /^the parameter \$xs of Bag->add is ArrayRef\[Int\], and this is a Str/);
});

// Step 25d (D391 to D397).
test('a read a test guards is narrowed and proven, and held where it stands under the knob (D393, D394, D397)', () => {
    const reads = (src: string) => [...typed(V + src).calls.values()].map(t => [t.what, t.shown, t.proven]);
    assert.deepEqual(reads('my Maybe[Int] $m = 3;\nif (defined $m) { my Int $n = $m; }'), [['$m', 'Int', true]]);
    assert.deepEqual(reads('my Maybe[Int] $m = 3;\nmy Int $n = defined($m) ? $m : 0;\nmy $r = defined($m) && $m > 1;'), [['$m', 'Int', true], ['$m', 'Int', true]]);
    assert.deepEqual(reads('sub f(Maybe[Int] $m) returns Int { return 0 unless defined $m; return $m; }'), [['$m', 'Int', true]]);
    // Not narrowed: after a write, in another variable's test, in a closure.
    assert.deepEqual(reads('my Maybe[Int] $m = 3;\nmy Maybe[Int] $k;\nif (defined $m) { $m = undef; my $x = $m; my $y = $k; my $f = sub { return $m; }; }'), []);
    refused(V + 'my Maybe[Int] $m = 3;\nif (defined $m) { $m = undef; my Int $n = $m; }', /^\$n is Int, and this is a Maybe\[Int\]/);
    refused(V + 'my Maybe[Int] $m = 3;\nif (defined $m && !defined($m = undef)) { my Int $n = $m; }', /^\$n is Int, and this is a Maybe\[Int\]/);
});

test('the right side of $v = E and of $v OP= E is read narrowed, and OP= reads $v so (D394, T972)', () => {
    const stores = (src: string) => [...typed(V + src).after.values()].flat().map(x => [x.test.what, x.test.shown, x.test.proven]);
    // `$m += 1` of a narrowed Maybe[Int] is an Int plus an Int: proven.
    assert.deepEqual(stores('sub f(Maybe[Int] $m) { if (defined $m) { $m += 1; } return 1; }'), [['$m', 'Maybe[Int]', true]]);
    assert.deepEqual(stores('sub f(Maybe[Int] $m) { $m += 1; return 1; }'), [['$m', 'Maybe[Int]', false]]);
    typed(V + 'sub bump(Int $x) returns Int { return $x + 1; }\nsub f(Maybe[Int] $m) { if (defined $m) { $m = bump($m); } return 1; }');
});

test('a variable a sub writes is narrowed by no test, and the refusal says so (D391, T973)', () => {
    refused(V + 'my Maybe[Int] $m = 3;\nsub clear() { $m = undef; }\nif (defined $m) { my Int $n = $m; }', /^\$n is Int, and this is a Maybe\[Int\].*no test narrows \$m, which a sub, a method or a default writes \(D391\)/);
    refused(V + 'my Maybe[Int] $m = 3;\nsub f($p = ($m = undef)) { return 1; }\nif (defined $m) { my Int $n = $m; }', /no test narrows \$m/);
    typed(V + 'my Maybe[Int] $m = 3;\nsub show() { return $m // 0; }\nif (defined $m) { my Int $n = $m; }');
});

test('$v //= E narrows when E is of the type, and a typed loop over input is the loop it reads as (D395, D396)', () => {
    typed(V + 'sub f(Maybe[Int] $p) returns Int { $p //= 80; return $p; }');
    refused(V + 'sub g() { return undef; }\nsub f(Maybe[Int] $p) returns Int { $p //= g(); return $p; }', /^what f returns is Int, and this is a Maybe\[Int\]/);
    const t = typed(V + 'while (my Str $line = <STDIN>) { my Str $kept = $line; }');
    assert.deepEqual([...t.decls.values()].map(d => [d.what, d.shown, d.proven]), [['$line', 'Str', false]]);
    assert.deepEqual([...t.after.values()].flat().map(x => x.test.what), ['$kept']);
});

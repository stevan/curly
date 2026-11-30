import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lex } from '../src/lexer.ts';
import { parse } from '../src/parser.ts';
import { resolve } from '../src/resolver.ts';
import { CompileError } from '../src/errors.ts';
import type { Expr, Stmt } from '../src/ast.ts';

const refused = (src: string, message: string, line: number, col: number) =>
    assert.throws(() => resolve(parse(lex(src))), (e: unknown) => {
        assert.ok(e instanceof CompileError, String(e));
        assert.deepEqual([e.message, e.line, e.col], [message, line, col]);
        return true;
    });

// Every variable of a program in the order it is written, with the number
// of the declaration it means: `x0` is the first `my`, a `my` has a star.
const uses = (src: string): string => {
    const program = parse(lex(src));
    const names = resolve(program);
    const out: [number, number, string][] = [];
    const expr = (e: Expr): void => {
        if (e.kind === 'var' || e.kind === 'my') out.push([e.pos.line, e.pos.col, `${e.name}${names.of.get(e)}${e.kind === 'my' ? '*' : ''}`]);
        else if (e.kind === 'assign') [e.target, e.value].forEach(expr);
        else if (e.kind === 'step') expr(e.target);
        else if (e.kind === 'unary') expr(e.operand);
        else if (e.kind === 'binary') [e.left, e.right].forEach(expr);
        else if (e.kind === 'ternary') [e.test, e.then, e.else].forEach(expr);
        else if (e.kind === 'apply') e.args.forEach(expr);
    };
    const stmt = (s: Stmt): void => {
        if (s.kind === 'call') s.args.forEach(expr);
        else if (s.kind === 'do') expr(s.expr);
        else if (s.kind === 'block') s.body.forEach(stmt);
        else if (s.kind === 'if') {
            s.arms.forEach(a => { expr(a.test); a.body.forEach(stmt); });
            s.otherwise?.forEach(stmt);
        } else if (s.kind === 'while') {
            expr(s.test);
            s.body.forEach(stmt);
        } else if (s.kind === 'for') {
            [...s.first, ...(s.test ? [s.test] : []), ...s.each].forEach(expr);
            s.body.forEach(stmt);
        }
    };
    program.body.forEach(stmt);
    return out.sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(o => o[2]).join(' ');
};

// What perl makes of each is in t/562-scopes.pl, which perl checks.
test('a variable means the nearest my before it', () => {
    assert.equal(uses('my $x = 1; say $x; $x++; $x = $x + 1;'), 'x0* x0 x0 x0 x0');
    assert.equal(uses('my $x; my $y = $x; say $y . $x;'), 'x0* y1* x0 y1 x0');
    assert.deepEqual(resolve(parse(lex('my $x; my $y; { my $x; }'))).names, ['x', 'y', 'x']);
});

test('a block is a scope: a my in it hides an outer one, and ends with it', () => {
    assert.equal(uses('my $x; { my $x; $x++; } $x++;'), 'x0* x1* x1 x0');
    assert.equal(uses('my $x; { $x++; my $x; $x++; { my $x; $x++; } $x++; }'), 'x0* x0 x1* x1 x2* x2 x1');
    assert.equal(uses('{ my $x; } { my $x; }'), 'x0* x1*');
    refused('{ my $x; } say $x;', '$x is not declared: my $x', 1, 16);
});

test('a my is seen from the statement after its own (T58)', () => {
    assert.equal(uses('my $x = 1; { my $x = $x + 1; say $x; }'), 'x0* x1* x0 x1');
    assert.equal(uses('my $y; my $x = $y = 2;'), 'y0* x1* y0');
    refused('my $x = $x;', '$x is not declared: my $x', 1, 9);
    refused('my $x = 1 + (my $y = 2) + $y;', '$y is not declared: my $y', 1, 27);
    refused('say $x; my $x;', '$x is not declared: my $x', 1, 5);
});

test('a second my of a name in one scope', () => {
    const message = (name: string) => `my $${name} again in one scope: perl warns that it masks the first`;
    refused('my $x; my $x;', message('x'), 1, 8);
    refused('my $x;\n{ my $y; }\nmy $x = 2;', message('x'), 3, 1);
    refused('{ my $y; say 1; my $y; }', message('y'), 1, 17);
    refused('my $x = my $x = 1;', message('x'), 1, 9);
});

test('an if is a scope for its tests, and each of its blocks one inside it', () => {
    assert.equal(uses('if (my $x = 1) { say $x; } elsif ($x) { say $x; } else { $x++; }'), 'x0* x0 x0 x0 x0');
    assert.equal(uses('my $x; if (my $x = 1) { my $x; $x++; } $x++;'), 'x0* x1* x2* x2 x0');
    assert.equal(uses('if (1) { my $x; } elsif (my $x = 2) { say $x; } else { my $x; }'), 'x0* x1* x1 x2*');
    assert.equal(uses('my $x; if ((my $y = $x) == 1) { } elsif (my $z = $y) { $z = $y; }'), 'x0* y1* x0 z2* y1 z2 y1');
    refused('if (my $x = 1) { } say $x;', '$x is not declared: my $x', 1, 24);
    refused('if (1) { my $x; } else { say $x; }', '$x is not declared: my $x', 1, 30);
    refused('if (my $x = 1) { } elsif (my $x = 2) { }', 'my $x again in one scope: perl warns that it masks the first', 1, 27);
    refused('unless (my $x = 1) { say $x; } $x++;', '$x is not declared: my $x', 1, 32);
});

test("a modifier's statement and test are in the scope they stand in", () => {
    assert.equal(uses('my $x; $x++ if $x; say $x unless $x;'), 'x0* x0 x0 x0 x0');
    refused('say $y if my $y = 1;', '$y is not declared: my $y', 1, 5);
});

// What perl makes of each is in t/741-loop-scopes.pl, which perl checks.
test('a loop is a scope for its test, or its first part (T119)', () => {
    assert.equal(uses('my $y; while ((my $x = $y) < 3) { say $x; my $x; $x++; }'), 'y0* x1* y0 x1 x2* x2');
    assert.equal(uses('my $x; until (my $x = 1) { $x++; } $x++;'), 'x0* x1* x1 x0');
    assert.equal(uses('for (my $i = 0; $i < 3; $i++) { my $i = 9; say $i; }'), 'i0* i0 i0 i1* i1');
    assert.equal(uses('my $i = 5; for (my $i = 0, my $j = $i; $i < $j; $i++) { say $j; } say $i;'), 'i0* i1* j2* i0 i1 j2 i1 j2 i0');
    assert.equal(uses('my $i; $i++ while $i < 3; say $i until $i;'), 'i0* i0 i0 i0 i0');
    refused('my $y; while ((my $x = $y) < 3) { } say $x;', '$x is not declared: my $x', 1, 41);
    refused('for (my $i = 0; $i < 3; $i++) { } say $i;', '$i is not declared: my $i', 1, 39);
    refused('for (my $i = 0, my $j = $i; ; ) { }', '$i is not declared: my $i', 1, 25);
    refused('for (my $i = 0, my $i = 1; ; ) { }', 'my $i again in one scope: perl warns that it masks the first', 1, 17);
    refused('for (; ; $k++) { my $k; }', '$k is not declared: my $k', 1, 10);
    refused('say $y while my $y;', '$y is not declared: my $y', 1, 5);
});

// Each `last` and `next` of a program, in the order written, with the
// number of the loop it is for: loops are numbered as they are met.
const jumps = (src: string): string => {
    const program = parse(lex(src));
    const names = resolve(program);
    return [...names.jumps].sort(([a], [b]) => a.pos.line - b.pos.line || a.pos.col - b.pos.col).map(([j, loop]) => `${j.name}->${loop}`).join(' ');
};

test('each last and next to its loop: the nearest, or the one its label names (D61)', () => {
    assert.equal(jumps('A: while (1) { while (1) { last; next A; last A; } next; }'), 'last->1 next->0 last->0 next->0');
    assert.equal(jumps('L: while (1) { L: for (;;) { last L; } last L; }'), 'last->1 last->0');
    assert.equal(jumps('while (1) { if (1) { if (1) { last; } } }'), 'last->0');
    assert.equal(jumps('W: while (1) { { { next W; } } }'), 'next->0');
    assert.equal(jumps('my $x; for (;;) { $x++ while 1; last; }'), 'last->0');
    assert.equal(jumps('while (1) { } until (1) { next; }'), 'next->1');
    assert.equal(jumps('while (1) { { say 1; } last; }'), 'last->0');
    assert.equal(jumps('A: while (1) { B: while (1) { C: while (1) { next B; last A; next C; } } }'), 'next->1 last->0 next->2');
});

test('a last or next with no loop for it', () => {
    refused('last;', 'last outside a loop', 1, 1);
    refused('if (1) { next; }', 'next outside a loop', 1, 10);
    refused('while (1) { } last;', 'last outside a loop', 1, 15);
    refused('while (1) { last NOPE; }', 'no loop called NOPE is round this last', 1, 18);
    refused('A: while (1) { } while (1) { next A; }', 'no loop called A is round this next', 1, 35);
    refused('while (1) { A: while (1) { } last A; }', 'no loop called A is round this last', 1, 35);
});

// To perl a bare block is a loop that runs once: perl's answers are in
// docs/briefs/claims.py (T32).
test('a last or next with no label, and a bare block the nearest thing round it (D59)', () => {
    const message = (word: string, line: number) =>
        `${word} with no label would leave only the bare block that begins on line ${line}, to perl: label the loop it is for, and say ${word} NAME`;
    refused('while (1) { { last; } }', message('last', 1), 1, 15);
    refused('{ next; }', message('next', 1), 1, 3);
    refused('while (1) {\n {\n if (1) { last; }\n }\n}', message('last', 2), 3, 11);
    refused('while (1) { { say 1; next if 1; } }', message('next', 1), 1, 22);
    // An if's block is no loop, and a loop inside the bare block is one.
    assert.equal(jumps('while (1) { { while (1) { last; } } }'), 'last->1');
    assert.equal(jumps('while (1) { if (1) { last; } else { next; } }'), 'last->0 next->0');
});

// A loop over a list (step 9b; D80): the arrays its list names anywhere,
// which it freezes; its variable, which the list does not see; and the
// slot of its list.
test('a foreach: what its list names, and what its variable is', () => {
    const program = parse(lex('my @a; my @b; my @c; my $x; for my $x (@a, $b[0] + $#a, f(@b), $x) { say $x; my @d; for my $y (@c) { } }\nsub f($v) { return 0 }'));
    const names = resolve(program);
    const outer = program.body.find(s => s.kind === 'foreach');
    assert.ok(outer?.kind === 'foreach');
    const each = names.each.get(outer)!;
    // @a and @b, each once: declarations 0 and 1.
    assert.deepEqual(each.arrays, [0, 1]);
    assert.equal(names.names[each.list], 'the list');
    // The `$x` in the list is the file's, 3; the loop's is its own.
    const last = outer.items.at(-1)!;
    assert.deepEqual([names.of.get(last), names.of.get(outer.var) !== 3], [3, true]);
    const inner = outer.body.find(s => s.kind === 'foreach');
    assert.ok(inner?.kind === 'foreach');
    assert.deepEqual(names.each.get(inner)!.arrays, [2]);
    // The list and the variable are neighbours in the frame, after the
    // file's four; and the inner loop's come after the block's @d.
    const slot = (id: number) => names.slots[id]!;
    assert.deepEqual([slot(each.list), slot(names.of.get(outer.var)!)], [4, 5]);
    assert.deepEqual([slot(names.each.get(inner)!.list), slot(names.of.get(inner.var)!)], [7, 8]);
    refused('for my $x (1) { } say $x;', '$x is not declared: my $x', 1, 23);
    refused('for my $x ($x) { }', '$x is not declared: my $x', 1, 12);
});

// Step 10b: `$_` is its binder's, the list is read outside the binding, a
// block is a wall to `last` and `next`, and what a statement declares
// comes after the slots a `map` in it had while it ran.
test('a map in a statement: its slots, its $_, and the wall its block is', () => {
    const program = parse(lex('my @a;\nsub f() { my $p = 1; my @r = map { my $t = $_; $t } @a; return 0; }\nfor (1, 2) { my @s = grep { $_ } ($_, 3); }'));
    const names = resolve(program);
    const sub = program.body.find(s => s.kind === 'sub');
    assert.ok(sub?.kind === 'sub');
    const assign = sub.body[1]!;
    assert.ok(assign.kind === 'do' && assign.expr.kind === 'assign' && assign.expr.value.kind === 'binder');
    const map = assign.expr.value;
    const slot = (id: number) => names.slots[id]!;
    // $p is slot 0; the map's list, its $_ and the block's $t are 1, 2 and
    // 3 while it runs; and @r, which is stored to before it runs, is 4.
    assert.deepEqual([slot(names.each.get(map)!.list), slot(names.of.get(map.var)!), slot(names.of.get(assign.expr.target)!)], [1, 2, 4]);
    assert.deepEqual(names.each.get(map)!.arrays, [0]);
    assert.ok(names.readonly.has(names.of.get(map.var)!));
    assert.equal(names.frames[1], 5);
    // The grep's list sees the for's $_, and its block its own.
    const loop = program.body.find(s => s.kind === 'foreach');
    assert.ok(loop?.kind === 'foreach');
    const inner = loop.body[0]!;
    assert.ok(inner.kind === 'do' && inner.expr.kind === 'assign' && inner.expr.value.kind === 'binder');
    const grep = inner.expr.value;
    const last = grep.body[0]!;
    assert.ok(last.kind === 'do');
    const given = grep.items[0]!;
    assert.ok(given.kind === 'list');
    assert.deepEqual([names.of.get(given.items[0]!), names.of.get(last.expr)], [names.of.get(loop.var), names.of.get(grep.var)]);
    assert.notEqual(names.of.get(loop.var), names.of.get(grep.var));
    refused('my @a; while (1) { my @r = map { last; 1 } @a; }', 'last out of the block of a map: a loop says it', 1, 34);
    refused('my @a; A: while (1) { my @r = grep { next A; 1 } @a; }', 'next out of the block of a grep: a loop says it', 1, 38);
    refused('say $_;', '$_ outside the block of a for, a map or a grep: it is the value they give their block, and is seen there alone (D17)', 1, 5);
    refused('sub f() { return $_; } for (1) { f(); }', '$_ outside the block of a for, a map or a grep: it is the value they give their block, and is seen there alone (D17)', 1, 18);
});

// Step 17a: a field is seen from its declaration on, by its class alone;
// a method call reaches every method of its name.
test('fields, $self and the targets of a method call (D172, D178)', () => {
    const program = parse(lex("class A { field $x = 1; method m { $x } } class B :isa(A) { field $y; method m { $y } method n { $self->SUPER::m } } my $o = B->new; $o->m;"));
    const names = resolve(program);
    assert.deepEqual(names.classes.map(c => [c.name, c.parent, c.base, c.total]), [['A', -1, 0, 1], ['B', 0, 1, 2]]);
    const call = program.body.at(-1)!;
    assert.ok(call.kind === 'do' && call.expr.kind === 'methcall');
    assert.equal(names.targetsOf.get(call.expr)!.length, 2);
    refused('class A { method m { $x } field $x; }', '$x is not declared: my $x', 1, 22);
    refused('class A { field $x; } class B :isa(A) { method m { $x } }', '$x is not declared: my $x', 1, 52);
    refused('class P { field $x; method m($x) { 1 } }', '$x declared in a class with a field $x: perl hides the field behind it, in silence (D178, T430); choose another name', 1, 30);
});

test('class methods (D323): where they are called, and what they see', () => {
    const head = "use v5.42;\nuse experimental 'class';\n";
    refused(`${head}class P { method m { 1 } }\nP->m;`, 'P->m: m is a method, called on an object; perl dies "Cannot invoke method "m" on a non-instance" (T411, D323)', 4, 4);
    refused(`${head}class P { sub of ($c) { 1 } }\nP->new->of;`, "->of: of is a class method, called on a class's name, NAME->of(...), on __CLASS__ in a method, or on a class method's first parameter (D323); perl would hand it whatever stands before the arrow", 4, 9);
    refused(`${head}class P { sub of ($c) { 1 } }\nP->nope;`, `P->nope: no class of the program has a class method called nope, and perl dies "Can't locate object method" (D323)`, 4, 4);
    refused(`${head}class P { field $n = 1; sub of ($c) { $n } }`, 'the field $n in a class method: it is called on a class, and has no object; perl does not compile it, "Field $n is not accessible outside a method" (D323)', 3, 39);
    refused(`${head}class P { sub of ($c) { $self } }`, '$self in a class method: it is called on a class, and has no object; perl does not compile it (D323)', 3, 25);
    refused(`${head}class P { sub of ($c) { __CLASS__ } }`, "__CLASS__ in a class method: perl does not compile it there; its first parameter is the class's name (D323)", 3, 25);
    refused(`${head}class P { sub of ($c) { my $d = $c; $d->new } }`, "$d->new: new is called on a class's name (D173): NAME->new(...), __CLASS__->new(...) in a method, or $c->new(...) on a class method's first parameter (D323)", 3, 37);
    refused(`${head}class P { sub size ($c) { 1 } }\nclass Q { method size { 2 } }`, 'sub size: a class method with the name of a method of the program\'s (D323): perl makes the two one sub in a class, and the language cannot tell at $x->size an object from a class\'s name', 3, 15);
    refused(`${head}class P { sub length ($c) { 1 } }`, "sub length: a class method named for a word of perl's, which perl warns is an ambiguous call wherever the class uses the word (D21, T28, D323)", 3, 15);
    refused(`${head}class P { sub of ($c) { 1 } sub go ($c) { of() } }`, 'of(...) in a class: perl calls the class method P::of as a sub, with no class first (D178, D323); call it on the class, P->of(...)', 3, 43);
    refused(`${head}class P { sub w ($c) { $c->SUPER::w } }`, "->SUPER::w on a class method's first parameter: not in the language (D323)", 3, 28);
});

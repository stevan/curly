// The types (step 25a; D365 to D372): annotations on scalar variables,
// parameters, fields and returns, checked over the tree. A type refuses or
// faults, and does nothing else: this pass refuses, and says where the
// generated C tests a value as the program runs. It changes no meaning,
// and a program with no annotation gets nothing from it.
//
// Every expression has a type worked out from the tree (`typeOf`): a
// literal's, an operator's or a builtin's result (names.ts's rows), a
// typed variable's, a typed sub's return, `Class->new`'s, and `Any` for
// everything else. A value of type S reaching a place declared T (D368):
//
//   S <: T                      accepted; nothing to test
//   S is Any, or a Num into     accepted, and the place is tested as the
//   an Int                      program runs
//   anything else               refused, both types named
//
// The places are every way the language writes a scalar variable or
// leaves a sub, which the review of the proposal found the first text had
// half of (T942 to T955):
//
//   an assignment, `=` and `OP=`     the variable, after the store
//   `++`, `--`, `s///`, `tr`         the variable, after
//   a list assignment                each typed target, after: a value
//                                    that is not there is undef (T943)
//   a `for my T $v`                  the variable, each time round
//   a parameter                      in the sub, as it is entered (T952)
//   a field                          as the object is made
//   a `returns T` sub                what it gives back, at its one way
//                                    out, wherever it is called (T951)
//   a store through an undef one     the variable, where the container
//                                    is made in it (T956)
//
// A container is another matter (step 25b; D374 to D380). It is written
// through any reference to it, so its writes are not in the tree to be
// found: it carries a stamp, what its elements may be, which the runtime
// holds every store to. This pass says which declarations have one
// (`stamps`), and refuses, for the programmer and not for soundness, a
// plain value written where it cannot go (D379). An element is of its
// type or undef (D375), so a read of one is a `Maybe[T]`; and a read
// written at a typed place is tested there and not refused (D376).
//
// And a reference to one (step 25b-ii; D377, D382): `ArrayRef[T]` is a
// reference to a container whose stamp is `T`, exactly, so `\@ints` is one
// and an `Int` array's is no `ArrayRef[Num]`. A reference whose stamp is
// not known here is tested as the program runs, by reading the stamp. A
// `[ ... ]` written at such a place (`expect`) is made with the stamp
// (`made`), and is of the place's type.
//
// A type is the value's tag (D367), so each test is a mask of tags, or
// `isa` for a class's name; nothing is converted.
//
// What is not trusted. A typed variable read in a named sub or a method
// that does not declare it reads as `Any`: such a sub is compiled before
// anything runs and can be called before the variable's `my` has, when
// perl hands it undef (T942). And a test is made even where S <: T, marked
// `proven`: the runtime makes it under CURLY_TYPE_CHECK_ALL, where its
// failing is this pass's bug and not the program's. Step 26 takes the
// proven ones away.
import { refuse } from './errors.ts';
import type { Expr, My, Pos, Program, Stmt, Sub, TypeAnn } from './ast.ts';
import type { Resolution } from './resolver.ts';
import { NAMES, RESULTS, TYPE_NAMES, infixOp } from './names.ts';
import { behind, readsLine } from './shapes.ts';

// A type. `handle` and `sref` are what an `open` makes and what `\$x` is:
// no annotation names them, and they are under `Any` alone. `undef` is
// the type of `undef`, and `none` of what gives nothing back, a `die`.
type Atom = 'int' | 'num' | 'str' | 'bool' | 'any' | 'undef' | 'none' | 'aref' | 'href' | 'code' | 'handle';
// `refof` is `ArrayRef[T]` or `HashRef[T]` (step 25b-ii, D377): a reference
// to a container whose stamp is `of`, exactly.
export type Type = { k: Atom } | { k: 'class'; cls: number; role: boolean } | { k: 'maybe'; of: Type } | { k: 'refof'; hash: boolean; of: Type };

// What the C tests: `mask`, the tags the place may hold, by their numbers
// in rt.h; `cls`, for a class's or a role's name, the class whose slot
// holds it, tested as `isa` or `does` is; `shown`, the type as written;
// `what`, the place, for the fault. `proven`: the checker says it cannot
// fail.
// `ref` (step 25b-ii, D377): the place holds a reference to an array or a
// hash whose stamp is `mask` and `cls`, exactly, and `undef` says a
// `Maybe` of one, which undef passes.
export type Test = { mask: readonly string[]; cls?: number; role?: boolean; shown: string; what: string; proven: boolean; ref?: 'array' | 'hash'; undef?: boolean };
export type Types = {
    // After this expression, test these variables.
    after: ReadonlyMap<Expr, readonly { node: Expr; test: Test }[]>;
    // A parameter's, a field's or a loop variable's declaration.
    decls: ReadonlyMap<My, Test>;
    // A sub with `returns`.
    returns: ReadonlyMap<Sub, Test>;
    // Each typed variable, by its declaration's number: a store through
    // one that is undef makes a container in it, `$m->[0] = 1` (T956),
    // which is a write no node of the tree is, so the generator tests the
    // variable where the runtime makes the container.
    vivified: ReadonlyMap<number, Test>;
    // Step 25b (D374): each typed array and hash, by its declaration's
    // number, and what its elements may be: the stamp its block is given
    // as it is made.
    stamps: ReadonlyMap<number, Test>;
    // Step 25b-ii (D377): each `[ ... ]` and `{ ... }` written at a place
    // typed `ArrayRef[T]` or `HashRef[T]`, and the stamp it is made with.
    made: ReadonlyMap<Expr, Test>;
    // Step 25c (D383): each call the checker gave its method's declared
    // type, which D385 makes true of whichever method runs. Proven: made
    // under CURLY_TYPE_CHECK_ALL alone, where one value is wanted of it.
    calls: ReadonlyMap<Expr, Test>;
};

const ATOMS: ReadonlyMap<string, Atom> = new Map([['Int', 'int'], ['Num', 'num'], ['Str', 'str'], ['Bool', 'bool'], ['Any', 'any'], ['ArrayRef', 'aref'], ['HashRef', 'href'], ['CodeRef', 'code']]);
const ANY: Type = { k: 'any' };
const atom = (k: Atom): Type => ({ k });

export const typecheck = (program: Program, names: Resolution): Resolution => {
    const after = new Map<Expr, { node: Expr; test: Test }[]>();
    const decls = new Map<My, Test>();
    const returns = new Map<Sub, Test>();

    const show = (t: Type): string => (t.k === 'maybe' ? `Maybe[${show(t.of)}]` : t.k === 'refof' ? `${t.hash ? 'HashRef' : 'ArrayRef'}[${show(t.of)}]` : t.k === 'class' ? names.classes[t.cls]!.role ?? names.classes[t.cls]!.name
        : t.k === 'undef' ? 'undef' : t.k === 'none' ? 'nothing' : t.k === 'handle' ? 'a file handle'
        : [...ATOMS].find(([, k]) => k === t.k)![0]);

    // What an annotation means (D366).
    // `element`: the type of what a named container holds, `my T @a`.
    const resolveType = (a: TypeAnn, inner = false, element = false): Type => {
        if (a.name === 'Maybe') {
            if (a.arg === undefined) return refuse('Maybe takes the type it may be, Maybe[Int] (D366)', a.pos);
            if (inner) return refuse('Maybe[Maybe[...]]: one Maybe says a value may be undef (D366)', a.pos);
            if (a.arg.name === 'Any') return refuse('Maybe[Any]: Any holds undef already (D366)', a.pos);
            return { k: 'maybe', of: resolveType(a.arg, true) };
        }
        if (a.arg !== undefined && (a.name === 'ArrayRef' || a.name === 'HashRef')) {
            // What the container a reference points at holds (D377): one of
            // an element's types, with nothing inside it (D379), and no
            // Maybe, an element being of its type or undef already (D375).
            const what = a.name === 'ArrayRef' ? 'array' : 'hash';
            if (element) return refuse(`${a.name}[${a.arg.name}] as the type of an element: no type inside a type yet (D379); ${a.name} alone says each is a reference to ${what === 'array' ? 'an array' : 'a hash'}`, a.pos);
            if (a.arg.name === 'Maybe') return refuse(`${a.name}[Maybe[...]]: an element of a typed ${what} is of its type or undef already (D375); write the type alone`, a.arg.pos);
            if (a.arg.arg !== undefined) return refuse(`${a.name}[${a.arg.name}[...]]: no type inside a type yet (D379); ${a.name}[${a.arg.name}] says each is a reference`, a.arg.pos);
            const of = resolveType(a.arg, true);
            // (`ArrayRef[Any]` is `ArrayRef`, and asks nothing of the stamp.)
            return of.k === 'any' ? atom(a.name === 'ArrayRef' ? 'aref' : 'href') : { k: 'refof', hash: a.name === 'HashRef', of };
        }
        if (a.arg !== undefined) {
            return refuse(TYPE_NAMES.has(a.name) ? `${a.name}[${a.arg.name}]: ${a.name} holds nothing a type says; Maybe, ArrayRef and HashRef alone take a type in brackets (D366, D377)` : `${a.name}[...]: Maybe, ArrayRef and HashRef alone take a type in brackets (D366, D377)`, a.pos);
        }
        const k = ATOMS.get(a.name);
        if (k !== undefined) return atom(k);
        const role = names.roleOf.get(a.name);
        if (role !== undefined) return { k: 'class', cls: role, role: true };
        const cls = names.classOf.get(a.name);
        if (cls !== undefined) return { k: 'class', cls, role: false };
        return refuse(`the type ${a.name}: the types are Int, Num, Str, Bool, Any, Maybe[T], ArrayRef, HashRef, CodeRef, ArrayRef[T], HashRef[T], and the name of a class or a role of the program (D366), and no class or role is called ${a.name}`, a.pos);
    };

    // Every role a class does, its parents' too.
    const doesRole = (cls: number, role: number): boolean => {
        for (let c = cls; c >= 0; c = names.classes[c]!.parent) if (c === role || names.classes[c]!.does.includes(role)) return true;
        return false;
    };
    const same = (a: Type, b: Type): boolean => a.k === b.k && (a.k === 'class' ? b.k === 'class' && a.cls === b.cls && a.role === b.role
        : a.k === 'maybe' ? b.k === 'maybe' && same(a.of, b.of) : a.k === 'refof' ? b.k === 'refof' && a.hash === b.hash && same(a.of, b.of) : true);
    const REPR: Readonly<Record<string, Atom>> = { ARRAY: 'aref', HASH: 'href', CODE: 'code' };
    // S <: T (D366): `Int <: Num <: Str`; a class under its parents and
    // the roles it does, and with a representation under what it is made
    // of (T954); `T <: Maybe[T]`; everything under `Any`.
    const sub = (s: Type, t: Type): boolean => {
        if (t.k === 'any' || s.k === 'none') return true;
        if (t.k === 'maybe') return s.k === 'undef' || sub(s.k === 'maybe' ? s.of : s, t.of);
        if (s.k === 'maybe' || s.k === 'any') return false;
        // A reference's type is the stamp of what it points at, exactly
        // (D377): an `ArrayRef[Int]` is no `ArrayRef[Num]`, and is an
        // `ArrayRef`.
        if (t.k === 'refof') return s.k === 'refof' && s.hash === t.hash && same(s.of, t.of);
        if (s.k === 'refof') return t.k === (s.hash ? 'href' : 'aref');
        if (s.k === 'class') {
            if (t.k === 'class') {
                if (t.role) return doesRole(s.cls, t.cls);
                if (s.role) return false;
                for (let c = s.cls; c >= 0; c = names.classes[c]!.parent) if (c === t.cls) return true;
                return false;
            }
            const repr = s.role ? undefined : names.classes[s.cls]!.repr;
            return repr !== undefined && REPR[repr] === t.k;
        }
        if (t.k === 'class') return false;
        if (s.k === t.k) return true;
        return (s.k === 'int' && (t.k === 'num' || t.k === 'str')) || (s.k === 'num' && t.k === 'str');
    };
    // The least type that holds both, or `Any`: what `?:`, `&&` and `||`
    // give, each being one of its operands (T953).
    const join = (a: Type, b: Type): Type => {
        if (sub(a, b)) return b;
        if (sub(b, a)) return a;
        if (a.k === 'undef') return maybe(b);
        if (b.k === 'undef') return maybe(a);
        if (a.k === 'maybe' || b.k === 'maybe') return maybe(join(a.k === 'maybe' ? a.of : a, b.k === 'maybe' ? b.of : b));
        return ANY;
    };
    const maybe = (t: Type): Type => (t.k === 'any' || t.k === 'maybe' || t.k === 'undef' ? t : t.k === 'none' ? atom('undef') : { k: 'maybe', of: t });
    // A type less undef: what `//` makes of its left side.
    const defined = (t: Type): Type => (t.k === 'maybe' ? t.of : t.k === 'undef' ? atom('none') : t);
    const numeric = (t: Type): boolean => t.k === 'int' || t.k === 'bool';

    const TAGS: Readonly<Record<string, readonly string[]>> = {
        int: ['INT'], num: ['INT', 'NUM'], str: ['INT', 'NUM', 'STR'], bool: ['BOOL'], undef: ['UNDEF'],
        aref: ['AREF'], href: ['HREF'], code: ['CODE', 'FN'], handle: ['GLOB'],
        any: ['INT', 'NUM', 'STR', 'UNDEF', 'BOOL', 'AREF', 'HREF', 'SREF', 'CODE', 'FN', 'OBJ', 'GLOB'],
    };
    const testOf = (t: Type, what: string, proven: boolean): Test => {
        const inner = t.k === 'maybe' ? t.of : t;
        const undef = t.k === 'maybe' ? ['UNDEF'] : [];
        if (inner.k === 'refof') {
            const of = testOf(inner.of, what, proven);
            return { ...of, shown: show(t), ref: inner.hash ? 'hash' : 'array', undef: t.k === 'maybe' };
        }
        if (inner.k === 'class') return { mask: undef, cls: inner.cls, role: inner.role, shown: show(t), what, proven };
        if (inner.k === 'maybe') throw new Error('a Maybe inside a Maybe');
        return { mask: [...TAGS[inner.k]!, ...undef], shown: show(t), what, proven };
    };

    // The three judgements (D368). True when nothing can go wrong.
    const judge = (s: Type, t: Type, what: string, at: Pos, more = ''): boolean => {
        if (sub(s, t)) return true;
        if (s.k === 'any') return false;
        const into = t.k === 'maybe' ? t.of : t;
        // The one narrowing that has no spelling: `int` gives a Num past
        // the Ints (T947).
        if (s.k === 'num' && into.k === 'int') return false;
        // And a reference whose container's type is not known as it
        // compiles: the stamp is asked as the program runs (D377).
        if (into.k === 'refof' && s.k === (into.hash ? 'href' : 'aref')) return false;
        const hint = s.k === 'refof' && into.k === 'refof' && s.hash === into.hash ? `: a reference's type is its ${s.hash ? 'hash' : 'array'}'s, exactly (D377); a copy is made with this type where ${s.hash ? '{ %$x }' : '[ @$x ]'} is written straight at a place of it, my ${show(into)} $copy = ${s.hash ? '{ %$x }' : '[ @$x ]'}, each ${s.hash ? 'value' : 'element'} tested as it is stored`
            : s.k === 'maybe' && sub(s.of, t) ? `: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives ${show(s.of)}`
            : (s.k === 'str' || s.k === 'maybe' && s.of.k === 'str') && (into.k === 'num' || into.k === 'int') ? ': a string is made a number by + 0, and a whole one by int(...)'
            : into.k === 'bool' ? ': the Bools are true and false, and what a comparison, ! or defined gives'
            : s.k === 'bool' ? ': a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0'
            : '';
        return refuse(`${what} is ${show(t)}, and this is ${s.k === 'undef' || s.k === 'none' || s.k === 'handle' ? show(s) : `${/^[AEIOU]/.test(show(s)) ? 'an' : 'a'} ${show(s)}`}${hint}${more} (D368)`, at);
    };

    // Each typed declaration, by its number.
    const declared = new Map<number, Type>();
    // (`Any` is what a variable with no annotation is: it is checked that
    // it is written rightly, and is then no typed place.)
    for (const [node, id] of names.of) {
        if (node.kind !== 'my' || node.type === undefined) continue;
        const type = resolveType(node.type);
        if (type.k !== 'any') declared.set(id, type);
    }

    // Each typed array and hash, by its number, and its elements' type
    // (D374). `Maybe[T]` says nothing there that `T` does not: an element
    // is of its type or undef (D375). `Any` is no stamp at all.
    const elements = new Map<number, Type>();
    for (const [node, id] of names.of) {
        if (node.kind !== 'myarray' || node.type === undefined) continue;
        const said = `${node.hash ? '%' : '@'}${node.name}`;
        if (node.type.name === 'Maybe') refuse(`my Maybe[...] ${said}: an element of a typed ${node.hash ? 'hash' : 'array'} is of its type or undef already (D375); write the type alone`, node.type.pos);
        const type = resolveType(node.type, false, true);
        if (type.k !== 'any') elements.set(id, type);
    }
    const container = (id: number): string => `${names.isHash[id] ? '%' : '@'}${names.names[id]}`;
    // The typed container a node names, if it names one: an element, a
    // builtin on an array or a hash, the container itself.
    const typedIn = (e: Expr): { id: number; type: Type } | undefined => {
        if (e.kind !== 'elem' && e.kind !== 'array' && e.kind !== 'myarray' && !((e.kind === 'arrayop' || e.kind === 'hashop') && e.deref === undefined && (e.kind !== 'hashop' || e.chain === undefined))) return undefined;
        const id = names.of.get(e);
        const type = id === undefined ? undefined : elements.get(id);
        return type === undefined ? undefined : { id: id!, type };
    };
    // A read of an element, written where it stands with nothing round it
    // (D376): `$a[$i]`, `pop @a`, `shift @a`, `delete $h{$k}`.
    const direct = (in_: Expr): boolean => {
        const e = behind(in_);
        return typedIn(e) !== undefined && (e.kind === 'elem' || (e.kind === 'arrayop' && (e.op === 'pop' || e.op === 'shift')) || (e.kind === 'hashop' && e.op === 'delete' && e.keys === undefined));
    };
    // A value reaching a typed place: D368's three judgements, but that a
    // direct read of an element, a `Maybe[T]`, is tested at a `T` and not
    // refused (D376). Through `?:` or `||` it is a Maybe like any other
    // (T958).
    const reaches = (e: Expr, s: Type, t: Type, what: string, at: Pos): boolean => {
        if (direct(e) && s.k === 'maybe' && !sub(s, t)) { judge(s.of, t, what, at); return false; }
        // (A field, and a variable a sub writes, are narrowed by no test,
        // D391, D392: say so, a test in sight or not.)
        const v = behind(e);
        const id = v.kind === 'var' ? names.of.get(v) : undefined;
        const why = id === undefined || s.k !== 'maybe' ? ''
            : names.fieldOf.has(id) ? `; no test narrows a field, which any method may write (D392): take it into a my of this block and test that`
            : foreign.has(id) ? `; no test narrows ${sigil(id)}, which a sub, a method or a default writes (D391): take it into a variable of this block's own` : '';
        return judge(s, t, what, at, why);
    };
    // A plain value written into a typed container where it cannot go
    // (D379): refused, for the programmer; the runtime tests every store.
    const stored = (e: Expr, s: Type, into: { id?: number; type: Type; said?: string }): void => {
        // (Undef is in every container's type, D375.)
        judge(s.k === 'undef' ? atom('none') : s.k === 'maybe' ? s.of : s, into.type, `an element of ${into.said ?? container(into.id!)}`, e.pos);
    };
    // Step 25b-ii (D377): `[ ... ]` or `{ ... }` written at a place typed
    // `ArrayRef[T]` or `HashRef[T]` is made with the stamp `T`, each
    // element tested as it is stored. `expect` is called of a value before
    // it is read, where it is written at a typed place and nowhere else:
    // an assignment's right side, a default, an argument of a sub called
    // by name, what a sub with `returns` gives back.
    const expected = new Map<Expr, Type & { k: 'refof' }>();
    const expect = (in_: Expr, t: Type): void => {
        const e = behind(in_);
        const into = t.k === 'maybe' ? t.of : t;
        if (e.kind === 'anon' && into.k === 'refof' && (e.hash === true) === into.hash) expected.set(e, into);
    };
    const plainItem = (x: Expr): boolean => x.kind === 'int' || x.kind === 'num' || x.kind === 'str' || x.kind === 'interp' || x.kind === 'var' || x.kind === 'constant';

    const fnOf = new Map<Sub, number>(names.subs.map((s, k) => [s, k + 1]));
    // `self` (step 25c, D383): the `$self` of the method being read, and
    // what it is of, the class its method is written in or the role.
    // `narrow` (step 25d, D391 to D395): the typed variables a test has
    // given a narrower type, where the statement being read stands.
    type Narrow = ReadonlyMap<number, Type>;
    type Ctx = { fn: number; root?: number; returns?: Type; sub?: Sub; self?: { id: number; type: Type }; narrow?: Narrow };

    // Whether a variable was declared in the named sub being read, or with
    // none round it in the file's own statements: where its `my` has run
    // by the time it is read (T942). A field's has, by the time a method
    // runs.
    const inside = (id: number, ctx: Ctx): boolean => {
        if (names.fieldOf.has(id) || ctx.root === undefined) return true;
        for (let f = ctx.fn; ; f = names.parents[f]!) {
            if (names.owner[id] === f) return true;
            if (f === ctx.root || f === 0 || f === undefined) return false;
        }
    };
    const sigil = (id: number): string => `$${names.names[id]}`;
    const mark = (at: Expr, node: Expr, test: Test): void => { after.set(at, [...(after.get(at) ?? []), { node, test }]); };
    // The typed scalar variable a node is, if it is one.
    const typedVar = (e: Expr): { id: number; type: Type } | undefined => {
        if (e.kind !== 'var' && e.kind !== 'my') return undefined;
        const id = names.of.get(e);
        const type = id === undefined ? undefined : declared.get(id);
        return type === undefined ? undefined : { id: id!, type };
    };

    // A row of names.ts, of these operand types.
    const row = (code: string | undefined, args: readonly Type[]): Type => {
        switch (code) {
        case 'Int': return atom('int');
        case 'Num': return atom('num');
        case 'Str': return atom('str');
        case 'Bool': return atom('bool');
        case 'None': return atom('none');
        case 'Handle': return atom('handle');
        case 'MaybeStr': return maybe(atom('str'));
        case 'MaybeInt': return maybe(atom('int'));
        // `+ - *`: whole numbers of two Ints, or the overflow's fault (D23).
        case 'arith': return args.every(numeric) ? atom('int') : atom('num');
        case 'same': return args[0] ?? ANY;
        // `length` of undef is undef (T948).
        case 'length': return args[0] !== undefined && args[0].k !== 'any' && args[0].k !== 'maybe' && args[0].k !== 'undef' ? atom('int') : maybe(atom('int'));
        case 'either': return join(args[0]!, args[1]!);
        case 'orelse': return join(defined(args[0]!), args[1]!);
        default: return ANY;
        }
    };

    // ---- step 25c (D383 to D388): methods.
    //
    // What a method says of itself: what it returns and what it takes.
    // A typed scalar field's reader is a method of no parameters returning
    // the field's type, and its writer one that takes it; an array's or a
    // hash's reader gives a list (T965). A requirement says what it
    // returns and nothing else (D388).
    type Place = { type: Type; soft: boolean; what: string };
    type Sig = { ret?: Type; gives?: 'a list' | 'its object'; params: readonly (Place | 'free' | 'nameless' | 'slurpy')[]; bare: boolean };
    const sigs = new Map<Sub, Sig>();
    const methodSaid = (m: Sub): string => `${m.method!.origin ?? m.method!.cls}->${m.name}`;
    const sigOf = (m: Sub): Sig => {
        const known = sigs.get(m);
        if (known !== undefined) return known;
        const how = m.method?.how;
        const field = m.method?.field;
        const fieldType = field !== undefined && field.var.kind === 'my' ? typedVar(field.var) : undefined;
        const fieldSaid = field === undefined ? '' : `the field $${field.var.name} of ${field.origin ?? m.method!.cls}`;
        const soft = (op: string | undefined): boolean => op === '//=' || op === '||=';
        let sig: Sig;
        if (how === 'reader') sig = field!.var.kind === 'my' ? { ...(fieldType ? { ret: fieldType.type } : {}), params: [], bare: false } : { gives: 'a list', params: [], bare: false };
        else if (how === 'writer') sig = { gives: 'its object', params: field!.var.kind !== 'my' ? ['slurpy'] : [fieldType ? { type: fieldType.type, soft: false, what: fieldSaid } : 'free'], bare: false };
        else {
            const ret = m.returns === undefined ? undefined : resolveType(m.returns);
            sig = {
                ...(ret !== undefined && ret.k !== 'any' ? { ret } : {}),
                params: m.params.map(p => {
                    if (p.slurpy) return 'slurpy';
                    if (p.my === undefined) return 'nameless';
                    const t = typedVar(p.my);
                    return t === undefined ? 'free' : { type: t.type, soft: soft(p.op), what: `the parameter ${sigil(t.id)} of ${methodSaid(m)}` };
                }),
                bare: m.method?.bare === true,
            };
        }
        sigs.set(m, sig);
        return sig;
    };
    const methodOf = (c: number, name: string): Sub | undefined => {
        const fn = names.classes[c]!.table.get(name);
        return fn === undefined ? undefined : names.subs[fn - 1];
    };
    // Every role a class or a role does itself, its roles' own among them
    // (compose.ts names them all); a role's class does the role, which is
    // no role above it.
    const rolesOf = (c: number): number[] => names.classes[c]!.does.filter(r => r !== c);
    const requirementOf = (r: number, name: string): Sub | undefined => {
        for (const k of [r, ...rolesOf(r)]) {
            const found = names.classes[k]!.decl.requires?.find(q => q.name === name);
            if (found !== undefined) return found;
        }
        return undefined;
    };
    const ownerSaid = (c: number): string => (names.classes[c]!.role !== undefined ? `role ${names.classes[c]!.role}` : `class ${names.classes[c]!.name}`);
    const listed = (xs: readonly string[]): string => (xs.length <= 1 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs.at(-1)}`);
    const an = (t: Type): string => `${/^[AEIOU]/.test(show(t)) ? 'an' : 'a'} ${show(t)}`;

    // D385: for every class, and everything it is under, the method the
    // class ends with, for each name that one declares a type for, keeps
    // to that declaration, whoever wrote it (T964 to T966).
    const keeps = (c: number, name: string, mine: Sub, decl: Sub): void => {
        const info = names.classes[c]!;
        const has = sigOf(mine);
        const says = sigOf(decl);
        const required = decl.method!.how === 'required';
        const kind = (m: Sub): string => (m.method!.how === 'reader' ? 'reader' : m.method!.how === 'writer' ? 'writer' : 'method');
        const whence = mine.method!.origin !== undefined ? `role ${mine.method!.origin}'s` : mine.method!.cls === info.name ? 'its own' : `class ${mine.method!.cls}'s`;
        const what = `${ownerSaid(c)}: the ${kind(mine)} ${name}, ${whence},`;
        // (Named by who wrote it, which a class it reached through says
        // nothing of.)
        const theirs = required ? `role ${decl.method!.cls}'s required ${name}` : `${decl.method!.origin !== undefined ? `role ${decl.method!.origin}` : `class ${decl.method!.cls}`}'s ${name}`;
        // Its own writing is where to mend it; anything else, the class.
        const at = mine.method!.origin === undefined && mine.method!.cls === info.name && info.decl.body.includes(mine) ? mine.named : info.decl.named;
        if (says.ret !== undefined) {
            if (has.ret === undefined) refuse(`${what} ${has.gives !== undefined ? `gives ${has.gives}` : 'has no returns'}, and ${theirs} returns ${show(says.ret)}: what a class ends with keeps to every declaration it is under (D385); ${has.gives !== undefined ? `give ${info.role ?? info.name} a method of its own that returns` : mine.method!.how === 'reader' ? `give the field $${mine.method!.field!.var.name} the type` : 'write returns'} ${show(says.ret)}, or a type under it`, at);
            else if (!sub(has.ret, says.ret)) refuse(`${what} returns ${show(has.ret)}, and ${theirs} returns ${show(says.ret)}: what a class ends with returns the declared type or one under it (D385)`, at);
        }
        says.params.forEach((p, k) => {
            if (typeof p === 'string') return;
            const q = has.bare ? 'bare' : has.params.slice(0, k).includes('slurpy') ? 'slurpy' : has.params[k];
            if (q !== undefined && typeof q !== 'string' && same(q.type, p.type)) return;
            const got = q === undefined ? 'has no such parameter' : q === 'bare' ? 'has no signature' : q === 'slurpy' ? 'takes a slurpy parameter there' : q === 'nameless' ? 'has no name for it'
                : q === 'free' ? 'gives it no type' : `takes ${an(q.type)} there`;
            refuse(`${what} ${got}, and ${theirs} takes ${an(p.type)} as parameter ${k + 1}: a parameter's type is the declaration's, exactly (D385)`, at);
        });
    };
    names.classes.forEach((info, c) => {
        // Its parent and the roles it does itself: what is above those the
        // parent keeps to already, and a type is only ever added or made
        // narrower on the way down.
        const unders: number[] = [...(info.parent >= 0 ? [info.parent] : []), ...rolesOf(c)];
        for (const u of unders) {
            const declared = [...names.classes[u]!.table].map(([name, fn]) => [name, names.subs[fn - 1]!] as const);
            for (const [name, decl] of [...declared, ...(names.classes[u]!.decl.requires ?? []).map(q => [q.name, q] as const)]) {
                const mine = methodOf(c, name);
                if (mine !== undefined && mine !== decl) keeps(c, name, mine, decl);
            }
        }
    });

    // `$self` (D383): of the class its method is written in, and in a
    // role's method of the role, whatever class does it.
    const selfOfMethod = (s: Sub, fn: number): { id: number; type: Type } | undefined => {
        const id = names.selfOf[fn];
        if (s.method === undefined || id === undefined) return undefined;
        const role = names.roleOf.get(s.method.origin ?? s.method.cls);
        const cls = names.classOf.get(s.method.cls);
        return role !== undefined ? { id, type: { k: 'class', cls: role, role: true } } : cls !== undefined ? { id, type: { k: 'class', cls, role: false } } : undefined;
    };
    // The types nobody wrote (D384, T969): what `Class->new(...)` gives.
    const unwritten = new WeakSet<Type>();
    const calls = new Map<Expr, Test>();
    // Arguments held where a call is written (D373.4, D386): each, while
    // every one before it is one plain value, reaches a place the checker
    // knows. A `[ ... ]` there is made with the place's stamp; a plain
    // value that cannot fit is refused, but at a `//=` or `||=` place,
    // which takes undef and false for its default's sake.
    const held = (args: readonly Expr[], ctx: Ctx, places: readonly (Place | undefined)[]): void => {
        const reach = (then: (k: number, p: Place) => void): void => {
            for (let k = 0; k < args.length && k < places.length && oneValue(args[k]!); k++) if (places[k] !== undefined) then(k, places[k]!);
        };
        reach((k, p) => expect(args[k]!, p.type));
        const types = args.map(a => typeOf(a, ctx));
        reach((k, p) => { if (!p.soft) reaches(args[k]!, types[k]!, p.type, p.what, args[k]!.pos); });
    };
    const placesOf = (sig: Sig, from = 0): (Place | undefined)[] => {
        const out: (Place | undefined)[] = [];
        for (const p of sig.params.slice(from)) out.push(typeof p === 'string' ? undefined : p);
        return out;
    };
    // A call of a method the checker knows: its arguments, and its type.
    const called = (e: Expr, args: readonly Expr[], ctx: Ctx, decl: Sub, from = 0): Type => {
        const sig = sigOf(decl);
        held(args, ctx, placesOf(sig, from));
        if (sig.ret === undefined) return ANY;
        calls.set(e, testOf(sig.ret, `what ${methodSaid(decl)} returns`, true));
        return sig.ret;
    };

    // ---- step 25d (D391 to D397): narrowing.
    //
    // A test gives a typed variable a narrower type in a region of the
    // tree. No order inside an expression is reasoned about (T970 to
    // T972): a test, an arm or a statement has a write of the variable
    // somewhere in it or has none, and only what has none is narrowed,
    // but for the right side of a plain assignment to the variable and
    // `defined` of an assignment to it.
    const NOTHING: Narrow = new Map();
    const merged = (a: Narrow | undefined, b: Narrow): Narrow => (b.size === 0 ? a ?? NOTHING : new Map([...(a ?? NOTHING), ...b]));
    const without = (a: Narrow, id: number): Narrow => new Map([...a].filter(([k]) => k !== id));
    // Every node under one, a sub's own left out when `at` says so.
    const scan = (n: unknown, at: (node: { kind: string }) => boolean): void => {
        if (Array.isArray(n)) { n.forEach(x => scan(x, at)); return; }
        if (typeof n !== 'object' || n === null) return;
        if (typeof (n as { kind?: unknown }).kind === 'string' && !at(n as { kind: string })) return;
        for (const [k, v] of Object.entries(n)) if (k !== 'pos' && k !== 'named' && k !== 'end') scan(v, at);
    };
    // The scalar variables a node writes by itself: every place 25a tests
    // a variable after (D368). `undef $v`, `chomp` and `substr` of four
    // are assignments to the parser.
    const writtenBy = (n: { kind: string }): number[] => {
        const e = n as Expr;
        const ids = (xs: readonly Expr[]): number[] => xs.flatMap(x => (x.kind === 'var' || x.kind === 'my' ? [names.of.get(x)!] : []));
        if (e.kind === 'assign' || e.kind === 'step') return ids([e.target]);
        if (e.kind === 'listassign') return ids(e.targets);
        if ((e.kind === 'subst' && !e.copy) || (e.kind === 'trans' && e.table.mode === 'change')) return ids([behind(e.subject)]);
        return [];
    };
    // The writes of each variable under a node, the block of a `map`, a
    // `grep` or a `sort` among them, which runs where it stands. (And a
    // sub's written there: a variable one writes is narrowed nowhere.)
    const writesIn = (n: unknown): Map<number, object[]> => {
        const out = new Map<number, object[]>();
        scan(n, node => {
            for (const id of writtenBy(node)) out.set(id, [...(out.get(id) ?? []), node]);
            return true;
        });
        return out;
    };
    // D391: a variable some write of which is not in the statements of the
    // function that declares it, a sub's, a method's, a signature's
    // default's, an ADJUST's, a field's initialiser's (T973). It is never
    // narrowed.
    const foreign = new Set<number>();
    {
        const read = (n: unknown, fn: number): void => scan(n, node => {
            if (node.kind === 'sub') { readSub(node as Sub); return false; }
            if (node.kind === 'anonsub') { readSub((node as Expr & { kind: 'anonsub' }).sub); return false; }
            if (node.kind === 'class') { read({ ...node, kind: undefined }, -1); return false; }
            for (const id of writtenBy(node)) if (names.owner[id] !== fn) foreign.add(id);
            return true;
        });
        const readSub = (s: Sub): void => read([s.params, s.body], fnOf.get(s) ?? -1);
        read(program.body, 0);
    }
    const narrowable = (id: number, ctx: Ctx): boolean => declared.has(id) && !foreign.has(id) && names.owner[id] === ctx.fn && !names.fieldOf.has(id);
    // A region that is an expression: narrowed only of the variables it
    // has no write of (T971).
    const region = (ctx: Ctx, says: Narrow, e: Expr): Ctx => {
        if (says.size === 0) return ctx;
        const written = writesIn(e);
        return { ...ctx, narrow: merged(ctx.narrow, new Map([...says].filter(([id]) => !written.has(id)))) };
    };
    // What a test says of each variable when it is true and when it is
    // false (D393), read from the tree and from nothing else. A test with
    // a write of a variable says nothing of it (T970), `defined($v = E)`
    // apart, where the write is done before the test is made.
    type Facts = { t: Narrow; f: Narrow };
    const REFS: ReadonlySet<string> = new Set(['class', 'aref', 'href', 'code', 'refof']);
    const factsOf = (test: Expr, ctx: Ctx): Facts => {
        const assigned = new Set<object>();
        const one = (id: number, to: (cur: Type) => Type | undefined, env: Narrow): Narrow => {
            if (!narrowable(id, ctx)) return NOTHING;
            const got = to(env.get(id) ?? declared.get(id)!);
            return got === undefined ? NOTHING : new Map([[id, got]]);
        };
        const of = (in_: Expr, env: Narrow): Facts => {
            const e = behind(in_);
            if (e.kind === 'unary' && (e.op === '!' || e.op === 'not')) { const x = of(e.operand, env); return { t: x.f, f: x.t }; }
            if (e.kind === 'apply' && e.name === 'defined' && e.args.length === 1) {
                const x = behind(e.args[0]!);
                const v = x.kind === 'assign' && x.op === '=' && (x.target.kind === 'var' || x.target.kind === 'my') ? x.target : x.kind === 'var' ? x : undefined;
                if (v === undefined) return { t: NOTHING, f: NOTHING };
                if (x.kind === 'assign') assigned.add(x);
                return { t: one(names.of.get(v)!, cur => (cur.k === 'maybe' ? cur.of : undefined), env), f: NOTHING };
            }
            if (e.kind === 'isa' && e.left.kind === 'var') {
                const cls = names.isaOf.get(e);
                const to: Type | undefined = cls === undefined ? undefined : { k: 'class', cls, role: e.does === true };
                return { t: to === undefined ? NOTHING : one(names.of.get(e.left)!, cur => { const base = cur.k === 'maybe' ? cur.of : cur; return base.k === 'class' && sub(to, base) ? to : undefined; }, env), f: NOTHING };
            }
            if (e.kind === 'var') return { t: one(names.of.get(e)!, cur => (cur.k === 'maybe' && REFS.has(cur.of.k) ? cur.of : undefined), env), f: NOTHING };
            // (What the left side says of a variable the right side writes
            // is said of a value that is gone by the time the whole is
            // true: `defined $m && !defined($m = undef)`, T970.)
            if (e.kind === 'binary' && (e.op === '&&' || e.op === 'and' || e.op === '||' || e.op === 'or')) {
                const and = e.op === '&&' || e.op === 'and';
                const written = writesIn(e.right);
                const l = of(e.left, env);
                const before: Narrow = new Map([...(and ? l.t : l.f)].filter(([id]) => !written.has(id)));
                const r = of(e.right, merged(env, before));
                return and ? { t: merged(before, r.t), f: NOTHING } : { t: NOTHING, f: merged(before, r.f) };
            }
            return { t: NOTHING, f: NOTHING };
        };
        const said = of(test, ctx.narrow ?? NOTHING);
        if (said.t.size === 0 && said.f.size === 0) return said;
        const written = writesIn(test);
        const keep = (m: Narrow): Narrow => new Map([...m].filter(([id]) => { const w = written.get(id); return w === undefined || (w.length === 1 && assigned.has(w[0]!)); }));
        return { t: keep(said.t), f: keep(said.f) };
    };
    // A statement that leaves the block it stands in (D394's guard).
    const leaves = (s: Stmt | undefined): boolean => s !== undefined && (s.kind === 'return' || s.kind === 'exit' || (s.kind === 'jump' && (s.name === 'next' || s.name === 'last'))
        || (s.kind === 'do' && behind(s.expr).kind === 'listop' && (behind(s.expr) as Expr & { kind: 'listop' }).op === 'die'));
    // `while (my T $v = <H>)` and `while (defined(my T $v = <H>))` (D396).
    const lineLoops = new Set<Expr>();
    const lineLoop = (test: Expr): Expr | undefined => {
        const b = behind(test);
        const wrapped = b.kind === 'apply' && b.name === 'defined' && b.args.length === 1;
        const a = wrapped ? behind(b.args[0]!) : b;
        if (a.kind !== 'assign' || a.op !== '=' || a.target.kind !== 'my' || behind(a.value).kind !== 'readline') return undefined;
        if (!wrapped && readsLine(test) !== 'assigned') return undefined;
        const t = typedVar(a.target);
        return t === undefined || t.type.k === 'maybe' ? undefined : a;
    };
    // What each `$v //= E` was given (D395).
    const defaults = new Map<Expr, Type>();

    // The statements of a block, in order (D394): a statement that has a
    // write of a narrowed variable anywhere in it is read with the
    // variable as it was declared, and so is everything after it; but a
    // statement that is `$v = E;` or `$v OP= E;`, `E` with no write of
    // `$v`, reads `E` narrowed (T972). What a guard or a `//=` says holds
    // for the statements after it.
    const walkBody = (body: readonly Stmt[], ctx: Ctx): void => {
        let env = ctx.narrow ?? NOTHING;
        for (const s of body) {
            let here = env;
            if (env.size > 0) {
                const written = writesIn(s);
                for (const id of [...env.keys()]) {
                    const w = written.get(id);
                    if (w === undefined) continue;
                    env = without(env, id);
                    const plain = s.kind === 'do' && s.expr.kind === 'assign' && s.expr.target.kind === 'var' && w.length === 1 && w[0] === s.expr;
                    if (!plain) here = without(here, id);
                }
            }
            const more = walkStmt(s, { ...ctx, narrow: here });
            if (more !== undefined && more.size > 0) env = merged(env, more);
        }
    };
    const walkSub = (s: Sub, outer: Ctx): void => {
        const fn = fnOf.get(s);
        if (fn === undefined) throw new Error('a sub the resolver did not number');
        const ret = s.returns === undefined ? undefined : resolveType(s.returns);
        const self = s.anon ? outer.self : selfOfMethod(s, fn);
        const ctx: Ctx = { fn, root: s.anon ? outer.root : fn, ...(ret ? { returns: ret } : {}), sub: s, ...(self ? { self } : {}) };
        const said = s.anon ? 'an anonymous sub' : s.method ? `${s.method.cls}->${s.name}` : s.name;
        for (const p of s.params) {
            const t = p.my === undefined ? undefined : typedVar(p.my);
            if (t !== undefined && p.default !== undefined) expect(p.default, t.type);
            const given = p.default === undefined ? undefined : typeOf(p.default, ctx);
            if (t === undefined) continue;
            if (given !== undefined) judge(given, t.type, `the parameter ${sigil(t.id)} of ${said}`, p.default!.pos);
            decls.set(p.my!, testOf(t.type, `the parameter ${sigil(t.id)} of ${said}`, false));
        }
        // A last statement that is an expression is a return of it (D18).
        const last = s.body.at(-1);
        if (ret !== undefined && last?.kind === 'do' && last.novalue !== true) expect(last.expr, ret);
        walkBody(s.body, ctx);
        if (ret === undefined) return;
        if (last?.kind === 'do' && last.novalue !== true) returned(last.expr, typeOfDone.get(last.expr)!, ctx, said);
        returns.set(s, testOf(ret, said, false));
    };
    // What a `returns` sub gives back: one value (T943, T951).
    const returned = (e: Expr, s: Type, ctx: Ctx, said: string): void => {
        const b = behind(e);
        if (b.kind === 'list' || b.kind === 'array' || b.kind === 'slice' || (b.kind === 'deref' && !b.last)) {
            refuse(`${said} returns ${show(ctx.returns!)}, one value, and this is a list (D368): where a list is wanted perl gives back every value of it`, e.pos);
        }
        reaches(e, s, ctx.returns!, `what ${said} returns`, e.pos);
    };
    // The type each expression that is a statement was given, for a sub's
    // last.
    const typeOfDone = new Map<Expr, Type>();

    // A statement, and what it says of the statements after it in its
    // block (step 25d): a guard's test, a `//=`'s variable.
    const walkStmt = (s: Stmt, ctx: Ctx): Narrow | undefined => {
        switch (s.kind) {
        case 'call': s.args.forEach(a => typeOf(a, ctx)); return;
        case 'exit': if (s.value !== undefined) typeOf(s.value, ctx); return;
        case 'do': {
            typeOfDone.set(s.expr, typeOf(s.expr, ctx));
            // `$v //= E;` (D395): `$v` is a `T` from here on when `E` is.
            const a = s.expr;
            if (a.kind !== 'assign' || a.op !== '//=' || a.target.kind !== 'var') return;
            const id = names.of.get(a.target)!;
            const type = declared.get(id);
            const given = defaults.get(a);
            if (!narrowable(id, ctx) || type?.k !== 'maybe' || given === undefined || !sub(given, type.of)) return;
            return new Map([[id, type.of]]);
        }
        case 'block': walkBody(s.body, ctx); return;
        case 'if': {
            // Each arm is read with its own test true and every test
            // before it false (D394). A test with a write of a variable
            // says nothing of it, and ends what the tests before it said.
            let carry = ctx.narrow ?? NOTHING;
            let last: Facts = { t: NOTHING, f: NOTHING };
            for (const arm of s.arms) {
                const written = writesIn(arm.test);
                carry = new Map([...carry].filter(([id]) => !written.has(id)));
                const at = { ...ctx, narrow: carry };
                const said = factsOf(arm.test, at);
                last = arm.negate ? { t: said.f, f: said.t } : said;
                typeOf(arm.test, at);
                walkBody(arm.body, { ...ctx, narrow: merged(carry, last.t) });
                carry = merged(carry, last.f);
            }
            if (s.otherwise !== undefined) walkBody(s.otherwise, { ...ctx, narrow: carry });
            // A guard: one arm, no `else`, and its block's last statement
            // leaves (T974). The rest of the block is where it did not.
            return s.arms.length === 1 && s.otherwise === undefined && leaves(s.arms[0]!.body.at(-1)) ? last.f : undefined;
        }
        case 'while': {
            // `do { } while` runs its block before its test (T975).
            if (s.post) { typeOf(s.test, ctx); walkBody(s.body, ctx); return; }
            const line = s.modifier ? undefined : lineLoop(s.test);
            if (line !== undefined) lineLoops.add(line);
            const said = factsOf(s.test, ctx);
            typeOf(s.test, ctx);
            walkBody(s.body, { ...ctx, narrow: merged(ctx.narrow, s.negate ? said.f : said.t) });
            return;
        }
        case 'for':
            s.first.forEach(e => typeOf(e, ctx));
            if (s.test !== undefined) typeOf(s.test, ctx);
            s.each.forEach(e => typeOf(e, ctx));
            walkBody(s.body, ctx);
            return;
        case 'foreach': {
            s.items.forEach(e => typeOf(e, ctx));
            const t = typedVar(s.var);
            if (t !== undefined) decls.set(s.var, testOf(t.type, sigil(t.id), false));
            walkBody(s.body, ctx);
            return;
        }
        case 'sub': walkSub(s, ctx); return;
        case 'return': {
            const said = ctx.sub === undefined ? 'the sub' : ctx.sub.anon ? 'an anonymous sub' : ctx.sub.method ? `${ctx.sub.method.cls}->${ctx.sub.name}` : ctx.sub.name;
            if (s.value === undefined) {
                if (ctx.returns !== undefined) refuse(`return; in ${said}, which returns ${show(ctx.returns)}: it gives undef where one value is wanted and nothing where a list is (T951); a sub with returns gives one value, return undef; in a Maybe`, s.pos);
                return;
            }
            if (ctx.returns !== undefined) expect(s.value, ctx.returns);
            const t = typeOf(s.value, ctx);
            if (ctx.returns !== undefined) returned(s.value, t, ctx, said);
            return;
        }
        case 'try': walkBody(s.body, ctx); walkBody(s.handler, ctx); return;
        case 'class':
            for (const m of s.body) {
                if (m.kind === 'sub') { walkSub(m, ctx); continue; }
                const init = fnOf.get(s.init) ?? ctx.fn;
                const inInit: Ctx = { fn: init, root: init };
                const t = m.var.kind === 'my' ? typedVar(m.var) : undefined;
                if (t !== undefined && m.default !== undefined) expect(m.default, t.type);
                const given = m.default === undefined ? undefined : typeOf(m.default, inInit);
                if (t === undefined || m.var.kind !== 'my') continue;
                const what = `the field ${sigil(t.id)} of ${s.name}`;
                if (given !== undefined) judge(given, t.type, what, m.default!.pos);
                else if (m.param === undefined && !sub(atom('undef'), t.type)) refuse(`${what} is ${show(t.type)}, and has no default and no :param: it would be undef (D369)`, m.pos);
                decls.set(m.var, testOf(t.type, what, false));
            }
            return;
        default: return;
        }
    };

    // An expression's type, and its parts checked. Each node is read once.
    const typeOf = (e: Expr, ctx: Ctx): Type => {
        const each = (es: readonly Expr[]): Type[] => es.map(x => typeOf(x, ctx));
        switch (e.kind) {
        case 'int': return atom('int');
        case 'num': return atom('num');
        case 'str': return atom('str');
        case 'interp': each(e.parts); return atom('str');
        case 'constant': return e.name === 'true' || e.name === 'false' ? atom('bool') : e.name === 'undef' ? atom('undef') : ANY;
        case 'var': {
            const t = typedVar(e);
            if (t === undefined || !inside(t.id, ctx)) return ANY;
            // A read a test narrowed (step 25d): proven, and held to the
            // narrower type where it stands under the knob (D397).
            const narrowed = ctx.narrow?.get(t.id);
            if (narrowed === undefined) return t.type;
            calls.set(e, testOf(narrowed, sigil(t.id), true));
            return narrowed;
        }
        // A `my` that nothing is assigned to where it stands is undef.
        case 'my': {
            const t = typedVar(e);
            if (t !== undefined && !sub(atom('undef'), t.type)) {
                refuse(`my ${show(t.type)} ${sigil(t.id)} with nothing assigned to it: it would be undef, which ${/^[AEIOU]/.test(show(t.type)) ? 'an' : 'a'} ${show(t.type)} is not; give it a value, or declare it Maybe[${show(t.type)}] (D369)`, e.pos);
            }
            return t?.type ?? ANY;
        }
        case 'assign': {
            const target = e.target;
            const t = typedVar(target);
            // (`//=` and `||=` store their right side or nothing.)
            if (t !== undefined && (e.op === '=' || e.op === '//=' || e.op === '||=')) expect(e.value, t.type);
            const given = typeOf(e.value, ctx);
            const op = e.op === '=' ? undefined : e.op.slice(0, -1);
            // `while (my T $v = <H>)` (D396): the variable is tested in the
            // loop's body, each time round, and the store that ends the
            // loop is not, nothing being able to read it.
            if (t !== undefined && lineLoops.has(e)) {
                decls.set(target as My, testOf(t.type, sigil(t.id), false));
                return t.type;
            }
            if (t !== undefined && e.op === '//=') defaults.set(e, given);
            if (t === undefined) {
                // A typed container's element, or the whole of it, assigned
                // a plain value (D379).
                const c = typedIn(target);
                if (target.kind !== 'var' && target.kind !== 'my' && target.kind !== 'array' && target.kind !== 'myarray') typeOf(target, ctx);
                if (c !== undefined && target.kind === 'elem') {
                    stored(e.value, op === undefined ? given : row(RESULTS.get(`infix ${op}`), [maybe(c.type), given]), c);
                } else if (c !== undefined && op === undefined) {
                    const from = behind(e.value);
                    const items = from.kind === 'list' ? from.items : [from];
                    // A hash's values are every second item, when each
                    // item before is one value.
                    const hash = names.isHash[c.id] === true;
                    if (!hash || items.every(plainItem)) items.forEach((item, k) => { if (plainItem(item) && (!hash || k % 2 === 1)) stored(item, typeOfPlain(item, ctx), c); });
                }
                return e.op === '=' ? given : ANY;
            }
            // `$v OP= e` is `$v = $v OP e` (T950).
            // (`$v OP= e` reads `$v`, narrowed if a test narrowed it.)
            const made = op === undefined ? given : row(RESULTS.get(`infix ${op}`), [(inside(t.id, ctx) ? ctx.narrow?.get(t.id) : undefined) ?? t.type, given]);
            const what = sigil(t.id);
            mark(e, target, testOf(t.type, what, op === undefined ? reaches(e.value, made, t.type, what, e.pos) : judge(made, t.type, what, e.pos)));
            return t.type;
        }
        case 'step': {
            const t = typedVar(e.target);
            if (t === undefined) { typeOf(e.target, ctx); return ANY; }
            // `$v++` is `$v = $v + 1` (T949).
            const made = row('arith', [t.type, atom('int')]);
            const what = sigil(t.id);
            mark(e, e.target, testOf(t.type, what, judge(made, t.type, what, e.pos)));
            return ANY;
        }
        case 'unary': {
            const operand = typeOf(e.operand, ctx);
            return row(RESULTS.get(`prefix ${e.op}`), [operand]);
        }
        case 'binary': {
            const left = typeOf(e.left, ctx);
            // The right side of `&&` is read with what the left says when
            // true, of `||` when false (D393, D394), if it has no write of
            // the variable.
            const says = e.op === '&&' || e.op === 'and' ? factsOf(e.left, ctx).t : e.op === '||' || e.op === 'or' ? factsOf(e.left, ctx).f : NOTHING;
            const right = typeOf(e.right, region(ctx, says, e.right));
            // `(LIST) x N` is a list where one is wanted.
            if (infixOp(e.op)?.list === true && (e.left.kind === 'list' || e.left.bracketed === true)) return ANY;
            return row(RESULTS.get(`infix ${e.op}`), [left, right]);
        }
        case 'ternary': {
            const says = factsOf(e.test, ctx);
            typeOf(e.test, ctx);
            return join(typeOf(e.then, region(ctx, says.t, e.then)), typeOf(e.else, region(ctx, says.f, e.else)));
        }
        case 'apply': {
            const args = each(e.args);
            const name = NAMES.get(e.name);
            // `substr` of four arguments is the string it makes (D254).
            return row(RESULTS.get(name?.kind === 'function' && name.changes === e.args.length ? `${e.name} changed` : e.name), args);
        }
        case 'invoke': {
            const called = names.subs[names.calls.get(e)! - 1];
            // (A `[ ... ]` is true and defined: a `//=` parameter takes it.)
            for (let k = 0; called !== undefined && k < called.params.length && k < e.args.length && oneValue(e.args[k]!); k++) {
                const p = called.params[k]!;
                const t = p.my === undefined || p.slurpy ? undefined : typedVar(p.my);
                if (t !== undefined) expect(e.args[k]!, t.type);
            }
            const args = each(e.args);
            if (called === undefined) return ANY;
            // A call by name, each argument one plain value as far as it
            // goes: which parameter each reaches is known as it compiles,
            // and one that cannot fit is refused here (D373). The sub
            // tests every call all the same (T952).
            for (let k = 0; k < e.args.length && k < called.params.length && oneValue(e.args[k]!); k++) {
                const p = called.params[k]!;
                // (An undef or a false given to a `//=` or `||=` parameter
                // is its default's.)
                const t = p.my === undefined || p.slurpy || p.op === '//=' || p.op === '||=' ? undefined : typedVar(p.my);
                if (t !== undefined) reaches(e.args[k]!, args[k]!, t.type, `the parameter ${sigil(t.id)} of ${called.name}`, e.args[k]!.pos);
            }
            return called.returns === undefined ? ANY : resolveType(called.returns);
        }
        case 'listop': {
            const args = each(e.args);
            return row(RESULTS.get(e.op), args);
        }
        case 'arrayop': {
            if (e.deref !== undefined) typeOf(e.deref, ctx);
            const args = each(e.args);
            const c = typedIn(e);
            if (c !== undefined && (e.op === 'push' || e.op === 'unshift')) e.args.forEach((a, k) => { if (plainItem(a)) stored(a, args[k]!, c); });
            // What `pop` and `shift` give is an element, or undef of none.
            if (c !== undefined && (e.op === 'pop' || e.op === 'shift')) return maybe(c.type);
            return row(RESULTS.get(`array ${e.op}`), []);
        }
        case 'hashop': {
            if (e.key !== undefined) typeOf(e.key, ctx);
            each(e.keys ?? []);
            if (e.chain !== undefined) typeOf(e.chain, ctx);
            if (e.deref !== undefined) typeOf(e.deref, ctx);
            const c = typedIn(e);
            if (c !== undefined && e.op === 'delete' && e.keys === undefined) return maybe(c.type);
            return row(RESULTS.get(`hash ${e.op}`), []);
        }
        case 'lastindex': return atom('int');
        case 'array': case 'myarray': case 'subref': case 'cursub': case 'curclass': case 'stdineof': case 'group':
            return e.kind === 'subref' || e.kind === 'cursub' ? atom('code') : e.kind === 'curclass' ? atom('str') : ANY;
        // An element of a typed container is of its type or undef (D375).
        case 'elem': {
            typeOf(e.index, ctx);
            const c = typedIn(e);
            return c === undefined ? ANY : maybe(c.type);
        }
        case 'list': {
            // `my (Int $a, Str $b);`, nothing assigned: each is undef.
            each(e.items);
            return ANY;
        }
        case 'slice':
            each(e.indexes);
            each(e.items ?? []);
            if (e.deref !== undefined) typeOf(e.deref, ctx);
            return ANY;
        case 'listassign': {
            typeOf(e.value, ctx);
            const from = behind(e.value);
            // A written list of plain values, one for each target, is the
            // one case where what each target gets is known as it compiles.
            const plain = (x: Expr): boolean => x.kind === 'int' || x.kind === 'num' || x.kind === 'str' || x.kind === 'interp' || x.kind === 'var' || x.kind === 'constant';
            const items = from.kind === 'list' ? (from.items.every(plain) ? from.items : undefined) : plain(from) ? [from] : undefined;
            e.targets.forEach((target, k) => {
                const t = typedVar(target);
                if (t === undefined) {
                    if (target.kind !== 'var' && target.kind !== 'my' && target.kind !== 'myarray' && target.kind !== 'array') typeOf(target, ctx);
                    return;
                }
                const what = sigil(t.id);
                const item = items === undefined ? undefined : items[k] === undefined ? atom('undef') : typeOfPlain(items[k]!, ctx);
                mark(e, target, testOf(t.type, what, item === undefined ? false : judge(item, t.type, what, (items![k] ?? e).pos)));
            });
            return ANY;
        }
        case 'binder': each(e.items); walkBody(e.body, ctx); return ANY;
        case 'sort': each(e.items); walkBody(e.body ?? [], ctx); return ANY;
        case 'chain': typeOf(e.head, ctx); typeOf(e.index, ctx); return ANY;
        case 'deref': typeOf(e.head, ctx); return e.last ? atom('int') : ANY;
        case 'sderef': typeOf(e.head, ctx); return ANY;
        case 'anon': {
            const args = each(e.items);
            const want = expected.get(e);
            if (want === undefined) return atom(e.hash ? 'href' : 'aref');
            // A plain value written where it cannot go (D379); the runtime
            // tests every one as it is stored.
            const into = { type: want.of, said: `this ${show(want)}` };
            if (!e.hash || e.items.every(plainItem)) e.items.forEach((item, k) => { if (plainItem(item) && (!e.hash || k % 2 === 1)) stored(item, args[k]!, into); });
            return want;
        }
        case 'ref': {
            // A reference is a way to write a variable unseen (D370, T954).
            const t = e.of.kind === 'var' ? typedVar(e.of) : undefined;
            if (t !== undefined) refuse(`\\${sigil(t.id)}, which is ${show(t.type)}: a reference to a typed variable would let it be written unchecked (D370); a closure over it is fine, and so is a copy`, e.pos);
            if (e.of.kind !== 'array') return ANY;
            // `\@ints` is an `ArrayRef[Int]` (D377): the stamp is on as the
            // block is made, before anything can take a reference (T959).
            const c = typedIn(e.of);
            return c === undefined ? atom(e.of.hash ? 'href' : 'aref') : { k: 'refof', hash: e.of.hash === true, of: c.type };
        }
        case 'anonsub': walkSub(e.sub, ctx); return atom('code');
        case 'callref': each(e.args); typeOf(e.head, ctx); return ANY;
        case 'methcall': {
            const self = e.invocant.kind === 'var' && ctx.self !== undefined && names.of.get(e.invocant) === ctx.self.id;
            const got = typeOf(e.invocant, ctx);
            // (A class method's call on its first parameter is found as the
            // program runs, D383, T967: the parameter has no class's type.)
            // `->&m` and `SUPER::m` name one method exactly.
            if (e.lexical || e.super) {
                const exact = names.subs[(names.targetsOf.get(e) ?? [])[0]! - 1];
                if (exact !== undefined) return called(e, e.args, ctx, exact);
                each(e.args);
                return ANY;
            }
            // A `Maybe[C]` is called as a `C`, and undef is the fault it
            // was (D387).
            const whole = self ? ctx.self!.type : got;
            const recv = whole.k === 'maybe' ? whole.of : whole;
            if (recv.k !== 'class') { each(e.args); return ANY; }
            const decl = methodOf(recv.cls, e.name) ?? (recv.role ? requirementOf(recv.cls, e.name) : undefined);
            if (decl !== undefined) return called(e, e.args, ctx, decl);
            // A method the receiver's type does not have (D384): refused
            // when the type was written, and never of `$self` or of what
            // `new` gives where it stands (T969).
            if (!self && !unwritten.has(recv)) {
                const have = names.classes.flatMap(c => (c.methods.has(e.name) ? [c.role ?? c.name] : []));
                refuse(recv.role ? `->${e.name}: the role ${show(recv)} neither gives nor requires a method ${e.name}, and this is ${an(recv)} by its type (D384); ${listed(have)} ${have.length === 1 ? 'has' : 'have'} one: a variable with no type calls whatever its object has`
                    : `->${e.name}: ${show(recv)} has no method ${e.name}, and this is ${an(recv)} by its type (D384); ${listed(have)} ${have.length === 1 ? 'has' : 'have'} one: a variable with no type calls whatever its object has`, e.pos);
            }
            each(e.args);
            return ANY;
        }
        case 'classcall': {
            // `NAME->m(...)` names one sub exactly (D383); its first
            // parameter is the class. `__CLASS__->m` is found as it runs.
            const reach = names.classCalls.get(e);
            const exact = e.cls !== undefined && reach !== undefined && reach.reach.length === 1 ? names.subs[reach.reach[0]!.fn - 1] : undefined;
            if (exact !== undefined) return called(e, e.args, ctx, exact, 1);
            each(e.args);
            return ANY;
        }
        case 'new': {
            const cls = names.newOf.get(e);
            if (e.via !== undefined || e.cls === undefined || cls === undefined) { each(e.args); return ANY; }
            // The pairs of `NAME->new` (D386): a value is held to the field
            // whose `:param` its key is, the key a string as written.
            const fields = new Map<string, Place>();
            for (let k = cls; k >= 0; k = names.classes[k]!.parent) {
                for (const p of names.classes[k]!.params) {
                    const t = p.field.var.kind === 'my' ? typedVar(p.field.var) : undefined;
                    if (t !== undefined && !fields.has(p.name)) fields.set(p.name, { type: t.type, soft: p.field.op === '//=' || p.field.op === '||=', what: `the field ${sigil(t.id)} of ${names.classes[k]!.name}` });
                }
            }
            held(e.args, ctx, e.args.map((a, k) => { const key = k % 2 === 1 ? behind(e.args[k - 1]!) : undefined; return key?.kind === 'str' ? fields.get(key.value) : undefined; }));
            const made: Type = { k: 'class', cls, role: false };
            unwritten.add(made);
            return made;
        }
        case 'isa': typeOf(e.left, ctx); return atom('bool');
        case 'readline': if (e.handle !== undefined) typeOf(e.handle, ctx); return maybe(atom('str'));
        case 'match': typeOf(e.subject, ctx); return atom('bool');
        case 'split': typeOf(e.subject, ctx); if (e.limit !== undefined) typeOf(e.limit, ctx); return ANY;
        case 'trans': {
            typeOf(e.subject, ctx);
            if (e.table.mode === 'change') changed(e, e.subject, 'tr');
            return e.table.mode === 'copy' ? atom('str') : atom('int');
        }
        case 'subst': {
            const subject = typeOf(e.subject, ctx);
            typeOf(e.replacement, ctx);
            if (!e.copy) changed(e, e.subject, 's///');
            // Under /r with no match, the value it was handed, as it was.
            return e.copy ? join(atom('str'), subject) : ANY;
        }
        }
    };
    // What is one value wherever it stands, an argument among them: a
    // literal, a variable, a new reference or object, and an operator's
    // result, but for the ones that give an operand back or a list.
    const oneValue = (in_: Expr): boolean => {
        const e = behind(in_);
        if (e.kind === 'binary') { const op = infixOp(e.op); return op !== undefined && op.when === undefined && op.range !== true && op.list !== true; }
        return e.kind === 'int' || e.kind === 'num' || e.kind === 'str' || e.kind === 'interp' || e.kind === 'constant' || e.kind === 'var'
            || e.kind === 'elem' || (e.kind === 'arrayop' && (e.op === 'pop' || e.op === 'shift')) || e.kind === 'anon' || e.kind === 'anonsub' || e.kind === 'subref' || e.kind === 'new' || e.kind === 'isa' || e.kind === 'unary'
            // (`\@a`, `\%h`: step 25b-ii, where a reference has a type worth holding at the call.)
            || e.kind === 'ref';
    };
    // A plain item of a written list, read again for its type alone: a
    // literal or a variable, which has no parts.
    const typeOfPlain = (e: Expr, ctx: Ctx): Type => (e.kind === 'var' ? (() => { const t = typedVar(e); return t !== undefined && inside(t.id, ctx) ? ctx.narrow?.get(t.id) ?? t.type : ANY; })()
        : e.kind === 'int' ? atom('int') : e.kind === 'num' ? atom('num') : e.kind === 'str' || e.kind === 'interp' ? atom('str')
        : e.kind === 'constant' ? (e.name === 'undef' ? atom('undef') : e.name === 'true' || e.name === 'false' ? atom('bool') : ANY) : ANY);
    // `s///` and a changing `tr` store a string in their place (T955).
    const changed = (e: Expr, subject: Expr, said: string): void => {
        const place = behind(subject);
        const t = typedVar(place.kind === 'assign' ? place.target : place);
        // (Of an element of a typed container: the string must be one its
        // elements may be.)
        const c = place.kind === 'elem' ? typedIn(place) : undefined;
        if (c !== undefined) stored(e, atom('str'), c);
        if (t === undefined) return;
        const what = sigil(t.id);
        if (!sub(atom('str'), t.type)) refuse(`${said} of ${what}, which is ${show(t.type)}: it stores a string there, whatever was there before (T955, D368)`, e.pos);
        mark(e, place.kind === 'assign' ? place.target : place, testOf(t.type, what, true));
    };

    walkBody(program.body, { fn: 0 });
    const vivified = new Map<number, Test>([...declared].map(([id, type]) => [id, testOf(type, sigil(id), false)]));
    const stamps = new Map<number, Test>([...elements].map(([id, type]) => [id, testOf(type, container(id), false)]));
    const made = new Map<Expr, Test>([...expected].map(([e, type]) => [e, testOf(type.of, show(type), false)]));
    return { ...names, types: { after, decls, returns, vivified, stamps, made, calls } };
};

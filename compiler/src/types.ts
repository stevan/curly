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
import { behind } from './shapes.ts';

// A type. `handle` and `sref` are what an `open` makes and what `\$x` is:
// no annotation names them, and they are under `Any` alone. `undef` is
// the type of `undef`, and `none` of what gives nothing back, a `die`.
type Atom = 'int' | 'num' | 'str' | 'bool' | 'any' | 'undef' | 'none' | 'aref' | 'href' | 'code' | 'handle';
export type Type = { k: Atom } | { k: 'class'; cls: number; role: boolean } | { k: 'maybe'; of: Type };

// What the C tests: `mask`, the tags the place may hold, by their numbers
// in rt.h; `cls`, for a class's or a role's name, the class whose slot
// holds it, tested as `isa` or `does` is; `shown`, the type as written;
// `what`, the place, for the fault. `proven`: the checker says it cannot
// fail.
export type Test = { mask: readonly string[]; cls?: number; role?: boolean; shown: string; what: string; proven: boolean };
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
};

const ATOMS: ReadonlyMap<string, Atom> = new Map([['Int', 'int'], ['Num', 'num'], ['Str', 'str'], ['Bool', 'bool'], ['Any', 'any'], ['ArrayRef', 'aref'], ['HashRef', 'href'], ['CodeRef', 'code']]);
const ANY: Type = { k: 'any' };
const atom = (k: Atom): Type => ({ k });

export const typecheck = (program: Program, names: Resolution): Resolution => {
    const after = new Map<Expr, { node: Expr; test: Test }[]>();
    const decls = new Map<My, Test>();
    const returns = new Map<Sub, Test>();

    const show = (t: Type): string => (t.k === 'maybe' ? `Maybe[${show(t.of)}]` : t.k === 'class' ? names.classes[t.cls]!.role ?? names.classes[t.cls]!.name
        : t.k === 'undef' ? 'undef' : t.k === 'none' ? 'nothing' : t.k === 'handle' ? 'a file handle'
        : [...ATOMS].find(([, k]) => k === t.k)![0]);

    // What an annotation means (D366).
    const resolveType = (a: TypeAnn, inner = false): Type => {
        if (a.name === 'Maybe') {
            if (a.arg === undefined) return refuse('Maybe takes the type it may be, Maybe[Int] (D366)', a.pos);
            if (inner) return refuse('Maybe[Maybe[...]]: one Maybe says a value may be undef (D366)', a.pos);
            if (a.arg.name === 'Any') return refuse('Maybe[Any]: Any holds undef already (D366)', a.pos);
            return { k: 'maybe', of: resolveType(a.arg, true) };
        }
        if (a.arg !== undefined) {
            return refuse(TYPE_NAMES.has(a.name) ? `${a.name}[${a.arg.name}]: what a reference's container holds has no type yet (step 25b-ii, D377); ${a.name} alone says what it is` : `${a.name}[...]: Maybe alone takes a type in brackets (D366)`, a.pos);
        }
        const k = ATOMS.get(a.name);
        if (k !== undefined) return atom(k);
        const role = names.roleOf.get(a.name);
        if (role !== undefined) return { k: 'class', cls: role, role: true };
        const cls = names.classOf.get(a.name);
        if (cls !== undefined) return { k: 'class', cls, role: false };
        return refuse(`the type ${a.name}: the types are Int, Num, Str, Bool, Any, Maybe[T], ArrayRef, HashRef, CodeRef, and the name of a class or a role of the program (D366), and no class or role is called ${a.name}`, a.pos);
    };

    // Every role a class does, its parents' too.
    const doesRole = (cls: number, role: number): boolean => {
        for (let c = cls; c >= 0; c = names.classes[c]!.parent) if (c === role || names.classes[c]!.does.includes(role)) return true;
        return false;
    };
    const REPR: Readonly<Record<string, Atom>> = { ARRAY: 'aref', HASH: 'href', CODE: 'code' };
    // S <: T (D366): `Int <: Num <: Str`; a class under its parents and
    // the roles it does, and with a representation under what it is made
    // of (T954); `T <: Maybe[T]`; everything under `Any`.
    const sub = (s: Type, t: Type): boolean => {
        if (t.k === 'any' || s.k === 'none') return true;
        if (t.k === 'maybe') return s.k === 'undef' || sub(s.k === 'maybe' ? s.of : s, t.of);
        if (s.k === 'maybe' || s.k === 'any') return false;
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
        if (inner.k === 'class') return { mask: undef, cls: inner.cls, role: inner.role, shown: show(t), what, proven };
        return { mask: [...TAGS[inner.k]!, ...undef], shown: show(t), what, proven };
    };

    // The three judgements (D368). True when nothing can go wrong.
    const judge = (s: Type, t: Type, what: string, at: Pos): boolean => {
        if (sub(s, t)) return true;
        if (s.k === 'any') return false;
        const into = t.k === 'maybe' ? t.of : t;
        // The one narrowing that has no spelling: `int` gives a Num past
        // the Ints (T947).
        if (s.k === 'num' && into.k === 'int') return false;
        const hint = s.k === 'maybe' && sub(s.of, t) ? `: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives ${show(s.of)}`
            : (s.k === 'str' || s.k === 'maybe' && s.of.k === 'str') && (into.k === 'num' || into.k === 'int') ? ': a string is made a number by + 0, and a whole one by int(...)'
            : into.k === 'bool' ? ': the Bools are true and false, and what a comparison, ! or defined gives'
            : s.k === 'bool' ? ': a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0'
            : '';
        return refuse(`${what} is ${show(t)}, and this is ${s.k === 'undef' || s.k === 'none' || s.k === 'handle' ? show(s) : `${/^[AEIOU]/.test(show(s)) ? 'an' : 'a'} ${show(s)}`}${hint} (D368)`, at);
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
        const type = resolveType(node.type);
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
        return judge(s, t, what, at);
    };
    // A plain value written into a typed container where it cannot go
    // (D379): refused, for the programmer; the runtime tests every store.
    const stored = (e: Expr, s: Type, into: { id: number; type: Type }): void => {
        // (Undef is in every container's type, D375.)
        judge(s.k === 'undef' ? atom('none') : s.k === 'maybe' ? s.of : s, into.type, `an element of ${container(into.id)}`, e.pos);
    };
    const plainItem = (x: Expr): boolean => x.kind === 'int' || x.kind === 'num' || x.kind === 'str' || x.kind === 'interp' || x.kind === 'var' || x.kind === 'constant';

    const fnOf = new Map<Sub, number>(names.subs.map((s, k) => [s, k + 1]));
    type Ctx = { fn: number; root?: number; returns?: Type; sub?: Sub };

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

    const walkBody = (body: readonly Stmt[], ctx: Ctx): void => body.forEach(s => walkStmt(s, ctx));
    const walkSub = (s: Sub, outer: Ctx): void => {
        const fn = fnOf.get(s);
        if (fn === undefined) throw new Error('a sub the resolver did not number');
        const ret = s.returns === undefined ? undefined : resolveType(s.returns);
        const ctx: Ctx = { fn, root: s.anon ? outer.root : fn, ...(ret ? { returns: ret } : {}), sub: s };
        const said = s.anon ? 'an anonymous sub' : s.method ? `${s.method.cls}->${s.name}` : s.name;
        for (const p of s.params) {
            const t = p.my === undefined ? undefined : typedVar(p.my);
            const given = p.default === undefined ? undefined : typeOf(p.default, ctx);
            if (t === undefined) continue;
            if (given !== undefined) judge(given, t.type, `the parameter ${sigil(t.id)} of ${said}`, p.default!.pos);
            decls.set(p.my!, testOf(t.type, `the parameter ${sigil(t.id)} of ${said}`, false));
        }
        walkBody(s.body, ctx);
        if (ret === undefined) return;
        // A last statement that is an expression is a return of it (D18).
        const last = s.body.at(-1);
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

    const walkStmt = (s: Stmt, ctx: Ctx): void => {
        switch (s.kind) {
        case 'call': s.args.forEach(a => typeOf(a, ctx)); return;
        case 'exit': if (s.value !== undefined) typeOf(s.value, ctx); return;
        case 'do': typeOfDone.set(s.expr, typeOf(s.expr, ctx)); return;
        case 'block': walkBody(s.body, ctx); return;
        case 'if':
            for (const arm of s.arms) { typeOf(arm.test, ctx); walkBody(arm.body, ctx); }
            if (s.otherwise !== undefined) walkBody(s.otherwise, ctx);
            return;
        case 'while': typeOf(s.test, ctx); walkBody(s.body, ctx); return;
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
                const given = m.default === undefined ? undefined : typeOf(m.default, inInit);
                const t = m.var.kind === 'my' ? typedVar(m.var) : undefined;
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
            return t !== undefined && inside(t.id, ctx) ? t.type : ANY;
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
            const given = typeOf(e.value, ctx);
            const t = typedVar(target);
            const op = e.op === '=' ? undefined : e.op.slice(0, -1);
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
            const made = op === undefined ? given : row(RESULTS.get(`infix ${op}`), [t.type, given]);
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
            const right = typeOf(e.right, ctx);
            // `(LIST) x N` is a list where one is wanted.
            if (infixOp(e.op)?.list === true && (e.left.kind === 'list' || e.left.bracketed === true)) return ANY;
            return row(RESULTS.get(`infix ${e.op}`), [left, right]);
        }
        case 'ternary': {
            typeOf(e.test, ctx);
            return join(typeOf(e.then, ctx), typeOf(e.else, ctx));
        }
        case 'apply': {
            const args = each(e.args);
            const name = NAMES.get(e.name);
            // `substr` of four arguments is the string it makes (D254).
            return row(RESULTS.get(name?.kind === 'function' && name.changes === e.args.length ? `${e.name} changed` : e.name), args);
        }
        case 'invoke': {
            const args = each(e.args);
            const called = names.subs[names.calls.get(e)! - 1];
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
        case 'anon': each(e.items); return atom(e.hash ? 'href' : 'aref');
        case 'ref': {
            // A reference is a way to write a variable unseen (D370, T954).
            const t = e.of.kind === 'var' ? typedVar(e.of) : undefined;
            if (t !== undefined) refuse(`\\${sigil(t.id)}, which is ${show(t.type)}: a reference to a typed variable would let it be written unchecked (D370); a closure over it is fine, and so is a copy`, e.pos);
            return e.of.kind === 'array' ? atom(e.of.hash ? 'href' : 'aref') : ANY;
        }
        case 'anonsub': walkSub(e.sub, ctx); return atom('code');
        case 'callref': each(e.args); typeOf(e.head, ctx); return ANY;
        case 'methcall': typeOf(e.invocant, ctx); each(e.args); return ANY;
        case 'classcall': each(e.args); return ANY;
        case 'new': {
            each(e.args);
            const cls = names.newOf.get(e);
            return e.via === undefined && cls !== undefined ? { k: 'class', cls, role: false } : ANY;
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
            || e.kind === 'elem' || (e.kind === 'arrayop' && (e.op === 'pop' || e.op === 'shift')) || e.kind === 'anon' || e.kind === 'anonsub' || e.kind === 'subref' || e.kind === 'new' || e.kind === 'isa' || e.kind === 'unary';
    };
    // A plain item of a written list, read again for its type alone: a
    // literal or a variable, which has no parts.
    const typeOfPlain = (e: Expr, ctx: Ctx): Type => (e.kind === 'var' ? (() => { const t = typedVar(e); return t !== undefined && inside(t.id, ctx) ? t.type : ANY; })()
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
    return { ...names, types: { after, decls, returns, vivified, stamps } };
};

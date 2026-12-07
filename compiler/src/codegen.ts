// The tree to C: straight-line, one statement per operation, each result
// in a temporary (D31), every runtime call taking the context first (D28).
// The C is linked with runtime/rt.c by the driver.
//
// A variable is never copied into a temporary: an operand that is the
// variable itself is read when its operator runs (D14). So an
// expression's C is either a value fixed when it was made (a temporary, a
// literal) or a place, and where an operator gives one of two operands
// (`||`, `? :`) its C is a pointer to whichever it gave.
//
// Every variable and every temporary is a slot of its function's frame,
// `f[n]`, where the collector can see it (D66): the variables first, each
// at its depth among those in scope, and then the temporaries, which every
// statement numbers from the first again. Nothing a program can still use
// is anywhere else when a runtime call is made, and that is the whole of
// what the collector asks of this file.
//
// A loop is C's `for (;;)` with its test inside it, and `last` and `next`
// are each a `goto`, to a label after the loop or at the end of its block:
// C's own `break` and `continue` reach only the nearest loop. They are the
// only jumps there are (D31), but for `return`, below.
//
// A sub is a C function (D72). It is handed its context, perl's three, and
// **where each argument is**, a pointer to a slot of its caller's frame or
// of the file's, or NULL for one that wasn't given: it copies each into a
// slot of its own as that parameter's turn comes, a default running in
// between, which is the order perl has (T144, D73), and what makes an
// argument that is a variable be read late (T1). Until it is copied an
// argument is in a slot of the caller's, where the collector sees it. A
// `return` puts the value in a C local and jumps to the one place the
// frame is closed; nothing can allocate between there and the caller's
// slot. A sub reaches the file's variables through the context, `g[n]`
// (D28: nothing is global). After every call the caller's line is stored
// again (D34).
import { NAMES, PRAGMAS, REPRESENTATIONS, infixOp, listFn, prefixOp, stepOp } from './names.ts';
import type { ArrayOp, Binder, CallRef, Chain, Class, Deref, Expr, If, Invoke, Pos, Program, Sderef, Sort, Split, Stmt, Sub, Trans } from './ast.ts';
import type { Regex } from './regex.ts';
import type { ClassInfo, ClassReach } from './resolver.ts';
import type { Test } from './types.ts';
import { behind } from './shapes.ts';
import type { Resolution } from './resolver.ts';
import { handsOn, listy, lists, readsLine, shaped, voidGlobal, voidOneValue } from './shapes.ts';
import type { Gives } from './shapes.ts';

// The context an expression is worked out in (D18): one of perl's three,
// or the one its own sub was called in, which a `return` and a last
// statement hand on.
// (`given`: an item of the list a sub gives back, which is a list unless
// the sub was called for nothing: perl hands that on too, T521.)
type Want = 'void' | 'scalar' | 'list' | 'pass' | 'given';
const WANT: Readonly<Record<Want, string>> = { void: 'RT_VOID', scalar: 'RT_SCALAR', list: 'RT_LIST', pass: 'want', given: '(want == RT_VOID ? RT_VOID : RT_LIST)' };

// A C string literal of `text`'s UTF-8 bytes. Octal, three digits, for
// whatever isn't plain: a shorter escape would swallow a digit after it.
// `?` is escaped so that no two of them begin a trigraph.
export const cString = (text: string): string => {
    let out = '"';
    for (const byte of new TextEncoder().encode(text)) {
        const c = String.fromCharCode(byte);
        const plain = byte >= 0x20 && byte < 0x7f && c !== '"' && c !== '\\' && c !== '?';
        out += plain ? c : '\\' + byte.toString(8).padStart(3, '0');
    }
    return out + '"';
};

// The C of one expression statement or test, as it is made: `vars`, the
// variables it declares, which outlive it; `decls`, its temporaries, all
// declared before its first statement so that a pointer to one set in a
// branch is good after the branch; `lines`, its statements. `strings` is
// the whole program's: the string literals, each a constant at the top
// of the C file, in the order met.
// `fn` is the function it is in, 0 for the file, and `line` the line a
// fault in it names.
// `out` is what the statement is being generated into, for the block of
// a `map` or a `grep`, whose statements are generated in the middle of it.
// `inPlace` is a sort that perl would do in place (T187).
// `frozen` is the slot of the list a loop's, a `map`'s, a `grep`'s or a
// `sort`'s own list is being built for, which holds every container an
// element through a reference in it goes through (step 13a; D114).
type Code = { vars: string[]; decls: string[]; lines: string[]; temps: number; values: number; out: Out; inPlace?: Expr; frozen?: string; strings: string[]; names: Resolution; frame: Frame; fn: number; line: number };

// What the function being generated needs of its frame: the most
// temporaries any one statement of it has.
type Frame = { temporaries: number };

// An expression's C, and whether it has an address: a variable, a
// temporary, or what a pointer points at.
type C = { c: string; place: boolean };

const temp = (b: Code, call: string): C => {
    const t = `f[${b.names.frames[b.fn]! + b.values}]`;
    b.values += 1;
    b.frame.temporaries = Math.max(b.frame.temporaries, b.values);
    b.lines.push(`${t} = ${call};`);
    return { c: t, place: true };
};

// Before a call of a sub, or an `open` (step 21b, T700): which slots of
// the frame are in use while it runs, so that a collection may empty the
// rest; a handle that only a slot nothing will read again holds is then
// closed, as perl closes it at the brace. The variables in scope come
// first (`live`), and then the temporaries made so far (`top`); a
// temporary made in a branch not taken is counted, which keeps what it
// held. `disarm`, as the call returns: every slot is kept again.
const arm = (b: Code, site: Expr): boolean => {
    const k = b.names.live.get(site);
    if (k === undefined) return false;
    b.lines.push(`frame.live = ${(b.fn === 0 ? b.names.file : 0) + k}; frame.top = ${b.names.frames[b.fn]! + b.values};`);
    return true;
};
const disarm = (b: Code, armed: boolean): void => {
    if (armed) b.lines.push('frame.top = 0;');
};

// A pointer to an expression's value, which is put in a temporary first
// if it has no address.
const pointTo = (b: Code, v: C): string => `&${v.place ? v.c : temp(b, v.c).c}`;

// Where declaration `id` is kept, from function `fn`: a slot of its own
// frame; for a sub with no name, what its reference captured (step 14;
// D161), `cap`; or the file's, which a sub reaches through `g`.
const slotOfId = (names: Resolution, fn: number, id: number): string => {
    const slot = names.slots[id];
    if (slot === undefined) throw new Error('a declaration has no slot');
    if (names.owner[id] === fn) return `f[${slot}]`;
    const k = names.captures[fn]?.indexOf(id) ?? -1;
    // (Through the slot that holds the reference, each time: a sub may drop
    // the last other reference to itself as it runs, and the slot is what
    // keeps it.)
    if (k >= 0) return `RT_CAPTURES(self)[${k}]`;
    // A field (step 17a): its place in the instance `$self` is, a cell
    // for a scalar's, which never moves (D178, T432).
    if (names.fieldOf.has(id)) return `RT_FIELD(${selfValue(names, fn)}, ${slot})`;
    return `g[${slot}]`;
};

// The object a class's function was called for: its `$self`, which a
// sub with no name that uses it holds in a cell (step 17a).
const selfValue = (names: Resolution, fn: number): string => {
    const id = names.selfOf[fn];
    if (id === undefined) throw new Error('a field outside a function of its class');
    return inCell(names, id) ? `RT_CELL(f[${names.slots[id]}])` : `f[${names.slots[id]}]`;
};

// The slot of the variable or the array a node names (D80: an element, a
// slice and a builtin name their array).
const slotOf = (b: Code, e: Expr): string => {
    const id = b.names.of.get(e);
    if (id === undefined) throw new Error(`a ${e.kind} was not resolved`);
    return slotOfId(b.names, b.fn, id);
};

// Whether a declaration is a scalar whose reference is taken (step 13c):
// its slot holds a cell, and the variable is the cell's one value. So is a
// scalar a sub with no name captures (step 14; D161).
// A scalar field is a cell from construction (step 17a; D178, T432).
const inCell = (names: Resolution, id: number): boolean => (names.taken.has(id) || names.captured.has(id) || names.fieldOf.has(id)) && !names.isArray[id];

// The C function of function `n` (step 14: a sub with no name has one too).
// (And a class's, by its number, step 17a: a method's name may be any word.)
// The line a statement names, and with it its file (step 18a): a module's
// number above the line's 32 bits, which the runtime takes apart again
// (`rt_line`, `rt_file`). The main file's is the line alone, as it was.
const lineAt = (p: Pos): number => (p.file ?? 0) * 4294967296 + p.line;

const cFn = (names: Resolution, n: number): string => (names.subs[n - 1]!.anon ? `anon_${n}` : names.subs[n - 1]!.method ? `fn_${n}` : names.subs[n - 1]!.name.includes('::') ? `pkg_${n}` : `sub_${names.subs[n - 1]!.name}`);
// What a fault calls a sub.
const label = (s: Sub): string => {
    if (s.anon) return 'an anonymous sub';
    const m = s.method;
    if (m === undefined) return s.name;
    return m.how === 'adjust' ? `an ADJUST block of ${m.cls}` : m.how === 'init' ? `the fields of ${m.cls}` : m.how === 'lexical' ? `${m.cls}->&${s.name}` : `${m.cls}->${s.name}`;
};

// Where the variable a node names is: its slot, or for a scalar whose
// reference is taken, the value in the cell its slot holds, which is a
// place as a slot is.
const variable = (b: Code, e: Expr): string => {
    const id = b.names.of.get(e);
    return id !== undefined && inCell(b.names, id) ? `RT_CELL(${slotOf(b, e)})` : slotOf(b, e);
};

// Whether a declaration is a file variable: undef as the program starts,
// and nothing is stored by its `my` (T134).
const isFile = (b: Code, e: Expr): boolean => {
    const id = b.names.of.get(e);
    return id !== undefined && b.names.owner[id] === 0 && b.names.slots[id]! < b.names.file;
};

// A pattern's program (step 19), a constant at the top of the C file, as a
// string literal is.
const regexOf = (e: { regex: Regex }, b: Code): string => {
    const n = b.strings.length + 1;
    const r = e.regex;
    const classes = r.classes.length ? r.classes : [0];
    b.strings.push(`static const int32_t re${n}c[] = { ${r.code.join(', ')} }; static const int32_t re${n}k[] = { ${classes.join(', ')} }; static const rt_regex re${n} = { re${n}c, re${n}k, ${r.groups}, ${r.icase ? 1 : 0}, ${r.global ? 1 : 0}, ${r.code.length}, ${r.marks}, ${r.backrefs ? 1 : 0} };`);
    return `re${n}`;
};

// A transliteration's table (step 20a), a constant at the top of the C
// file: its ranges, four words each, and what /c and /s say.
const transOf = (e: Trans, b: Code): string => {
    const n = b.strings.length + 1;
    const t = e.table;
    const ranges = t.ranges.length ? t.ranges : [0];
    b.strings.push(`static const int32_t tr${n}r[] = { ${ranges.join(', ')} }; static const rt_trans tr${n} = { tr${n}r, ${t.ranges.length / 4}, ${t.complement ? 1 : 0}, ${t.ckind}, ${t.cto}, ${t.squeeze ? 1 : 0} };`);
    return `tr${n}`;
};

// `split`'s string and limit, worked out in that order, the string read
// where the split runs if it is a variable (D14); and what the runtime is
// told of its way and its limit: the one written, or the unseen one of a
// list assignment (T891), which takes the place of none or a written 0.
const splitArgs = (e: Split, b: Code): string => {
    const subject = genExpr(e.subject, b);
    // (The parser gives the unseen limit only where none, or a written 0,
    // stands: T891.)
    const limit = e.unseen !== undefined ? `rt_int(${e.unseen})` : e.limit !== undefined ? genExpr(e.limit, b).c : 'rt_undef()';
    const how = (e.awk ? 1 : 0) | (e.unseen !== undefined || e.limit !== undefined ? 2 : 0);
    return `&${regexOf(e, b)}, ${subject.c}, ${limit}, ${how}`;
};

// ---- lists (D76, D80)

// An expression behind any unary plus, which hands on where it stands.
const through = (e: Expr): Expr => (e.kind === 'unary' && prefixOp(e.op)?.rt === undefined ? through(e.operand) : e);
const isRange = (e: Expr): boolean => e.kind === 'binary' && infixOp(e.op)?.range === true;
const isRepeat = (e: Expr): boolean => e.kind === 'binary' && infixOp(e.op)?.list === true && (e.left.kind === 'list' || e.left.bracketed === true);
// Where perl would make an element that is not there, and so the language
// faults for one past either end (T161): nowhere; a slice among a call's
// arguments; a slice or an element in a `foreach`'s list, through what
// hands a list on.
type Strict = 0 | 1 | 2;

// Whether a call is of a sub that gives a list back (D18).
const gives = (names: Resolution): Gives => call => (call.kind === 'invoke' ? names.lists[names.calls.get(call)!] === true
    : call.kind === 'callref' ? names.targets.some(t => names.lists[t] === true)
    : call.kind === 'new' ? false
    : names.targetsOf.get(call)!.some(t => names.lists[t] === true));

// A class method's call (D323): what stands before the arrow, which is the
// class's name given first, then the arguments, as a sub's; on a class's
// name the one class method found as the program compiled, and otherwise
// the one of the class the name names, chosen as the program runs.
const genClassCall = (inv: Expr, name: string, args: readonly Expr[], reach: ClassReach, want: Want, e: Expr, b: Code): C => {
    let f: string;
    if (reach.literal !== undefined) {
        f = cFn(b.names, reach.reach[0]!.fn);
    } else {
        const named = genExpr(inv, b);
        f = chooseByName(named.c, reach.reach.map(x => ({ cls: x.cls, c: cFn(b.names, x.fn) })), name, b);
    }
    const n = genArguments([inv, ...args], 1 + Math.max(1, args.length), b);
    const armed = arm(b, e);
    const result = temp(b, `${f}(cx, ${WANT[want]}, ac${n}, av${n}, fl${n}, NULL)`);
    disarm(b, armed);
    b.lines.push(`cx->line = ${b.line};`);
    return result;
};

// The function of the class a class's name names, among `choices`, as the
// program runs (D323): the name is always one of the program's classes',
// and a class that has no such function is a fault, where perl dies
// "Can't locate object method".
const chooseByName = (named: string, choices: readonly { cls: number; c: string }[], name: string, b: Code): string => {
    const f = `mf${++b.temps}`;
    b.decls.push(`rt_code_fn ${f} RT_UNUSED;`);
    b.lines.push(`${f} = NULL;`);
    for (const { cls, c } of choices) {
        const k = genExpr({ kind: 'str', text: b.names.classes[cls]!.name, value: b.names.classes[cls]!.name, pos: { line: b.line, col: 0 } }, b);
        b.lines.push(`if (${f} == NULL && rt_is_true(cx, rt_str_eq(cx, ${named}, ${k.c}))) ${f} = ${c};`);
    }
    b.lines.push(`if (${f} == NULL) rt_fault(cx, ${cString(`the class has no class method ${name}`)});`);
    return f;
};

// The arguments of a call, worked out left to right, each a list to perl;
// the number that names the C locals they are handed over in (`av`, `ac`,
// `fl`). A list among them, or a call that gives one: all of them are
// built as one list, copied, and the sub is handed where its values are,
// which is one after another. Otherwise each is a place, or a temporary:
// a variable is read when the sub takes it (D73), and a call that gave
// nothing is no argument.
const genArguments = (args: readonly Expr[], room: number, b: Code): number => {
    const n = ++b.temps;
    b.decls.push(`rt_value *av${n}[${room}] RT_UNUSED;`, `int64_t ac${n} RT_UNUSED;`, `rt_value *fl${n} RT_UNUSED = NULL;`);
    if (args.some(a => listy(a) || handsOn(a, gives(b.names)))) {
        const values = genList(args, b, 1);
        b.lines.push(`ac${n} = rt_list_length(cx, ${values.c});`, `fl${n} = rt_list_items(cx, ${values.c});`);
    } else {
        const where = args.map(a => pointTo(b, genExpr(a, b, 'list')));
        b.lines.push(`ac${n} = 0;`);
        where.forEach(p => b.lines.push(`if ((${p})->tag != RT_TAG_ABSENT) av${n}[ac${n}++] = ${p};`));
    }
    return n;
};

// A list, built in a temporary: made empty, and each item added to it in
// turn, a value or the values of what is itself a list.
// `given`: the list is what a sub gives back (a `return`'s, or its last
// statement's). To a call for nothing perl hands "nothing wanted" on to
// each item that takes its context from where it stands, and a readline
// there reads one line, not all that are left (T521); so do the calls
// among the items. An item that makes a list whatever is wanted of it (a
// slice, a `sort`, a call's arguments) is not `given`.
const genList = (items: readonly Expr[], b: Code, strict: Strict = 0, given = false): C => {
    const list = temp(b, 'rt_array_new(cx)');
    items.forEach(item => addItem(item, list.c, b, strict, given));
    return list;
};

const addItem = (in_: Expr, list: string, b: Code, strict: Strict, given = false): void => {
    const e = through(in_);
    if (e.kind === 'array') {
        // A hash where a list is wanted: its keys and values by turns.
        b.lines.push(`${e.hash ? 'rt_list_add_pairs' : 'rt_list_add_all'}(cx, ${list}, ${variable(b, e)});`);
    } else if (e.kind === 'deref' && !e.last) {
        // The same through a reference (step 13b).
        const c = genDeref(e, b, false);
        b.lines.push(`${e.hash ? 'rt_list_add_pairs' : 'rt_list_add_all'}(cx, ${list}, ${c});`);
    } else if (e.kind === 'hashop' && e.keys !== undefined) {
        // `delete @h{...}`: the keys, and then each one's value as it goes.
        const keys = genList(e.keys, b);
        const c = box(b, e, false);
        b.lines.push(`rt_hash_delete_slice(cx, ${list}, ${c}, ${keys.c});`);
    } else if (e.kind === 'hashop' && (e.op === 'keys' || e.op === 'values')) {
        const c = e.op === 'keys' ? unfrozen(b, () => box(b, e, false)) : box(b, e, false);
        b.lines.push(`rt_list_add_${e.op}(cx, ${list}, ${c});`);
    } else if (e.kind === 'list') {
        e.items.forEach(item => addItem(item, list, b, strict, given));
    } else if (e.kind === 'readline') {
        // Where a list is wanted, every line that is left (T508).
        // (Of a file handle, step 21b: the variable is read here.)
        const [one, all] = e.handle === undefined ? ['rt_readline(cx)', `rt_list_add_lines(cx, ${list})`]
            : [`rt_readline_fh(cx, ${genExpr(e.handle, b).c})`, `rt_list_add_lines_fh(cx, ${list}, ${genExpr(e.handle, b).c})`];
        b.lines.push(given ? `if (want == RT_VOID) { ${one}; } else { ${all}; }` : `${all};`);
    } else if (lists(e) && e.kind === 'apply') {
        // A directory's names that are left, a date's nine numbers (steps
        // 21c and 22d); with no argument, a date is of `time`. For a call
        // that wants nothing, the one value, as a readline is.
        const args = e.args.length === 0 ? [temp(b, 'rt_time(cx)').c] : e.args.map(a => genExpr(a, b).c);
        const name = NAMES.get(e.name);
        const one = name?.kind === 'unary' ? name.rt : name?.kind === 'function' ? name.rt[0]! : undefined;
        if (one === undefined) throw new Error(`no runtime function for ${e.name}`);
        const all = `${listFn(e.name)}(cx, ${[list, ...args].join(', ')})`;
        b.lines.push(given ? `if (want == RT_VOID) { ${one}(cx, ${args.join(', ')}); } else { ${all}; }` : `${all};`);
    } else if (e.kind === 'binary' && isRange(e)) {
        const from = genExpr(e.left, b);
        const to = genExpr(e.right, b);
        b.lines.push(`rt_list_add_range(cx, ${list}, ${from.c}, ${to.c});`);
    } else if (e.kind === 'slice') {
        // The indexes first, and then what they are indexes into (T163).
        const indexes = genList(e.indexes, b);
        if (e.name !== undefined && e.hash) {
            const c = box(b, e, false);
            b.lines.push(`rt_list_add_hslice(cx, ${list}, ${c}, ${indexes.c}, ${strict ? 1 : 0});`);
        } else if (e.name !== undefined) {
            const c = box(b, e, false);
            b.lines.push(`rt_list_add_slice(cx, ${list}, ${c}, ${indexes.c}, ${strict ? 2 : 0});`);
        } else {
            const from = genList(e.items!, b);
            b.lines.push(`rt_list_add_slice(cx, ${list}, ${from.c}, ${indexes.c}, 1);`);
        }
    } else if (e.kind === 'binary' && isRepeat(e)) {
        const values = genList([e.left], b, strict === 2 ? 2 : 0, given);
        const count = genExpr(e.right, b);
        b.lines.push(`rt_list_add_repeat(cx, ${list}, ${values.c}, ${count.c});`);
    } else if (e.kind === 'arrayop' && e.op === 'splice') {
        genSplice(e, b, list);
    } else if (e.kind === 'split') {
        // Its fields, and between them the captures (step 20b).
        b.lines.push(`rt_split(cx, ${list}, ${splitArgs(e, b)});`);
    } else if (e.kind === 'match' && e.negate !== true) {
        // What it captured (step 19; D235).
        const subject = genExpr(e.subject, b);
        b.lines.push(`rt_match_list(cx, ${list}, &${regexOf(e, b)}, ${subject.c});`);
    } else if (e.kind === 'binder') {
        genBinder(e, b, list);
    } else if (e.kind === 'sort') {
        genSort(e, b, list);
    } else if (e.kind === 'listop' && e.op === 'reverse') {
        // perl's `reverse` makes no element that is not there (T177).
        const values = genList(e.args, b);
        b.lines.push(`rt_list_add_reversed(cx, ${list}, ${values.c});`);
    } else if (e.kind === 'ternary' && (listy(e) || strict === 2)) {
        const test = genExpr(e.test, b);
        b.lines.push(`if (rt_is_true(cx, ${test.c})) {`);
        addItem(e.then, list, b, strict, given);
        b.lines.push('} else {');
        addItem(e.else, list, b, strict, given);
        b.lines.push('}');
    } else if (e.kind === 'binary' && infixOp(e.op)?.when !== undefined && (listy(e) || strict === 2)) {
        // The left side is one value, an array's count too (T150); the
        // right, if it is wanted, is the list.
        const left = genExpr(e.left, b);
        const kept = left.place ? left : temp(b, left.c);
        b.lines.push(`if (${infixOp(e.op)!.when}(cx, ${kept.c})) {`);
        addItem(e.right, list, b, strict, given);
        b.lines.push('} else {', `rt_list_add(cx, ${list}, ${kept.c});`, '}');
    } else if (e.kind === 'elem' && strict === 2) {
        const at = genExpr(e.index, b);
        const value = temp(b, `${elem(e)}_strict(cx, ${variable(b, e)}, ${at.c})`);
        b.lines.push(`rt_list_add(cx, ${list}, ${value.c});`);
    } else if (e.kind === 'chain' && strict === 2) {
        const { container, last } = genChain(e, b, false);
        const at = genExpr(last, b);
        const value = temp(b, `${elem(e)}_strict(cx, ${container}, ${at.c})`);
        b.lines.push(`rt_list_add(cx, ${list}, ${value.c});`);
    } else {
        // One value, or none: a sub that returned nothing (D79).
        b.lines.push(`rt_list_add(cx, ${list}, ${genExpr(in_, b, given ? 'given' : 'list').c});`);
    }
};

// `map` and `grep` (step 10b): a `foreach` in the middle of a statement.
// The list is built, once, into a slot of the binder's own; every array it
// names is frozen while the block runs (D80); `$_` is a copy, stored anew
// each time round. The block's statements are generated where they stand,
// as a loop's are, their temporaries numbered after this statement's own
// so far; then the block's value, which is this statement's to work out:
// `map` adds its values to `list`, and `grep` adds `$_` if it is true.
// Nothing leaves a block but by its end: no `return`, and no `last` or
// `next` to a loop outside it (T59, T174).
const genBinder = (e: Binder, b: Code, list: string): void => {
    const each = b.names.each.get(e);
    const last = e.body.at(-1);
    if (each === undefined || last === undefined) throw new Error(`a ${e.op} was not resolved`);
    const slot = (decl: number): string => slotOfId(b.names, b.fn, decl);
    const it = slot(b.names.of.get(e.var)!);
    const held = slot(each.list);
    const at = `bn${++b.temps}`;
    b.decls.push(`int64_t ${at} RT_UNUSED;`);
    // (An element or a slice past the end in the list is a fault, as in a
    // `foreach`: perl would make it, T177.)
    const outer = b.frozen;
    const frozen = each.frozen === undefined ? undefined : slot(each.frozen);
    // (The containers are gathered in a temporary, and put in the slot
    // once the list is built: a `sort` in the list may use the slot.)
    b.frozen = frozen === undefined ? undefined : temp(b, 'rt_array_new(cx)').c;
    const source = genList(e.items, b, 2);
    if (frozen !== undefined) b.lines.push(`${frozen} = ${b.frozen};`);
    // (What the block works out freezes nothing of this list's.)
    b.frozen = undefined;
    const freezes = [...each.arrays.map(a => `rt_freeze(cx, ${slot(a)});`), ...(frozen ? [`rt_freeze_all(cx, ${frozen});`] : [])];
    const thaws = [...each.arrays.map(a => `rt_thaw(cx, ${slot(a)});`), ...(frozen ? [`rt_thaw_all(cx, ${frozen});`] : [])];
    b.lines.push(`${held} = ${source.c};`, ...freezes);
    b.lines.push(`for (${at} = 0; ${at} < rt_list_length(cx, ${held}); ${at}++) {`, `${it} = rt_list_item(cx, ${held}, ${at}); // $_`);
    const base = b.out.base;
    const declared = b.out.declared;
    b.out.declared = [];
    b.out.base = b.values;
    const statements = e.body.slice(0, -1).flatMap(t => genStmt(t, b.out));
    b.out.base = base;
    b.lines.push(...statements, `cx->line = ${lineAt(last.pos)};`);
    if (last.kind !== 'do') {
        // A block that ends in a `say`: `true` (D70).
        b.out.base = b.values;
        b.lines.push(...genStmt(last, b.out), `rt_list_add(cx, ${list}, ${e.op === 'grep' ? it : 'rt_bool(1)'});`);
        b.out.base = base;
    } else if (e.op === 'grep') {
        const kept = genExpr(last.expr, b);
        b.lines.push(`if (rt_is_true(cx, ${kept.c})) rt_list_add(cx, ${list}, ${it});`);
    } else {
        addItem(last.expr, list, b, 0);
    }
    b.lines.push(...letGo(b, declared));
    // What the list and `$_` hold is let go (T700): a declaration of the
    // statement may have its slot after theirs, which keeps them in scope.
    b.lines.push('}', ...thaws, `${held} = rt_undef();`, `${it} = rt_undef();`, `cx->line = ${b.line};`);
    b.frozen = outer;
};

// As a run of a `map`'s, a `grep`'s or a `sort`'s block ends, what the
// variables it declared hold is let go (R1), as a loop's body's are by
// their `my` each time round (T700). A call in the block is armed with
// every slot of its statement, the block's included, so without this the
// next run's call would keep the last run's handle open. `outer` is the
// enclosing block's list, put back.
const letGo = (b: Code, outer: string[] | undefined): string[] => {
    const slots = [...new Set(b.out.declared ?? [])];
    b.out.declared = outer;
    return slots.map(v => `${v} = rt_undef();`);
};

// `sort` (step 10c; D82, D83). The list is built and held as a `map`'s
// is, its arrays frozen; an element or a slice past the end in it is a
// fault (T188). With no block the runtime sorts it, by string. With one,
// **this code drives the sort**: the runtime's merge runs as far as its
// next comparison and hands back the two values, which are `$a` and `$b`;
// the block is generated here, where it stands, and its value handed
// back; and so on until the merge has no more to ask. The runtime calls
// nothing. The values, in order, are added to `list`.
const genSort = (e: Sort, b: Code, list: string): void => {
    const each = b.names.each.get(e);
    const slot = (decl: number): string => slotOfId(b.names, b.fn, decl);
    const outer = b.frozen;
    const frozen = each?.frozen === undefined ? undefined : slot(each.frozen);
    b.frozen = frozen === undefined ? undefined : temp(b, 'rt_array_new(cx)').c;
    const source = genList(e.items, b, 2);
    if (frozen !== undefined) b.lines.push(`${frozen} = ${b.frozen};`);
    b.frozen = undefined;
    if (e.body === undefined) {
        b.lines.push(`rt_sort_strings(cx, ${source.c}, ${list});`);
        b.frozen = outer;
        return;
    }
    const last = e.body.at(-1);
    if (each === undefined || last?.kind !== 'do') throw new Error('a sort was not resolved');
    const held = slot(each.list);
    const so = `so${++b.temps}`;
    b.decls.push(`rt_sort *${so} RT_UNUSED;`);
    b.lines.push(`${held} = ${source.c};`, ...each.arrays.map(a => `rt_freeze(cx, ${slot(a)});`), ...(frozen ? [`rt_freeze_all(cx, ${frozen});`] : []));
    if (b.inPlace === e) b.lines.push(`rt_sort_in_place(cx, ${held});`);
    b.lines.push(`${so} = rt_sort_begin(cx, ${held}, ${thrownAway(e) ? 1 : 0});`,
        `while (rt_sort_next(cx, ${so}, &${slot(b.names.of.get(e.a!)!)}, &${slot(b.names.of.get(e.b!)!)})) {`);
    const base = b.out.base;
    const declared = b.out.declared;
    b.out.declared = [];
    b.out.base = b.values;
    const statements = e.body.slice(0, -1).flatMap(t => genStmt(t, b.out));
    b.out.base = base;
    b.lines.push(...statements, `cx->line = ${lineAt(last.pos)};`);
    const answer = genExpr(last.expr, b);
    b.lines.push(`rt_sort_answer(cx, ${so}, ${answer.c});`, ...letGo(b, declared), '}', `rt_sort_end(cx, ${so}, ${list});`,
        ...each.arrays.map(a => `rt_thaw(cx, ${slot(a)});`), ...(frozen ? [`rt_thaw_all(cx, ${frozen});`] : []),
        // (Let go, as a `map`'s are.)
        ...[held, slot(b.names.of.get(e.a!)!), slot(b.names.of.get(e.b!)!)].map(v => `${v} = rt_undef();`), `cx->line = ${b.line};`);
    b.frozen = outer;
};

// The four blocks perl compares without running (`$a <=> $b`, `$b <=> $a`,
// `$a cmp $b`, `$b cmp $a`): for those it turns every value to a number or
// a string before it sorts, and so looks at a lone one (T190).
const thrownAway = (e: Sort): boolean => {
    const only = e.body?.length === 1 ? e.body[0] : undefined;
    const test = only?.kind === 'do' ? behind(only.expr) : undefined;
    if (test?.kind !== 'binary' || (test.op !== '<=>' && test.op !== 'cmp')) return false;
    const [left, right] = [behind(test.left), behind(test.right)];
    return left.kind === 'var' && right.kind === 'var' && [left.name, right.name].sort().join('') === 'ab';
};

// `@a = sort { ... } @a`, through brackets on either side: perl sorts in
// place, and drops what was never stored (T187).
const sortedInPlace = (b: Code, target: Expr, value: Expr): Expr | undefined => {
    const sort = behind(value);
    if (target.kind !== 'array' || target.hash || sort.kind !== 'sort' || sort.body === undefined || sort.items.length !== 1) return undefined;
    const from = behind(sort.items[0]!);
    return from.kind === 'array' && b.names.of.get(from) === b.names.of.get(target) ? sort : undefined;
};

// `splice(@a, OFFSET, LENGTH, LIST)`: the numbers, then the list, then
// the splice, what it removed added to `removed`.
// Through a reference, the container first, made if it is undef, as perl
// has it (step 13b; T248).
const genSplice = (e: ArrayOp, b: Code, removed: string): void => {
    const c = box(b, e, true);
    const [offset, length] = [e.args[0], e.args[1]].map(a => (a === undefined ? undefined : genExpr(a, b)));
    const put = genList(e.args.slice(2), b);
    b.lines.push(`rt_splice(cx, ${removed}, ${c}, ${Math.min(e.args.length, 2)}, ${offset?.c ?? 'rt_undef()'}, ${length?.c ?? 'rt_undef()'}, ${put.c});`);
};

// A C local for where an element is, once it has been made: in `array`,
// a named array's or hash's slot or a container through a reference, at
// `index`.
const made = (b: Code, e: Expr, array: string, index: Expr): string => {
    const at = `i${++b.temps}`;
    b.decls.push(`int64_t ${at} RT_UNUSED;`);
    b.lines.push(`${at} = ${elem(e)}_make(cx, ${array}, ${genExpr(index, b).c});`);
    return at;
};

// The runtime's functions for an element begin `rt_elem` for an array's
// and `rt_helem` for a hash's, and are otherwise the same: the element
// read, made, got, put and stored (T218).
const elem = (e: Expr): string => ((e.kind === 'elem' || e.kind === 'chain') && e.hash ? 'rt_helem' : 'rt_elem');

// An element through a reference (step 13a): the container its last
// subscript is of, worked out left to right, and that subscript, for the
// caller to work out when its turn comes. Each hop is read through,
// `rt_deref` faulting for undef and for what is not the reference wanted
// (D107). With `store`, each hop is made instead where it is undef or not
// there (T248): the variable at the head, unless it is read-only (T250),
// and each element on the way, which is a store (D114); a head that is no
// variable and no element is only read through, and faults for undef
// (T252). While a loop's own list is built, every container gone through
// is kept, to be frozen (D114, T251).
// With `scalar`, the last link is the scalar through a reference (step 13c):
// what it points at is a cell, wanted as 2, and kept for no freeze.
const genChain = (e: Chain, b: Code, store: boolean, scalar = false): { container: string; last: Expr } => {
    const links: Chain[] = [];
    let base: Expr = e;
    while (base.kind === 'chain') {
        links.unshift(base);
        base = base.head;
    }
    const subs: { index: Expr; hash: boolean }[] = links.map(c => ({ index: c.index, hash: c.hash === true }));
    const kind = (k: number): number => (scalar && k === subs.length - 1 ? 2 : subs[k]!.hash ? 1 : 0);
    const kept = (c: string, k: number): string => {
        if (b.frozen !== undefined && kind(k) !== 2) b.lines.push(`rt_frozen_add(cx, ${b.frozen}, ${c});`);
        return c;
    };
    let container: string;
    if (base.kind === 'elem') {
        // `$a[0][1]`: the named array is where the first subscript is.
        container = variable(b, base);
        subs.unshift({ index: base.index, hash: base.hash === true });
    } else {
        const wanted = kind(0);
        const id = base.kind === 'var' ? b.names.of.get(base) : undefined;
        if (store && base.kind === 'var' && !b.names.readonly.has(id!)) {
            container = kept(temp(b, `rt_vivify(cx, &${variable(b, base)}, ${wanted})`).c, 0);
            // A typed variable that was undef holds the new container now
            // (step 25a, T956): held to its type like any write.
            const typed = b.names.types?.vivified.get(id!);
            if (typed !== undefined) b.lines.push(typeTest(b.names, b.fn, variable(b, base), typed));
        } else {
            const head = genExpr(base, b);
            container = kept(temp(b, `rt_deref(cx, ${head.c}, ${wanted})`).c, 0);
        }
    }
    for (let k = 0; k + 1 < subs.length; k++) {
        const at = genExpr(subs[k]!.index, b);
        const wanted = kind(k + 1);
        const read = subs[k]!.hash ? 'rt_helem' : 'rt_elem';
        if (store) {
            container = kept(temp(b, `${read}_hop(cx, ${container}, ${at.c}, ${wanted})`).c, k + 1);
        } else {
            const v = temp(b, `${read}(cx, ${container}, ${at.c})`);
            container = kept(temp(b, `rt_deref(cx, ${v.c}, ${wanted})`).c, k + 1);
        }
    }
    return { container, last: subs.at(-1)!.index };
};

// The whole container through a reference (step 13b): its head worked
// out as a chain's is, and the container it points at, read through
// (D107) or, with `store`, made where it is undef (T248), which a chain's
// own last hop is. While a loop's own list is built, every container on
// the way is kept, to be frozen (D114, T251).
const genDeref = (d: Deref, b: Code, store: boolean): string => {
    const whole: Chain = d.hash ? { kind: 'chain', head: d.head, index: d.head, hash: true, pos: d.pos } : { kind: 'chain', head: d.head, index: d.head, pos: d.pos };
    return genChain(whole, b, store).container;
};

// The scalar through a reference (step 13c): the cell its head points at,
// worked out as the whole container's is, read through (D107) or made where
// it is undef (T248). The cell is no container a loop freezes: D77 keeps
// what may store to it out of the loop's block (T347).
const genCell = (d: Sderef, b: Code, store: boolean): string => {
    const whole: Chain = { kind: 'chain', head: d.head, index: d.head, pos: d.pos };
    return genChain(whole, b, store, true).container;
};

// The container a builtin or a slice names: a named array's or hash's
// slot, or one through a reference, worked out where this is asked.
const box = (b: Code, e: Expr & { deref?: Deref }, store: boolean): string => (e.deref === undefined ? variable(b, e) : genDeref(e.deref, b, store));

// What is worked out with nothing kept to be frozen: `keys`, which are
// copies, and a count (12b, step 13b).
const unfrozen = <T>(b: Code, f: () => T): T => {
    const kept = b.frozen;
    b.frozen = undefined;
    try { return f(); } finally { b.frozen = kept; }
};

// The C for an expression's value, once the statements appended to `b`
// have run. Operands are generated left before right, so that is the
// order they run in, and the first of two faults is the left one. Nothing
// that can fault is ever an argument of a call: C doesn't say which
// argument it would evaluate first.
// Step 25a (types.ts): the C that holds a typed place to its type, a mask
// of the tags it may hold or, for a class's or a role's name, the class in
// its slot, asked as `isa` and `does` ask.
// What every test and stamp is handed: the mask, the class and how it is
// asked. For a reference to a typed container (step 25b-ii, D377) those
// three are the stamp its container must have, and `how` says so, with
// rt.h's bits: an array's or a hash's, and whether undef passes.
const typeArgs = (names: Resolution, fn: number, t: Test): string => {
    const mask = t.mask.length ? t.mask.map(m => `(1u << RT_TAG_${m})`).join(' | ') : '0u';
    const info = t.cls === undefined ? undefined : names.classes[t.cls]!;
    const cls = info === undefined ? 'rt_undef()' : slotOfId(names, fn, t.role ? info.roleSlot : info.slot);
    const ref = t.ref === undefined ? '' : ` | ${t.ref === 'hash' ? 'RT_TYPE_HASH_OF' : 'RT_TYPE_ARRAY_OF'}${t.undef ? ' | RT_TYPE_OR_UNDEF' : ''}`;
    return `${mask}, ${cls}, ${t.cls === undefined ? 0 : t.role ? 2 : 1}${ref}`;
};
const typeTest = (names: Resolution, fn: number, value: string, t: Test): string =>
    `rt_type_test(cx, ${value}, ${typeArgs(names, fn, t)}, ${cString(t.shown)}, ${cString(t.what)}, ${t.proven ? 1 : 0});`;
// Step 25b (D374): a typed array's or hash's block given its stamp, the
// tags its elements may have and for a class's or a role's name the class,
// as the block is made (T959). `stamped` holds this to types.ts as `tested`
// holds the tests: a typed container with no stamp is one nothing guards.
const stamped = new WeakSet<object>();
const stamp = (names: Resolution, fn: number, id: number, at: string): string[] => {
    const t = names.types?.stamps.get(id);
    if (t === undefined) return [];
    stamped.add(t);
    return [`rt_stamp(cx, ${at}, ${typeArgs(names, fn, t)});`];
};

// Where a declaration's value is, in the function that declares it.
const declValue = (names: Resolution, d: Expr): string => {
    const id = names.of.get(d)!;
    return inCell(names, id) ? `RT_CELL(f[${names.slots[id]}])` : `f[${names.slots[id]}]`;
};
// Every test types.ts asked for that has been generated: `generate` holds
// the two to each other, since a test the code never makes is a typed
// place nothing guards. (Keyed by the tree's own nodes, which no two
// compiles share.)
const tested = new WeakSet<object>();

// An expression, and after it the tests of the typed variables it wrote
// (step 25a): an assignment's, a `++`'s, a list assignment's targets'.
const genExpr = (e: Expr, b: Code, want: Want = 'scalar'): C => {
    const c = genExprOf(e, b, want);
    // Step 25c (D383): a call the checker gave its method's declared type,
    // held to it under the knob, where one value is wanted of it.
    const call = b.names.types?.calls.get(e);
    if (call !== undefined && want === 'scalar') b.lines.push(typeTest(b.names, b.fn, c.c, call));
    const after = b.names.types?.after.get(e);
    if (after === undefined) return c;
    for (const { node, test } of after) b.lines.push(typeTest(b.names, b.fn, variable(b, node), test));
    tested.add(e);
    return c;
};

const genExprOf = (e: Expr, b: Code, want: Want = 'scalar'): C => {
    switch (e.kind) {
    // The checker has seen every literal: it is 0 to 2^63 - 1.
    case 'int': return { c: `rt_int(INT64_C(${e.value}))`, place: false };
    // A Num goes over as its 64 bits: no decimal is read twice.
    case 'num': return { c: `rt_num_bits(UINT64_C(0x${new BigUint64Array(new Float64Array([e.value]).buffer)[0]!.toString(16)}))`, place: false };
    // A string literal is a constant the program never allocates: its
    // bytes as UTF-8, how many there are, and how many characters.
    case 'str': {
        const bytes = new TextEncoder().encode(e.value).length;
        b.strings.push(`static const rt_str s${b.strings.length + 1} = { ${bytes}, ${[...e.value].length}, ${cString(e.value)} };`);
        return { c: `rt_string(&s${b.strings.length})`, place: false };
    }
    // A string with variables in it (step 11a): its pieces from left to
    // right, each joined on as soon as it is worked out, so that the
    // first of two faults is the left one's. An array's or a slice's
    // values are joined with a space first. The first piece is made a
    // string at once: `"$x"` is a Str, and never the variable (T196).
    case 'interp': {
        const literal = (value: string): C => genExpr({ kind: 'str', text: '', value, pos: e.pos }, b);
        let whole: C | undefined;
        for (const part of e.parts) {
            const joined = part.kind === 'array' || part.kind === 'slice' || (part.kind === 'deref' && !part.last);
            const piece = joined ? temp(b, `rt_join(cx, ${literal(' ').c}, ${genList([part], b).c})`) : genExpr(part, b);
            whole = whole !== undefined ? temp(b, `rt_concat(cx, ${whole.c}, ${piece.c})`)
                : joined || part.kind === 'str' ? piece
                : temp(b, `rt_concat(cx, ${piece.c}, ${literal('').c})`);
        }
        return whole!;
    }
    case 'constant': {
        const name = NAMES.get(e.name);
        if (name?.kind !== 'constant') throw new Error(`no value for ${e.name}`);
        return { c: name.c, place: false };
    }
    case 'var': return { c: variable(b, e), place: true };
    // `<STDIN>` where one value is wanted: the next line, or undef (step
    // 21a, D211); `eof(STDIN)` (D214).
    case 'readline': return temp(b, e.handle === undefined ? 'rt_readline(cx)' : `rt_readline_fh(cx, ${genExpr(e.handle, b).c})`);
    case 'stdineof': return temp(b, 'rt_eof_stdin(cx)');
    // `my $x`: an undef, each time the `my` is reached, whatever the slot
    // held for a variable before it.
    // One whose reference is taken is a new cell (step 13c; T240).
    case 'my':
        if (!isFile(b, e)) b.vars.push(`${slotOf(b, e)} = rt_undef(); // my $${e.name}`, ...(inCell(b.names, b.names.of.get(e)!) ? [`rt_cell_wrap(cx, &${slotOf(b, e)});`] : []));
        if (!isFile(b, e)) b.out.declared?.push(slotOf(b, e));
        return { c: variable(b, e), place: true };
    // `my @a`: a new array each time the `my` is reached; the file's are
    // made as the program starts (T156).
    case 'myarray':
        if (!isFile(b, e)) b.vars.push(`${variable(b, e)} = ${e.hash ? `rt_hash_new(cx); // my %${e.name}` : `rt_array_new(cx); // my @${e.name}`}`, ...stamp(b.names, b.fn, b.names.of.get(e)!, variable(b, e)));
        if (!isFile(b, e)) b.out.declared?.push(variable(b, e));
        return { c: variable(b, e), place: true };
    // Where one value is wanted, an array is its count, at once (T21),
    // and a hash how many keys it has (T219).
    case 'array': return temp(b, `${e.hash ? 'rt_hash_count' : 'rt_count'}(cx, ${variable(b, e)})`);
    // `keys` and `values` where one value is wanted are that count too.
    case 'hashop': {
        if (e.chain !== undefined) {
            // `exists` and `delete` through a reference read the chain
            // through, and make nothing (D107).
            const { container, last } = genChain(e.chain, b, false);
            const key = genExpr(last, b);
            return temp(b, `rt_hash_${e.op}(cx, ${container}, ${key.c})`);
        }
        if (e.keys !== undefined) {
            // As a statement: what it deleted is not wanted.
            addItem(e, temp(b, 'rt_array_new(cx)').c, b, 0);
            return { c: 'rt_undef()', place: false };
        }
        if (e.key === undefined) {
            const c = e.op === 'values' ? box(b, e, false) : unfrozen(b, () => box(b, e, false));
            return temp(b, `rt_hash_count(cx, ${c})`);
        }
        const key = genExpr(e.key, b);
        return temp(b, `rt_hash_${e.op}(cx, ${variable(b, e)}, ${key.c})`);
    }
    case 'lastindex': return temp(b, `rt_last_index(cx, ${variable(b, e)})`);
    // Step 13b: where one value is wanted, the count or the last index of
    // the container through a reference.
    case 'deref': {
        const c = genDeref(e, b, false);
        return temp(b, `${e.last ? 'rt_last_index' : e.hash ? 'rt_hash_count' : 'rt_count'}(cx, ${c})`);
    }
    // Step 13c: the scalar through a reference, read where it stands, as an
    // element through one is (D109 refuses what would change it later).
    case 'sderef': {
        const c = genCell(e, b, false);
        return temp(b, `RT_CELL(${c})`);
    }
    // An element is read where it stands (D76).
    case 'elem': {
        const at = genExpr(e.index, b);
        return temp(b, `${elem(e)}(cx, ${variable(b, e)}, ${at.c})`);
    }
    // Step 13a: an element through a reference, read; a new container,
    // the list made a reference or a hash made from it; a variable's own
    // container, made one.
    case 'chain': {
        const { container, last } = genChain(e, b, false);
        const at = genExpr(last, b);
        return temp(b, `${elem(e)}(cx, ${container}, ${at.c})`);
    }
    case 'anon': {
        const values = genList(e.items, b);
        // Written at a place typed `ArrayRef[T]` or `HashRef[T]` (step
        // 25b-ii, D377): a new container, stamped and then filled, so that
        // each element is held to the stamp as it is stored.
        const as = b.names.types?.made.get(e);
        if (as !== undefined) {
            stamped.add(as);
            const make = e.hash ? 'rt_hash' : 'rt_array';
            const typed = temp(b, `${make}_new(cx)`);
            b.lines.push(`rt_stamp(cx, ${typed.c}, ${typeArgs(b.names, b.fn, as)});`, `${make}_assign(cx, ${typed.c}, ${values.c});`);
            return temp(b, `${e.hash ? 'rt_href' : 'rt_aref'}(cx, ${typed.c})`);
        }
        if (!e.hash) return temp(b, `rt_aref(cx, ${values.c})`);
        const made = temp(b, 'rt_hash_new(cx)');
        b.lines.push(`rt_hash_assign(cx, ${made.c}, ${values.c});`);
        return temp(b, `rt_href(cx, ${made.c})`);
    }
    case 'ref':
        // `\$x` (step 13c): the cell the variable's slot holds.
        if (e.of.kind === 'var') return temp(b, `rt_sref(cx, ${slotOf(b, e.of)})`);
        return temp(b, `${e.of.hash ? 'rt_href' : 'rt_aref'}(cx, ${variable(b, e.of)})`);
    // `(LIST)[N]`, where one value is wanted: that one, or undef.
    case 'slice': return temp(b, `rt_first(cx, ${genList([e], b).c})`);
    case 'sort': throw new Error('sort where one value is wanted');
    // Where one value is wanted, how many values it gives (D84).
    case 'binder': {
        const values = temp(b, 'rt_array_new(cx)');
        genBinder(e, b, values.c);
        return temp(b, `rt_count(cx, ${values.c})`);
    }
    // `join`: the separator, which is read when the list has been built
    // (T186), and the list.
    case 'listop': {
        // `die LIST` (D142): the runtime makes the message of the list and
        // throws it; nothing after it runs. `warn LIST` is `true`.
        if (e.op === 'die' || e.op === 'warn') {
            const values = genList(e.args, b);
            if (e.op === 'warn') return temp(b, `rt_warn(cx, ${values.c})`);
            b.lines.push(`rt_die(cx, ${values.c});`);
            return { c: 'rt_undef()', place: false };
        }
        // `sprintf` (step 16b): the format and the values, one list.
        if (e.op === 'sprintf') return temp(b, `rt_sprintf(cx, ${genList(e.args, b).c})`);
        // `scalar reverse LIST` (D258): joined with nothing, then reversed.
        if (e.op === 'scalar reverse') {
            // perl reverses `$_` for a list with nothing in it (T672).
            const values = genList(e.args, b);
            b.lines.push(`rt_reverse_some(cx, ${values.c});`);
            const joined = temp(b, `rt_join(cx, ${genExpr({ kind: 'str', text: '', value: '', pos: e.pos }, b).c}, ${values.c})`);
            return temp(b, `rt_reverse_string(cx, ${joined.c})`);
        }
        if (e.op !== 'join') throw new Error(`${e.op} where one value is wanted`);
        const sep = genExpr(e.args[0]!, b);
        const kept = sep.place ? sep : temp(b, sep.c);
        const values = genList(e.args.slice(1), b);
        return temp(b, `rt_join(cx, ${kept.c}, ${values.c})`);
    }
    // Declarations alone, `my ($x, @a);`; and brackets round one value
    // with a comma after it, where one value is wanted.
    case 'list':
        if (e.items.length === 1 && !e.my) return genExpr(e.items[0]!, b, want);
        e.items.forEach(item => genExpr(item, b));
        return { c: 'rt_undef()', place: false };
    case 'arrayop': {
        const name = NAMES.get(e.op);
        if (name?.kind !== 'arrayop') throw new Error(`no runtime function for ${e.op}`);
        if (name.shape === 'push') {
            // (Through a reference the container first, made if undef.)
            const c = e.deref === undefined ? undefined : box(b, e, true);
            const values = genList(e.args, b);
            return temp(b, `${name.rt}(cx, ${c ?? variable(b, e)}, ${values.c})`);
        }
        if (name.shape === 'resize') {
            // `$#a = N;` (D251): N first, as perl works out the right side
            // of an assignment first, then the array, made through a
            // reference if undef.
            const v = genExpr(e.args[0]!, b);
            const kept = v.place ? temp(b, v.c) : v;
            const c = box(b, e, true);
            b.lines.push(`${name.rt}(cx, ${c}, ${kept.c});`);
            return { c: 'rt_undef()', place: false };
        }
        if (name.shape === 'splice') {
            // As a statement: what it removed is not wanted.
            const removed = temp(b, 'rt_array_new(cx)');
            genSplice(e, b, removed.c);
            return { c: 'rt_undef()', place: false };
        }
        const c = box(b, e, false);
        return temp(b, `${name.rt}(cx, ${c})`);
    }
    // The right side, then each target's index, then the stores, a value
    // for each target in turn, undef when they run out; an array takes
    // what is left (D80, T158).
    case 'listassign': {
        const values = genList([e.value], b);
        e.targets.forEach(t => { if (t.kind === 'my' || t.kind === 'myarray') genExpr(t, b); });
        // An index is a value before anything is stored: one that is a
        // variable is copied now, since a target before it may be that
        // variable (`($i, $a[$i]) = (1, 5)` stores at the old `$i`).
        const kept = (v: C): C => (v.place ? temp(b, v.c) : v);
        // A target through a reference has its hops made now, in turn
        // (step 13a), and is stored where the last one is.
        const containers: (string | undefined)[] = [];
        const indexes = e.targets.map((t, n) => {
            if (t.kind === 'chain') {
                const { container, last } = genChain(t, b, true);
                containers[n] = container;
                return kept(genExpr(last, b));
            }
            // A slice or the whole container through a reference (step
            // 13b) is made now too, a slice's after its indexes.
            if (t.kind === 'slice') {
                const at = genList(t.indexes, b);
                containers[n] = box(b, t, true);
                return at;
            }
            if (t.kind === 'deref') containers[n] = genDeref(t, b, true);
            // The scalar through a reference (step 13c), made now too.
            if (t.kind === 'sderef') containers[n] = genCell(t, b, true);
            return t.kind === 'elem' ? kept(genExpr(t.index, b)) : undefined;
        });
        e.targets.forEach((t, n) => {
            if (t.kind === 'constant') return;
            if (t.kind === 'array' || t.kind === 'myarray') b.lines.push(`${t.hash ? 'rt_hash_rest' : 'rt_array_rest'}(cx, ${variable(b, t)}, ${values.c}, ${n});`);
            else if (t.kind === 'deref') b.lines.push(`${t.hash ? 'rt_hash_rest' : 'rt_array_rest'}(cx, ${containers[n]}, ${values.c}, ${n});`);
            else if (t.kind === 'slice') b.lines.push(`${t.hash ? 'rt_hslice_store' : 'rt_slice_store'}(cx, ${containers[n]}, ${indexes[n]!.c}, ${values.c});`);
            else if (t.kind === 'elem') b.lines.push(`${elem(t)}_store(cx, ${variable(b, t)}, ${indexes[n]!.c}, rt_list_item(cx, ${values.c}, ${n}));`);
            else if (t.kind === 'chain') b.lines.push(`${elem(t)}_store(cx, ${containers[n]}, ${indexes[n]!.c}, rt_list_item(cx, ${values.c}, ${n}));`);
            else if (t.kind === 'sderef') b.lines.push(`RT_CELL(${containers[n]}) = rt_list_item(cx, ${values.c}, ${n});`);
            else b.lines.push(`${variable(b, t)} = rt_list_item(cx, ${values.c}, ${n});`);
        });
        return { c: 'rt_undef()', place: false };
    }
    // The right side first, and then the variable is read, if the
    // operator reads it, and set. The value is the variable.
    case 'assign': {
        const op = infixOp(e.op);
        // `@a = LIST`: the list, and then the array's values are its.
        if (e.target.kind === 'array' || e.target.kind === 'myarray') {
            const before = b.inPlace;
            b.inPlace = sortedInPlace(b, e.target, e.value);
            const values = genList([e.value], b);
            b.inPlace = before;
            if (e.target.kind === 'myarray') genExpr(e.target, b);
            b.lines.push(`${e.target.hash ? 'rt_hash_assign' : 'rt_array_assign'}(cx, ${variable(b, e.target)}, ${values.c});`);
            return { c: 'rt_undef()', place: false };
        }
        // Through a reference (step 13b): the list, then the container,
        // made if it is undef (T248), then its values are the list's.
        if (e.target.kind === 'deref') {
            const values = genList([e.value], b);
            const c = genDeref(e.target, b, true);
            b.lines.push(`${e.target.hash ? 'rt_hash_assign' : 'rt_array_assign'}(cx, ${c}, ${values.c});`);
            return { c: 'rt_undef()', place: false };
        }
        if (e.target.kind === 'elem' || e.target.kind === 'chain') {
            const target = e.target;
            // Through a reference (step 13a): the chain for the index, its
            // hops made, after the right side for `=` and before it for
            // the rest, as perl has it.
            const where = (): { array: string; last: Expr } => {
                if (target.kind === 'elem') return { array: variable(b, target), last: target.index };
                const { container, last } = genChain(target, b, true);
                return { array: container, last };
            };
            // `=`: the right side, then the index, then the store, the
            // right side read then if it is a variable (T158).
            if (op?.rt === undefined && op?.when === undefined) {
                const value = genExpr(e.value, b);
                const { array, last } = where();
                const at = genExpr(last, b);
                return temp(b, `${elem(target)}_store(cx, ${array}, ${at.c}, ${value.c})`);
            }
            // The others: the index, the target made, then the right
            // side, then the element read, worked on and stored (T159).
            const { array, last } = where();
            const at = made(b, target, array, last);
            if (op.when !== undefined) {
                const was = temp(b, `${elem(e.target)}_get(cx, ${array}, ${at})`);
                b.lines.push(`if (${op.when}(cx, ${was.c})) {`);
                b.lines.push(`${elem(e.target)}_put(cx, ${array}, ${at}, ${genExpr(e.value, b).c});`, '}');
                return temp(b, `${elem(e.target)}_get(cx, ${array}, ${at})`);
            }
            const value = genExpr(e.value, b);
            const was = temp(b, `${elem(e.target)}_get(cx, ${array}, ${at})`);
            const now = temp(b, `${op.rt}(cx, ${was.c}, ${value.c})`);
            b.lines.push(`${elem(e.target)}_put(cx, ${array}, ${at}, ${now.c});`);
            return now;
        }
        // The scalar through a reference (step 13c): for `=` the right
        // side, then the head, the cell made if it is undef (T248), then the
        // store; for the others the cell made first, as an element's is.
        if (e.target.kind === 'sderef') {
            const target = e.target;
            if (op?.rt === undefined && op?.when === undefined) {
                const value = genExpr(e.value, b);
                const cell = genCell(target, b, true);
                b.lines.push(`RT_CELL(${cell}) = ${value.c};`);
                return temp(b, `RT_CELL(${cell})`);
            }
            const cell = genCell(target, b, true);
            if (op.when !== undefined) {
                b.lines.push(`if (${op.when}(cx, RT_CELL(${cell}))) {`);
                b.lines.push(`RT_CELL(${cell}) = ${genExpr(e.value, b).c};`, '}');
                return temp(b, `RT_CELL(${cell})`);
            }
            const value = genExpr(e.value, b);
            const now = temp(b, `${op.rt}(cx, RT_CELL(${cell}), ${value.c})`);
            b.lines.push(`RT_CELL(${cell}) = ${now.c};`);
            return now;
        }
        if (e.target.kind === 'my') genExpr(e.target, b);
        const v = variable(b, e.target);
        if (op?.when !== undefined) {
            b.lines.push(`if (${op.when}(cx, ${v})) {`);
            b.lines.push(`${v} = ${genExpr(e.value, b).c};`, '}');
        } else {
            const value = genExpr(e.value, b);
            b.lines.push(op?.rt === undefined ? `${v} = ${value.c};` : `${v} = ${op.rt}(cx, ${v}, ${value.c});`);
        }
        return { c: v, place: true };
    }
    // `++$x` is the variable; `$x++` is what it held, kept in a temporary.
    case 'step': {
        const op = stepOp(e.op);
        if (op === undefined) throw new Error(`no runtime function for ${e.op}`);
        if (e.target.kind === 'elem' || e.target.kind === 'chain') {
            const target = e.target;
            const { array, last } = target.kind === 'elem' ? { array: variable(b, target), last: target.index } : (({ container, last }) => ({ array: container, last }))(genChain(target, b, true));
            const at = made(b, target, array, last);
            const held = temp(b, `${elem(e.target)}_get(cx, ${array}, ${at})`);
            const was = e.before || op.before === undefined ? held : temp(b, `${op.before}(cx, ${held.c})`);
            const now = temp(b, `${op.rt}(cx, ${held.c})`);
            b.lines.push(`${elem(e.target)}_put(cx, ${array}, ${at}, ${now.c});`);
            return e.before ? now : was;
        }
        // The scalar through a reference (step 13c): the cell, made if it is
        // undef, and then as a variable, its value kept for `++$$r`.
        if (e.target.kind === 'sderef') {
            const cell = genCell(e.target, b, true);
            const held = temp(b, `RT_CELL(${cell})`);
            const was = e.before || op.before === undefined ? held : temp(b, `${op.before}(cx, ${held.c})`);
            const now = temp(b, `${op.rt}(cx, ${held.c})`);
            b.lines.push(`RT_CELL(${cell}) = ${now.c};`);
            return e.before ? now : was;
        }
        const v = variable(b, e.target);
        const was = e.before ? undefined : temp(b, op.before === undefined ? v : `${op.before}(cx, ${v})`);
        b.lines.push(`${v} = ${op.rt}(cx, ${v});`);
        return was ?? { c: v, place: true };
    }
    case 'unary': {
        const rt = prefixOp(e.op)?.rt;
        // Unary plus is in the language and does nothing: what it is
        // given is what it gives, the variable itself included, and its
        // context is its operand's (T146).
        const operand = genExpr(e.operand, b, rt === undefined ? want : 'scalar');
        return rt === undefined ? operand : temp(b, `${rt}(cx, ${operand.c})`);
    }
    // One branch is worked out, and the other is C that doesn't run: so
    // a fault in it doesn't happen (D49). The value is whichever branch's,
    // itself.
    case 'ternary': {
        const test = genExpr(e.test, b);
        const p = `p${++b.temps}`;
        b.decls.push(`rt_value *${p} RT_UNUSED;`);
        b.lines.push(`if (rt_is_true(cx, ${test.c})) {`);
        b.lines.push(`${p} = ${pointTo(b, genExpr(e.then, b, want))};`, '} else {');
        b.lines.push(`${p} = ${pointTo(b, genExpr(e.else, b, want))};`, '}');
        return { c: `(*${p})`, place: true };
    }
    // A transliteration (step 20a; D354, D355, D358). A count or a copy
    // reads its subject's value. A change works its place out once (T928),
    // reads it, counts, makes the new string and stores it, changed or not
    // (T911), and is worth the count. A bracketed assignment is done first,
    // and its target is the place.
    case 'trans': {
        const table = transOf(e, b);
        if (e.table.mode !== 'change') {
            const subject = genExpr(e.subject, b);
            return temp(b, `${e.table.mode === 'count' ? 'rt_trans_count' : 'rt_trans_apply'}(cx, &${table}, ${subject.c})`);
        }
        const change = (held: string, store: (now: string) => void): C => {
            const count = temp(b, `rt_trans_count(cx, &${table}, ${held})`);
            const now = temp(b, `rt_trans_apply(cx, &${table}, ${held})`);
            store(now.c);
            return count;
        };
        let target: Expr = e.subject;
        let value: C | undefined;
        if (target.kind === 'assign') {
            if (target.target.kind === 'var' || target.target.kind === 'my') {
                genExpr(target, b);
                target = target.target;
            } else {
                // `($a[$i] = $x) =~ tr/...//` (only `=`, the parser's rule):
                // the right side first, then the place, once, as `=` has it.
                value = genExpr(target.value, b);
                target = target.target;
            }
        }
        if (target.kind === 'elem' || target.kind === 'chain') {
            const t = target;
            const { array, last } = t.kind === 'elem' ? { array: variable(b, t), last: t.index } : (({ container, last }) => ({ array: container, last }))(genChain(t, b, true));
            const at = made(b, t, array, last);
            if (value !== undefined) b.lines.push(`${elem(t)}_put(cx, ${array}, ${at}, ${value.c});`);
            const held = temp(b, `${elem(t)}_get(cx, ${array}, ${at})`);
            return change(held.c, now => b.lines.push(`${elem(t)}_put(cx, ${array}, ${at}, ${now});`));
        }
        if (target.kind === 'sderef') {
            const cell = genCell(target, b, true);
            if (value !== undefined) b.lines.push(`RT_CELL(${cell}) = ${value.c};`);
            const held = temp(b, `RT_CELL(${cell})`);
            return change(held.c, now => b.lines.push(`RT_CELL(${cell}) = ${now};`));
        }
        const v = variable(b, target);
        return change(v, now => b.lines.push(`${v} = ${now};`));
    }
    // `split` where one value is wanted: how many values (D359).
    case 'split': return temp(b, `rt_split_count(cx, ${splitArgs(e, b)})`);
    // A substitution (step 20c; D352 to D355). The place is worked out once
    // (T928) and its value read and made a string; every match is found
    // before any replacement is worked out, the string being the same
    // throughout (T900); the replacement is worked out once a match, in
    // order, and added to the new string with the text before its match;
    // and when something was replaced, the rest is added and the new string
    // stored in the place, once. It is worth the count, or false (T896).
    // Under /r the value is the new string, or the subject's value as it is
    // when nothing matched (T927).
    case 'subst': {
        const re = regexOf(e, b);
        let held: C;
        let store: ((now: string) => void) | undefined;
        if (e.copy) {
            const v = genExpr(e.subject, b);
            held = v.place ? temp(b, v.c) : v;
        } else {
            let target: Expr = e.subject;
            let value: C | undefined;
            if (target.kind === 'assign') {
                if (target.target.kind === 'var' || target.target.kind === 'my') {
                    genExpr(target, b);
                    target = target.target;
                } else {
                    // `($a[$i] = $x) =~ s///` (only `=`, the parser's rule):
                    // the right side first, then the place, once.
                    value = genExpr(target.value, b);
                    target = target.target;
                }
            }
            if (target.kind === 'elem' || target.kind === 'chain') {
                // The element read, and stored only when something was
                // replaced: a substitution that replaces nothing is no
                // change of an array a `foreach` is over (T906, D80). Its
                // index is worked out once, before the first match (T928).
                const t = target;
                const { array, last } = t.kind === 'elem' ? { array: variable(b, t), last: t.index } : (({ container, last }) => ({ array: container, last }))(genChain(t, b, value !== undefined));
                const index = genExpr(last, b);
                const at = index.place ? temp(b, index.c) : index;
                if (value !== undefined) b.lines.push(`${elem(t)}_store(cx, ${array}, ${at.c}, ${value.c});`);
                held = temp(b, `${elem(t)}(cx, ${array}, ${at.c})`);
                store = now => b.lines.push(`${elem(t)}_store(cx, ${array}, ${at.c}, ${now});`);
            } else if (target.kind === 'sderef') {
                const cell = genCell(target, b, true);
                if (value !== undefined) b.lines.push(`RT_CELL(${cell}) = ${value.c};`);
                held = temp(b, `RT_CELL(${cell})`);
                store = now => b.lines.push(`RT_CELL(${cell}) = ${now};`);
            } else {
                const v = variable(b, target);
                held = { c: v, place: true };
                store = now => b.lines.push(`${v} = ${now};`);
            }
        }
        const subject = temp(b, `rt_subst_subject(cx, ${held.c})`);
        const found = temp(b, 'rt_array_new(cx)');
        b.lines.push(`rt_subst_find(cx, ${found.c}, &${re}, ${subject.c});`);
        const [n, k] = [`${re}n`, `${re}k`];
        b.decls.push(`int64_t ${n} RT_UNUSED;`, `int64_t ${k} RT_UNUSED;`);
        b.lines.push(`${n} = rt_subst_count(cx, &${re}, ${found.c});`);
        const made_ = temp(b, 'rt_undef()');
        b.lines.push(`for (${k} = 0; ${k} < ${n}; ${k}++) {`);
        const outer = b.out.subst;
        b.out.subst = { re, subject: subject.c, found: found.c, k };
        const r = genExpr(e.replacement, b);
        b.out.subst = outer;
        b.lines.push(`${made_.c} = rt_subst_add(cx, ${made_.c}, &${re}, ${subject.c}, ${found.c}, ${k}, ${r.c});`, '}');
        b.lines.push(`if (${n} > 0) {`, `${made_.c} = rt_subst_rest(cx, ${made_.c}, &${re}, ${subject.c}, ${found.c});`);
        if (store !== undefined) store(made_.c);
        b.lines.push('}');
        return temp(b, e.copy ? `${n} > 0 ? ${made_.c} : ${held.c}` : `${n} > 0 ? rt_int(${n}) : rt_bool(0)`);
    }
    // `$1` to `$9` and `$&` in a replacement (D352): of the match it is on.
    case 'group': {
        const s = b.out.subst;
        if (s === undefined) throw new Error('a group outside a replacement');
        return temp(b, `rt_subst_group(cx, &${s.re}, ${s.subject}, ${s.found}, ${s.k}, ${e.n})`);
    }
    // A match where one value is wanted: a boolean (step 19; D235).
    case 'match': {
        const subject = genExpr(e.subject, b);
        return temp(b, `${e.negate ? 'rt_match_not' : 'rt_match'}(cx, &${regexOf(e, b)}, ${subject.c})`);
    }
    case 'apply': {
        // Arguments left before right, each in a temporary, a variable or
        // a literal by the time the call is made.
        const args = e.args.map(a => genExpr(a, b).c);
        const name = NAMES.get(e.name);
        const rt = name?.kind === 'unary' ? (e.args.length === 0 ? name.bare : name.rt)
            : name?.kind === 'changer' || name?.kind === 'term' || name?.kind === 'errno' ? name.rt
            : name?.kind === 'function' ? name.rt[e.args.length - name.min] : undefined;
        if (rt === undefined) throw new Error(`no runtime function for ${e.name}`);
        const armed = name?.kind === 'function' && name.opens === true && arm(b, e);
        const result = temp(b, `${rt}(${['cx', ...args].join(', ')})`);
        disarm(b, armed);
        return result;
    }
    // A call of a sub. Every argument is worked out, left to right, each
    // a list to perl; then the count is looked at, as perl does it; then
    // the sub is handed where they are. What it returns is kept in a
    // temporary, void or not, and the line is the caller's again.
    case 'invoke': {
        const called = b.names.subs[b.names.calls.get(e)! - 1]!;
        const most = called.params.length;
        const n = genArguments(e.args, Math.max(1, most, e.args.length), b);
        const armed = arm(b, e);
        const result = temp(b, `${cFn(b.names, b.names.calls.get(e)!)}(cx, ${WANT[want]}, ac${n}, av${n}, fl${n}, NULL)`);
        disarm(b, armed);
        b.lines.push(`cx->line = ${b.line};`);
        return result;
    }
    // A call through a reference (step 14; D164, D166): the arguments as a
    // call by name has them, then what stands before the arrow (T370),
    // then the check that it is a sub's reference, kept in a slot for the
    // whole call, which is handed where it is as `self`; the generated code
    // calls the function the reference holds (D83).
    case 'callref': {
        const n = genArguments(e.args, Math.max(1, e.args.length), b);
        const head = genExpr(e.head, b);
        const code = temp(b, `rt_code(cx, ${head.c})`);
        const armed = arm(b, e);
        const result = temp(b, `RT_CODE_FN(${code.c})(cx, ${WANT[want]}, ac${n}, av${n}, fl${n}, &${code.c})`);
        disarm(b, armed);
        b.lines.push(`cx->line = ${b.line};`);
        return result;
    }
    // A sub with no name (step 14; D161): the one value of one that uses
    // nothing from outside it, or a new reference holding what it captures,
    // each the variable itself, a cell or a container. Taking a `foreach`'s
    // variable freezes for good what that loop froze (D162).
    case 'anonsub': {
        const n = b.names.anonOf.get(e)!;
        const one = b.names.constants.get(n);
        if (one !== undefined) return temp(b, slotOfId(b.names, b.fn, one));
        const caps = b.names.captures[n]!;
        const made = temp(b, `rt_code_new(cx, ${cFn(b.names, n)}, ${caps.length})`);
        caps.forEach((id, k) => b.lines.push(`rt_code_capture(cx, ${made.c}, ${k}, ${slotOfId(b.names, b.fn, id)});`));
        for (const id of caps) {
            const held = b.names.owner[id] === b.fn ? b.names.loopVars.get(id) : undefined;
            if (held === undefined) continue;
            held.arrays.forEach(a => b.lines.push(`rt_freeze_forever(cx, ${slotOfId(b.names, b.fn, a)});`));
            if (held.frozen !== undefined) b.lines.push(`rt_freeze_all_forever(cx, ${slotOfId(b.names, b.fn, held.frozen)});`);
        }
        return made;
    }
    // `\&name`: the one value of a named sub (step 14).
    case 'subref': return temp(b, slotOfId(b.names, b.fn, b.names.constants.get(b.names.subrefs.get(e)!)!));
    // `__SUB__`: the reference the sub was called through.
    case 'cursub': return temp(b, '*self');
    // A method call (step 17a; D172): the invocant, where it is, then the
    // arguments as a sub's, then the method its object's class has for the
    // name, found by the runtime, with the invocant read there, late (T405,
    // T429); then the call, handed where the invocant is as `self`. A `my
    // method` and `SUPER::` are called with no dispatch (T424, T431).
    case 'methcall': {
        // On a class method's first parameter, a class method's call (D323).
        if (b.names.classCalls.has(e)) return genClassCall(e.invocant, e.name, e.args, b.names.classCalls.get(e)!, want, e, b);
        const inv = genExpr(e.invocant, b);
        const where = pointTo(b, inv);
        const kept = `iv${++b.temps}`;
        b.decls.push(`rt_value *${kept} RT_UNUSED;`);
        b.lines.push(`${kept} = ${where};`);
        const n = genArguments(e.args, Math.max(1, e.args.length), b);
        const id = b.names.methodIds.get(e.name);
        const fn = e.lexical || e.super ? cFn(b.names, b.names.targetsOf.get(e)![0]!)
            : `rt_method(cx, *${kept}, ${id}, ${cString(e.name)})`;
        let call = fn;
        if (!e.lexical && !e.super) {
            const f = `mf${++b.temps}`;
            b.decls.push(`rt_code_fn ${f} RT_UNUSED;`);
            b.lines.push(`${f} = ${fn};`);
            call = f;
        }
        const armed = arm(b, e);
        const result = temp(b, `${call}(cx, ${WANT[want]}, ac${n}, av${n}, fl${n}, ${kept})`);
        disarm(b, armed);
        b.lines.push(`cx->line = ${b.line};`);
        return result;
    }
    // `NAME->new(...)` (step 17a): the arguments, places, then the class's
    // constructor; `__CLASS__->new(...)` the constructor of the object's
    // own class.
    case 'classcall': {
        const inv: Expr = e.cls === undefined ? { kind: 'curclass', pos: e.pos } : { kind: 'str', text: e.cls, value: e.cls, pos: e.pos };
        return genClassCall(inv, e.name, e.args, b.names.classCalls.get(e)!, want, e, b);
    }
    case 'new': {
        // `$c->new(...)` (D323): the constructor of the class `$c` names,
        // chosen among the classes it may name.
        if (e.via !== undefined) {
            const classes = b.names.newVia.get(e)!;
            const named = genExpr(e.via, b);
            const f = chooseByName(named.c, classes.map(k => ({ cls: k, c: `new_${k}` })), 'new', b);
            const n = genArguments(e.args, Math.max(1, e.args.length), b);
            const armed = arm(b, e);
            const result = temp(b, `${f}(cx, RT_SCALAR, ac${n}, av${n}, fl${n}, NULL)`);
            disarm(b, armed);
            b.lines.push(`cx->line = ${b.line};`);
            return result;
        }
        const n = genArguments(e.args, Math.max(1, e.args.length), b);
        let fn: string;
        if (e.cls === undefined) {
            const f = `mf${++b.temps}`;
            b.decls.push(`rt_code_fn ${f} RT_UNUSED;`);
            b.lines.push(`${f} = rt_class_maker(cx, ${selfValue(b.names, ownerFn(b))});`);
            fn = f;
        } else {
            fn = `new_${b.names.newOf.get(e)!}`;
        }
        const armed = arm(b, e);
        const result = temp(b, `${fn}(cx, RT_SCALAR, ac${n}, av${n}, fl${n}, NULL)`);
        disarm(b, armed);
        b.lines.push(`cx->line = ${b.line};`);
        return result;
    }
    case 'curclass': return temp(b, `rt_class_name(cx, ${selfValue(b.names, ownerFn(b))})`);
    case 'isa': {
        const left = genExpr(e.left, b);
        const named = b.names.classes[b.names.isaOf.get(e)!]!;
        // `does` (step 17b, D333): the role, in its slot.
        if (e.does) return temp(b, `rt_does(cx, ${left.c}, ${slotOfId(b.names, b.fn, named.roleSlot)})`);
        return temp(b, `rt_isa(cx, ${left.c}, ${slotOfId(b.names, b.fn, named.slot)})`);
    }
    case 'binary': {
        const op = infixOp(e.op);
        const left = genExpr(e.left, b);
        // `&&`, `||`, `//`: the value is the left operand, unless the test
        // says the right one is wanted, and only then is it worked out.
        if (op?.when !== undefined) {
            const p = `p${++b.temps}`;
            b.decls.push(`rt_value *${p} RT_UNUSED;`);
            b.lines.push(`${p} = ${pointTo(b, left)};`, `if (${op.when}(cx, *${p})) {`);
            b.lines.push(`${p} = ${pointTo(b, genExpr(e.right, b, want))};`, '}');
            return { c: `(*${p})`, place: true };
        }
        const right = genExpr(e.right, b);
        if (op?.rt === undefined) throw new Error(`no runtime function for ${e.op}`);
        return temp(b, `${op.rt}(cx, ${left.c}, ${right.c})`);
    }
    }
};

// The class's function an expression is in (step 17a): `__CLASS__` is
// refused in a sub with no name, so it is the function itself.
const ownerFn = (b: Code): number => b.fn;

// What is being generated: the whole program's strings and names, and the
// function in hand, its frame, and its sub if it is one.
// `open` is the loops round the statement in hand, the nearest last, each
// with the C that gives back what it froze: a `last` or `next` to a loop
// further out, and a `return`, leave by a `goto`, and run it first.
// `base` is the temporaries a statement begins after: none, unless it is
// in the block of a `map` or a `grep`, where it is those the statement the
// block stands in has in use.
// `declared`, while a `map`'s, a `grep`'s or a `sort`'s block is generated:
// the slots of the variables it declares, which are emptied as each run of
// the block ends (R1).
// `subst`: while a substitution's replacement is generated (step 20c), its
// pattern, string, matches and which match it is on, which `$1` reads; on
// the record every statement of the function shares, since a block in an
// /e replacement is statements of its own.
type Out = { strings: string[]; names: Resolution; frame: Frame; fn: number; sub?: Sub; open: { id: number; thaws: readonly string[] }[]; base: number; declared?: string[]; subst?: { re: string; subject: string; found: string; k: string } };

const inLoop = (out: Out, id: number | undefined, thaws: readonly string[], body: readonly Stmt[]): string[] => {
    if (id === undefined) throw new Error('a loop was not resolved');
    out.open.push({ id, thaws });
    const lines = body.flatMap(t => genStmt(t, out));
    out.open.pop();
    return lines;
};

// The C of an expression that is a statement's or a test's, and what it
// is worth. A fault names the line its statement starts on (D34), a test's
// the line of its `if` or `elsif`: so the line is stored first.
// `vars` are the variables it declares, which belong to the C block the
// statement stands in.
const genWhole = (e: Expr, line: number, out: Out, use: (c: string) => string[], want: Want = 'scalar'): { vars: string[]; code: string[] } => {
    const b: Code = { vars: [], decls: [], lines: [], temps: 0, values: out.base, out, strings: out.strings, names: out.names, frame: out.frame, fn: out.fn, line };
    const c = genExpr(e, b, want).c;
    return { vars: b.vars, code: [`cx->line = ${line};`, ...b.decls, ...b.lines, ...use(c)] };
};

// The same for a list: `say`'s.
const genListWhole = (items: readonly Expr[], line: number, out: Out, use: (c: string) => string[], given = false): { code: string[] } => {
    const b: Code = { vars: [], decls: [], lines: [], temps: 0, values: out.base, out, strings: out.strings, names: out.names, frame: out.frame, fn: out.fn, line };
    const c = genList(items, b, 0, given).c;
    return { code: [`cx->line = ${line};`, ...b.decls, ...b.lines, ...use(c)] };
};

const indent = (lines: string[]): string[] => lines.map(l => `    ${l}`);

// The expressions of one part of a `for`, left to right, in a C block of
// their own for their temporaries; nothing, for an empty part.
const genParts = (es: readonly Expr[], line: number, out: Out): { vars: string[]; code: string[] } => {
    const b: Code = { vars: [], decls: [], lines: [], temps: 0, values: out.base, out, strings: out.strings, names: out.names, frame: out.frame, fn: out.fn, line };
    es.forEach(e => genExpr(e, b, 'void'));
    return { vars: b.vars, code: es.length ? ['{', ...indent([`cx->line = ${line};`, ...b.decls, ...b.lines]), '}'] : [] };
};

// An `if` chain from arm `n` on: this arm's test, its block, and the rest
// of the chain as its `else`. A test's variables and temporaries are in
// the C block the chain opens, or the `else` it is in, so they are seen
// by this arm's block and the arms after it, and no further.
const genArms = (s: If, n: number, out: Out): string[] => {
    const arm = s.arms[n];
    if (arm === undefined) return (s.otherwise ?? []).flatMap(t => genStmt(t, out));
    const rest = genArms(s, n + 1, out);
    // A test's fault names the line of its `if` or `elsif`; under a
    // modifier, the line the statement before it starts on, as perl has
    // it for both.
    const test = genWhole(arm.test, s.modifier ? lineAt(s.pos) : lineAt(arm.pos), out, c => [
        `if (${arm.negate ? 'rt_is_false' : 'rt_is_true'}(cx, ${c})) {`,
        ...indent(arm.body.flatMap(t => genStmt(t, out))),
        ...(rest.length ? ['} else {', ...indent(rest), '}'] : ['}']),
    ]);
    return [...test.vars, ...test.code];
};

// What a `return`'s value, or a last statement's, is worth to the call
// (D18). List-shaped: a fault for a call that wants one value, before
// anything of it is worked out, and otherwise a list. What may be a list
// and is not list-shaped (`()`, `(LIST)[N]`, brackets round one value) is
// a list to a call that wants one and a value to any other. Anything else
// is one value, or what a call it hands on gave.
const genGiven = (e: Expr, line: number, out: Out, after: readonly string[]): string[] => {
    const asList = (): string[] => genListWhole([e], line, out, c => [`r = ${c};`, ...after], true).code;
    const asValue = (): string[] => genWhole(e, line, out, c => [`r = ${c};`, ...after], 'pass').code;
    if (shaped(e, gives(out.names))) {
        const listed = ['if (want == RT_SCALAR) {', `    cx->line = ${line};`, `    rt_fault_sub(cx, ${cString(label(out.sub!))}, RT_LISTED);`, '}'];
        // A call that wants nothing (D245): perl works a range, `(LIST) x
        // N` and `reverse` out for one value then, a fault before any of
        // it is; and the rest for nothing (genVoid).
        if (voidOneValue(e)) {
            const what = voidGlobal(e) ? `${label(out.sub!)} is called for nothing, and gives back a match under /g, which perl works out for one value then, moving on where the next match begins (D233)`
                : `${label(out.sub!)} is called for nothing, and gives back a range, (LIST) x N or reverse, which perl works out for one value then`;
            return [...listed, 'if (want == RT_VOID) {', `    cx->line = ${line};`, `    rt_fault(cx, ${cString(what)});`, '}', ...asList()];
        }
        const b: Code = { vars: [], decls: [], lines: [], temps: 0, values: out.base, out, strings: out.strings, names: out.names, frame: out.frame, fn: out.fn, line };
        genVoid(e, b);
        const nothing = [`cx->line = ${line};`, ...b.decls, ...b.lines, 'r = rt_undef();', ...after];
        return [...listed, 'if (want == RT_VOID) {', ...indent(nothing), '} else {', ...indent(asList()), '}'];
    }
    if (!listy(e)) return asValue();
    // A sub with nothing list-shaped in it is called as one that gives a
    // value or none (its caller hands on a pointer to what it gave): so
    // that is what it gives, and the list here holds no more than one.
    const few = out.names.lists[out.fn] === true ? asList()
        : genListWhole([e], line, out, c => [`r = rt_only(cx, ${c});`, ...after]).code;
    return ['if (want == RT_LIST) {', ...indent(few), '} else {', ...indent(asValue()), '}'];
};

// What a call that wants nothing works out of what a sub gives back
// (D245, shapes.ts's voidReach): where the context reaches, a call is
// for nothing, a sort is the list it was given, its block never run, and
// a branch or the right of `|| && //` only if it is taken; anything else
// is worked out as a list, and nothing is made of it.
const genVoid = (in_: Expr, b: Code): void => {
    const e = behind(in_);
    switch (e.kind) {
    case 'list':
        e.items.forEach(item => genVoid(item, b));
        return;
    case 'ternary': {
        const test = genExpr(e.test, b);
        b.lines.push(`if (rt_is_true(cx, ${test.c})) {`);
        genVoid(e.then, b);
        b.lines.push('} else {');
        genVoid(e.else, b);
        b.lines.push('}');
        return;
    }
    case 'binary': {
        const op = infixOp(e.op);
        if (op?.when === undefined) break;
        const left = genExpr(e.left, b);
        b.lines.push(`if (${op.when}(cx, ${left.c})) {`);
        genVoid(e.right, b);
        b.lines.push('}');
        return;
    }
    case 'sort':
        genList(e.items, b);
        return;
    case 'invoke': case 'callref':
        genExpr(e, b, 'void');
        return;
    default: break;
    }
    // (As an item of what is given back, `given`: a line read here is one
    // line, the call wanting nothing, T521. The merge of 21 with D245.)
    genList([e], b, 0, true);
};

// What a `return` gives back on its way out: everything the loops it is
// in have frozen.
const leaving = (out: Out): string[] => [...out.open].reverse().flatMap(l => l.thaws);

const genStmt = (s: Stmt, out: Out): string[] => {
    switch (s.kind) {
    // `use v5.42;` says which language this is; it does nothing at run time.
    case 'use': return [];
    // Step 18a: read by the loader and the parser.
    case 'usemod': case 'package': return [];
    // A pragma is the compiler's business, unless the table gives it
    // something to do as the program starts.
    case 'pragma': {
        const rt = PRAGMAS.get(s.name)?.rt;
        return rt === undefined ? [] : [`${rt}(cx);`];
    }
    case 'call': {
        const name = NAMES.get(s.name);
        if (name?.kind !== 'statement') throw new Error(`no runtime function for ${s.name}`);
        // `say STDERR LIST` (15b), and STDOUT, and `printf` to either
        // (step 21a, D218).
        const handle = s.handle === undefined ? undefined : NAMES.get(s.handle);
        // To a file handle, the list's first item (step 21b, D278).
        const rt = s.to ? `rt_${s.name}_fh${s.name === 'printf' ? '' : '_list'}`
            : handle?.kind === 'handle' ? (s.name === 'say' ? handle.say : s.name === 'printf' ? handle.printf : handle.print) : name.rt;
        // A block of its own keeps each statement's temporaries out of the
        // next one's way: a C compiler is slow over ten thousand locals in
        // one scope.
        return ['{', ...indent(genListWhole(s.args, lineAt(s.pos), out, c => [`${rt}(cx, ${c});`]).code), '}'];
    }
    // The variables an expression statement declares are the enclosing
    // block's, and come before the C block its temporaries are in.
    case 'do': {
        const whole = genWhole(s.expr, lineAt(s.pos), out, () => [], 'void');
        return [...whole.vars, '{', ...indent(whole.code), '}'];
    }
    case 'block': return ['{', ...indent(s.body.flatMap(t => genStmt(t, out))), '}'];
    case 'if': return ['{', ...indent(genArms(s, 0, out)), '}'];
    // The test is worked out in the loop's own C block, each time round:
    // so what it declares is new each time, and the block of the loop,
    // inside it, sees it (T119). The block's own variables are in a C
    // block of their own for the same reason. A fault in the test names
    // the loop's line, and under a modifier the statement's, which is
    // where the node is (D62).
    case 'while': {
        // `while (my $line = <STDIN>)` is tested with `defined`, as perl
        // tests it (D212, T501), and so `do { } while ($x = <STDIN>)`;
        // the checker refuses the other shapes.
        const defined = readsLine(s.test) === 'assigned';
        const failed = (c: string): string[] => [`if (${defined ? 'rt_is_undef' : s.negate ? 'rt_is_true' : 'rt_is_false'}(cx, ${c})) break;`];
        // `do { } while` (D253): the block, then the test; nothing jumps
        // to it, so it has no labels.
        if (s.post) {
            const after = genWhole(s.test, lineAt(s.pos), out, failed);
            return [
                'for (;;) {',
                ...indent([...s.body.flatMap(t => genStmt(t, out)), '{', ...indent([...after.vars, ...after.code]), '}']),
                '}',
            ];
        }
        const test = genWhole(s.test, lineAt(s.pos), out, failed);
        const id = out.names.loops.get(s);
        // `while (my T $v = <H>)` (step 25d, D396): the line is held to the
        // type as the body is entered, each time round; the store that
        // ends the loop is not.
        const t0 = behind(s.test);
        const got = t0.kind === 'apply' && t0.args.length === 1 ? behind(t0.args[0]!) : t0;
        const line = got.kind === 'assign' && got.target.kind === 'my' ? got.target : undefined;
        const held = line === undefined ? undefined : out.names.types?.decls.get(line);
        const hold = held === undefined ? [] : [`cx->line = ${lineAt(s.pos)};`, typeTest(out.names, out.fn, declValue(out.names, line!), held)];
        if (held !== undefined) tested.add(line!);
        return [
            'for (;;) {',
            ...indent([...test.vars, ...test.code, ...hold, '{', ...indent(inLoop(out, id, [], s.body)), '}', `next_${id}: RT_UNUSED;`]),
            '}',
            `last_${id}: RT_UNUSED;`,
        ];
    }
    // What the first part declares is one variable for the whole loop, in
    // the C block the loop stands in. `next` comes out before the third
    // part, which runs; `last` after the loop, where it doesn't.
    case 'for': {
        const first = genParts(s.first, lineAt(s.pos), out);
        const test = s.test === undefined ? [] : genWhole(s.test, lineAt(s.pos), out, c => [`if (rt_is_false(cx, ${c})) break;`]).code;
        const each = genParts(s.each, lineAt(s.pos), out);
        const id = out.names.loops.get(s);
        return [
            '{',
            ...indent([
                ...first.vars, ...first.code,
                'for (;;) {',
                ...indent([...(test.length ? ['{', ...indent(test), '}'] : []), '{', ...indent(inLoop(out, id, [], s.body)), '}', `next_${id}: RT_UNUSED;`, ...each.code]),
                '}',
                `last_${id}: RT_UNUSED;`,
            ]),
            '}',
        ];
    }
    case 'jump': {
        const name = NAMES.get(s.name);
        const id = out.names.jumps.get(s);
        if (name?.kind !== 'jump' || id === undefined) throw new Error(`${s.name} was not resolved`);
        // What the loops inside the one it is for have frozen is given
        // back on the way; its own loop's is given back after `last_`.
        const at = out.open.map(l => l.id).lastIndexOf(id);
        if (at < 0) throw new Error(`${s.name} is in no loop`);
        return [...out.open.slice(at + 1).reverse().flatMap(l => l.thaws), `goto ${name.leaves ? 'last' : 'next'}_${id};`];
    }
    // The list is built once, into a slot the loop keeps (a statement's
    // temporaries are the next statement's too), and every array it names
    // is frozen from then until the loop is left, by any way out (D80,
    // T162). The variable is a copy, stored anew each time round. A loop
    // over one range counts in C and builds nothing.
    case 'foreach': {
        const id = out.names.loops.get(s);
        const each = out.names.each.get(s);
        if (id === undefined || each === undefined) throw new Error('a foreach was not resolved');
        const b: Code = { vars: [], decls: [], lines: [], temps: 0, values: out.base, out, strings: out.strings, names: out.names, frame: out.frame, fn: out.fn, line: lineAt(s.pos) };
        const slot = (decl: number): string => slotOfId(out.names, out.fn, decl);
        const x = slot(out.names.of.get(s.var)!);
        // A variable a sub with no name takes is a new cell each time round,
        // with the value in it (step 14; D162).
        const wrap = inCell(out.names, out.names.of.get(s.var)!) ? [`    rt_cell_wrap(cx, &${x});`] : [];
        const one = s.items.length === 1 ? through(s.items[0]!) : undefined;
        const range = one !== undefined && one.kind === 'binary' && isRange(one) ? one : undefined;
        const frozen = each.frozen === undefined ? undefined : slot(each.frozen);
        // (A range's ends are numbers once worked out: nothing to freeze.)
        b.frozen = frozen === undefined || range ? undefined : temp(b, 'rt_array_new(cx)').c;
        let loop: string[];
        if (range) {
            const from = genExpr(range.left, b);
            const to = genExpr(range.right, b);
            b.lines.push(`go_${id} = rt_range_ends(cx, ${from.c}, ${to.c}, &at_${id}, &end_${id});`);
            if (frozen !== undefined) b.lines.push(`${frozen} = rt_array_new(cx);`);
            loop = [`if (go_${id}) for (;; at_${id}++) {`, `    ${x} = rt_int(at_${id}); // $${s.var.name}`, ...wrap];
        } else {
            const list = genList(s.items, b, 2);
            b.lines.push(`${slot(each.list)} = ${list.c};`);
            if (frozen !== undefined) b.lines.push(`${frozen} = ${b.frozen};`);
            loop = [`for (; at_${id} < rt_list_length(cx, ${slot(each.list)}); at_${id}++) {`, `    ${x} = rt_list_item(cx, ${slot(each.list)}, at_${id}); // $${s.var.name}`, ...wrap];
        }
        // `for my T $v` (step 25a): each value as it is bound (T943).
        const test = out.names.types?.decls.get(s.var);
        if (test !== undefined) {
            loop.push(`    cx->line = ${lineAt(s.pos)};`, `    ${typeTest(out.names, out.fn, inCell(out.names, out.names.of.get(s.var)!) ? `RT_CELL(${x})` : x, test)}`);
            tested.add(s.var);
        }
        const thaws = [...each.arrays.map(a => `rt_thaw(cx, ${slot(a)});`), ...(frozen ? [`rt_thaw_all(cx, ${frozen});`] : [])];
        return [
            '{',
            ...indent([
                `cx->line = ${lineAt(s.pos)};`,
                `int64_t at_${id} = 0, end_${id} RT_UNUSED = 0;`,
                `int go_${id} RT_UNUSED = 0;`,
                ...b.decls, ...b.lines,
                ...each.arrays.map(a => `rt_freeze(cx, ${slot(a)});`),
                ...(frozen ? [`rt_freeze_all(cx, ${frozen});`] : []),
                ...loop,
                ...indent(['{', ...indent(inLoop(out, id, thaws, s.body)), '}', `next_${id}: RT_UNUSED;`, ...(range ? [`if (at_${id} == end_${id}) break;`] : [])]),
                '}',
                `last_${id}: RT_UNUSED;`,
                ...thaws,
            ]),
            '}',
        ];
    }
    // A sub is a function of its own, written by `genSub`.
    case 'sub': return [];
    // A class is made as the program starts, and its functions are written
    // by `genSub`, `genInit` and `genNew` (step 17a).
    case 'class': return [];
    // (compose.ts takes every role out: step 17b.)
    case 'role': throw new Error('a role after compose');
    // `try { } catch ($e) { }` (step 15; D141). The runtime notes what is
    // open and the code `setjmp`s; a `die` puts it all back and comes back
    // here with 1. Every way out of the block closes the `try` on the way,
    // as it gives back a loop's freezes: the block's end, and a `return`,
    // `last` or `next`, which find it in `open` (an entry no loop's `id`
    // matches). On the jump the `try` is closed already, and the catch's
    // variable is what was thrown, before anything can allocate.
    case 'try': {
        const t = `try_${lineAt(s.pos)}_${s.pos.col}`;
        const id = out.names.of.get(s.var);
        if (id === undefined) throw new Error('a catch was not resolved');
        const v = `${out.names.owner[id] === out.fn ? 'f' : 'g'}[${out.names.slots[id]}]`;
        out.open.push({ id: -1, thaws: [`rt_try_end(cx, &${t});`] });
        const body = s.body.flatMap(b => genStmt(b, out));
        out.open.pop();
        const handler = s.handler.flatMap(b => genStmt(b, out));
        return [
            '{',
            ...indent([
                `rt_try ${t};`,
                `rt_try_begin(cx, &${t});`,
                `if (setjmp(${t}.jump) == 0) {`,
                ...indent(['{', ...indent(body), '}', `rt_try_end(cx, &${t});`]),
                '} else {',
                ...indent([`${v} = rt_caught(cx); // $${s.var.name}`, ...(inCell(out.names, id) ? [`rt_cell_wrap(cx, &${v});`] : []), '{', ...indent(handler), '}']),
                '}',
            ]),
            '}',
        ];
    }
    // The value into the C local that is returned, and out by the one
    // way there is. `return;` is undef to a scalar, and to a list it is
    // nothing at all, which the language can't yet say (D71).
    // `exit` (step 21a, D217): the process ends there, and nothing is
    // given back or thawed.
    case 'exit':
        if (s.value === undefined) return ['{', ...indent([`cx->line = ${lineAt(s.pos)};`, 'rt_exit(cx, rt_int(0));']), '}'];
    {
        const whole = genWhole(s.value, lineAt(s.pos), out, c => [`rt_exit(cx, ${c});`]);
        return [...whole.vars, '{', ...indent(whole.code), '}'];
    }
    case 'return': {
        if (s.value === undefined) {
            return ['{', ...indent([`cx->line = ${lineAt(s.pos)};`, 'r = want == RT_LIST ? rt_absent() : rt_undef();', ...leaving(out), 'goto done;']), '}'];
        }
        return ['{', ...indent(genGiven(s.value, lineAt(s.pos), out, [...leaving(out), 'goto done;'])), '}'];
    }
    }
};

// A sub as a C function. Its parameters are the first of its variables,
// each copied from where the caller said its argument is when its turn
// comes, or given its default; then the body; then what the sub is worth
// if it ends with no `return` (D72): its last statement's value if that is
// an expression, `true` after a `say` (D70), and otherwise nothing, which
// is a fault unless the call was void (D18).
const genSub = (s: Sub, fn: number, strings: string[], names: Resolution): string[] => {
    const out: Out = { strings, names, frame: { temporaries: 0 }, fn, sub: s, open: [], base: 0 };
    const name = cString(label(s));
    const lines: string[] = [];
    // A class's sub (step 17a): `$self` is where the caller said the
    // invocant is, read now, late (T405).
    const selfId = names.selfOf[fn];
    if (s.method !== undefined && selfId !== undefined) {
        const slot = `f[${names.slots[selfId]}]`;
        lines.push(`${slot} = *self; // $self`, ...(inCell(names, selfId) ? [`rt_cell_wrap(cx, &${slot});`] : []));
    }
    if (s.method?.how === 'init') return genInit(s, fn, out, lines);
    // A typed parameter is tested here, in the sub, whoever calls (T952),
    // and the fault names the caller's line, as a wrong count's does: a
    // default before it may have named its own.
    const typed = s.params.some(p => (p.my !== undefined && names.types?.decls.has(p.my)) || (p.rest !== undefined && names.types?.stamps.has(names.of.get(p.rest)!)));
    if (typed) lines.push('int64_t line_in = cx->line;');
    for (const [n, p] of s.params.entries()) {
        const slot = p.my === undefined ? undefined : `f[${names.slots[names.of.get(p.my)!]}]`;
        const given = p.op === '//=' ? `a${n} != NULL && !rt_is_undef(cx, *a${n})`
            : p.op === '||=' ? `a${n} != NULL && rt_is_true(cx, *a${n})`
            : `a${n} != NULL`;
        // A parameter whose reference is taken is put in a cell once it
        // has its value (step 13c).
        const cell = p.my !== undefined && inCell(names, names.of.get(p.my)!) ? [`rt_cell_wrap(cx, &${slot});`] : [];
        const copy = slot === undefined ? [] : [`${slot} = *a${n}; // $${p.my!.name}`];
        if (p.slurpy) {
            // Filled now, at its turn, from where the arguments are (T191).
            if (p.rest !== undefined) {
                const rest = `f[${names.slots[names.of.get(p.rest)!]}]`;
                // (A typed one is stamped and then filled, each argument
                // held to it as it is stored: step 25b, D380.)
                lines.push(p.hash ? `${rest} = rt_hash_new(cx); // %${p.rest.name}` : `${rest} = rt_array_new(cx); // @${p.rest.name}`,
                    ...stamp(names, fn, names.of.get(p.rest)!, rest),
                    ...(names.types?.stamps.has(names.of.get(p.rest)!) ? ['cx->line = line_in;'] : []),
                    `${p.hash ? 'rt_slurp_hash' : 'rt_slurp'}(cx, ${rest}, argc, argv, flat, ${n});`);
            }
        } else if (p.op === undefined) {
            lines.push(...copy, ...cell);
        } else if (p.default === undefined) {
            // `$=`: an argument that may be left out, and names nothing.
        } else {
            const fallback = genWhole(p.default, lineAt(p.pos), out, c => (slot === undefined ? [] : [`${slot} = ${c};`])).code;
            lines.push(`if (${given}) {`, ...indent(copy), '} else {', ...indent(fallback), '}', ...cell);
        }
        const test = p.my === undefined ? undefined : names.types?.decls.get(p.my);
        if (test !== undefined) {
            lines.push('cx->line = line_in;', typeTest(names, fn, declValue(names, p.my!), test));
            tested.add(p.my!);
        }
    }
    const last = s.body.at(-1);
    // An assignment of a list, or to an array or a hash, is a statement
    // and has no value (D78): perl gives the count of its right side to a
    // call that wants one value, and the language has no count to give
    // (T257). So it ends a sub as an `if` does.
    // (And so does `chomp(my $x = EXPR)`, whose value to perl is a count
    // of characters: D130, T522.)
    const listAssigned = last?.kind === 'do' && (last.novalue === true || last.expr.kind === 'listassign'
        || (last.expr.kind === 'assign' && (last.expr.target.kind === 'array' || last.expr.target.kind === 'myarray')));
    const before = last?.kind === 'do' && !listAssigned ? s.body.slice(0, -1) : s.body;
    lines.push(...before.flatMap(t => genStmt(t, out)));
    if (last === undefined && s.method?.bare === true) {
        // An empty method with no signature gives perl 5.42 the object
        // and every argument back where a list is wanted, and undef where
        // one value is (T731, D301): a fault for the list.
        lines.push('if (want == RT_LIST) {', `    cx->line = ${lineAt(s.pos)};`, `    rt_fault_sub(cx, ${name}, RT_EMPTY_METHOD);`, '}');
    } else if (last === undefined) {
        lines.push('if (want == RT_LIST) r = rt_absent();');
    } else if (listAssigned) {
        lines.push(`if (want != RT_VOID) {`, `    cx->line = ${lineAt(last.pos)};`, `    rt_fault_sub(cx, ${name}, RT_NO_VALUE);`, '}');
    } else if (last.kind === 'do' && listy(last.expr)) {
        lines.push('{', ...indent(genGiven(last.expr, lineAt(last.pos), out, [])), '}');
    } else if (last.kind === 'do') {
        const whole = genWhole(last.expr, lineAt(last.pos), out, c => [`r = ${c};`], 'pass');
        lines.push(...whole.vars, '{', ...indent(whole.code), '}');
    } else if (last.kind === 'call') {
        lines.push('r = rt_bool(1);');
    } else if (last.kind !== 'return') {
        lines.push(`if (want != RT_VOID) {`, `    cx->line = ${lineAt(last.pos)};`, `    rt_fault_sub(cx, ${name}, RT_NO_VALUE);`, '}');
    }
    return closeSub(s, fn, names, out, lines);
};

// What a sub with `returns` gives back (step 25a; T943, T951), at the one
// place every way out of it comes to: a `return`, its last expression, or
// its end.
const returned = (s: Sub, fn: number, names: Resolution): string[] => {
    const t = names.types?.returns.get(s);
    if (t === undefined) return [];
    tested.add(s);
    return [`    rt_type_returned(cx, want, r, ${typeArgs(names, fn, t)}, ${cString(t.shown)}, ${cString(t.what)});`];
};

// A sub's function about its lines: the count of its arguments, its frame
// opened and closed.
const closeSub = (s: Sub, fn: number, names: Resolution, out: Out, lines: string[]): string[] => {
    const name = cString(label(s));
    const slots = Math.max(1, names.frames[fn]! + out.frame.temporaries);
    const slurpy = s.params.at(-1)?.slurpy === true;
    // (The fields of a class are handed one place a parameter, step 17a.)
    const counted = s.method?.how !== 'init';
    const least = s.params.filter(p => p.op === undefined && !p.slurpy).length;
    return [
        `${prototype(names, fn)} {`,
        `    rt_value f[${slots}];`,
        '    rt_frame frame;',
        '    rt_value r = rt_undef();',
        '    rt_value *g RT_UNUSED = cx->shared;',
        // The count first, while the line is still the caller's.
        ...(!counted ? [] : slurpy ? [`    if (argc < ${least}) rt_fault_arguments(cx, ${name}, argc, ${least}, INT64_MAX);`]
            : [`    if (argc < ${least} || argc > ${s.params.length}) rt_fault_arguments(cx, ${name}, argc, ${least}, ${s.params.length});`]),
        // And for a last parameter that is a hash, an odd number left for
        // it, before any default runs (T226).
        ...(s.params.at(-1)?.hash ? [`    if (argc > ${s.params.length - 1} && (argc - ${s.params.length - 1}) % 2 != 0) rt_fault_odd_arguments(cx, ${name});`] : []),
        ...s.params.map((_, n) => `    rt_value *a${n} RT_UNUSED = argc > ${n} ? (flat != NULL ? &flat[${n}] : argv[${n}]) : NULL;`),
        `    rt_enter(cx, &frame, f, ${slots});`,
        `    frame.base = ${names.frames[fn]};`,
        ...indent(lines),
        'done: RT_UNUSED;',
        ...returned(s, fn, names),
        '    rt_leave(cx, &frame);',
        '    return r;',
        '}',
        '',
    ];
};

// The fields of a class (step 17a): the function the constructor calls for
// each class of the chain, root first, handed where each of the class's
// own parameters is, or NULL for one not given. Each field in turn: the
// argument, copied now, at its turn, or its default worked out (T400,
// T427); a scalar's then put in a cell, which the instance holds from now
// on (D178, T432), an array's or a hash's a new container filled from the
// list. A fault in a default names the field's line.
const genInit = (s: Sub, fn: number, out: Out, lines: string[]): string[] => {
    const names = out.names;
    const info = names.classes[names.fnClass[fn]!]!;
    let param = 0;
    for (const { field, index } of info.fields) {
        const place = `RT_FIELD(${selfValue(names, fn)}, ${index})`;
        const line = lineAt(field.pos);
        const v = field.var;
        if (v.kind === 'my') {
            const fallback = field.default === undefined ? [`${place} = rt_undef();`] : genWhole(field.default, line, out, c => [`${place} = ${c};`]).code;
            if (field.param !== undefined) {
                const a = `argv[${param++}]`;
                const given = field.op === '//=' ? `${a} != NULL && !rt_is_undef(cx, *${a})` : field.op === '||=' ? `${a} != NULL && rt_is_true(cx, *${a})` : `${a} != NULL`;
                lines.push('{', `    cx->line = ${line};`, `    if (${given}) {`, `        ${place} = *${a}; // $${v.name}`, '    } else {', ...indent(indent(fallback)), '    }', '}');
            } else {
                lines.push('{', ...indent(fallback), '}');
            }
            // A typed field, as the object is made (step 25a, T952).
            const test = names.types?.decls.get(v);
            if (test !== undefined) {
                lines.push('{', `    cx->line = ${line};`, `    ${typeTest(names, fn, place, test)}`, '}');
                tested.add(v);
            }
            lines.push(`rt_cell_wrap(cx, &${place});`);
        } else {
            const make = v.hash ? 'rt_hash' : 'rt_array';
            if (field.default === undefined) {
                lines.push(`${place} = ${make}_new(cx); // ${v.hash ? '%' : '@'}${v.name}`, ...stamp(names, fn, names.of.get(v)!, place));
            } else {
                // The list first, in a temporary, then the container.
                const list = genListWhole([field.default], line, out, c => [`${place} = ${make}_new(cx);`, ...stamp(names, fn, names.of.get(v)!, place), `${make}_assign(cx, ${place}, ${c});`]);
                lines.push('{', ...indent(list.code), '}');
            }
        }
    }
    return closeSub(s, fn, names, out, lines);
};

// The constructor of a class (step 17a; D178, D187): the pairs looked at
// before anything is made (an odd count, a name that is no parameter of
// the class or a parent, a name twice, a required one missing), each
// parameter's place found; then the instance, in a slot; then the fields
// of every class of the chain, root first, and then every `ADJUST`, root
// first (T400); then the object. The runtime makes the instance and finds
// the places, and calls nothing: this code calls the functions (D83).
const genNew = (c: number, names: Resolution, strings: string[]): string[] => {
    const info = names.classes[c]!;
    const chain: ClassInfo[] = [];
    for (let k = c; k >= 0; k = names.classes[k]!.parent) chain.unshift(names.classes[k]!);
    // Step 17c (D340): an instance with a representation is a copy of what
    // `new` was given, made by the runtime, with its faults, in the slot;
    // then every `ADJUST`, root first. No fields, so no parameters.
    if (info.repr !== undefined) {
        return [
            `static rt_value new_${c}(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED) {`,
            '    rt_value f[1];',
            '    rt_frame frame;',
            '    rt_value r;',
            '    rt_value *g RT_UNUSED = cx->shared;',
            '    rt_enter(cx, &frame, f, 1);',
            `    rt_repr_new(cx, &f[0], g[${names.slots[info.slot]}], ${REPRESENTATIONS.get(info.repr)}, argc, argv, flat);`,
            ...chain.flatMap(k => k.adjusts).map(a => `    ${cFn(names, a)}(cx, RT_VOID, 0, NULL, NULL, &f[0]);`),
            '    r = f[0];',
            '    rt_leave(cx, &frame);',
            '    return r;',
            '}',
            '',
        ];
    }
    const params = chain.flatMap(k => k.params);
    const literal = (text: string): string => {
        strings.push(`static const rt_str s${strings.length + 1} = { ${new TextEncoder().encode(text).length}, ${[...text].length}, ${cString(text)} };`);
        return `&s${strings.length}`;
    };
    const keys = params.map(p => literal(p.name));
    const room = Math.max(1, params.length);
    let offset = 0;
    const inits = chain.map(k => {
        const call = `${cFn(names, k.init)}(cx, RT_VOID, ${k.params.length}, p + ${offset}, NULL, &f[0]);`;
        offset += k.params.length;
        return call;
    });
    return [
        `static rt_value new_${c}(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED) {`,
        '    rt_value f[1];',
        '    rt_frame frame;',
        '    rt_value r;',
        '    rt_value *g RT_UNUSED = cx->shared;',
        `    rt_value *p[${room}] RT_UNUSED;`,
        `    static const rt_str *const names[${room}] = { ${keys.length ? keys.join(', ') : 'NULL'} };`,
        `    static const unsigned char required[${room}] = { ${params.length ? params.map(p => (p.required ? 1 : 0)).join(', ') : '0'} };`,
        `    rt_new_args(cx, ${cString(info.name)}, argc, argv, flat, ${params.length}, names, required, p);`,
        '    rt_enter(cx, &frame, f, 1);',
        `    f[0] = rt_object_new(cx, g[${names.slots[info.slot]}]);`,
        ...inits.map(l => `    ${l}`),
        ...chain.flatMap(k => k.adjusts).map(a => `    ${cFn(names, a)}(cx, RT_VOID, 0, NULL, NULL, &f[0]);`),
        '    r = f[0];',
        '    rt_leave(cx, &frame);',
        '    return r;',
        '}',
        '',
    ];
};

// Whether a declaration is one of the file's: a block's and a sub's have
// slots that are numbered after them.
const isFileSlot = (names: Resolution, id: number): boolean => names.fileIds.has(id);

// Every sub's is one type, `rt_code_fn` (step 14), so that a reference
// may hold any of them. RT_UNUSED: a sub the program never calls is still
// compiled (it is the program's, and perl compiles it too), and gcc's
// -Wunused-function would put the C compiler's words on the user's stderr.
const prototype = (names: Resolution, n: number): string =>
    `static RT_UNUSED rt_value ${cFn(names, n)}(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED)`;

// `file` is the program's path as the driver was given it, which is the
// path perl is given too (D10): a fault names it.
// Every test types.ts asked for was generated, or the compiler stops: a
// typed place the code does not test is one nothing guards.
const untested = (names: Resolution): string[] => {
    const t = names.types;
    if (t === undefined) return [];
    for (const [e, tests] of t.after) if (!tested.has(e)) throw new Error(`a type's test was not generated: ${tests[0]!.test.what} at line ${e.pos.line}`);
    for (const [d, test] of t.decls) if (!tested.has(d)) throw new Error(`a type's test was not generated: ${test.what} at line ${d.pos.line}`);
    for (const [s, test] of t.returns) if (!tested.has(s)) throw new Error(`a type's test was not generated: what ${test.what} returns`);
    for (const test of t.stamps.values()) if (!stamped.has(test)) throw new Error(`a typed container was not stamped: ${test.what}`);
    for (const [e, test] of t.made) if (!stamped.has(test)) throw new Error(`a typed container was not stamped: the ${test.what} at line ${e.pos.line}`);
    return [];
};

export const generate = (program: Program, names: Resolution, file: string): string => {
    const out: Out = { strings: [], names, frame: { temporaries: 0 }, fn: 0, open: [], base: 0 };
    const subs = names.subs.flatMap((s, n) => genSub(s, n + 1, out.strings, names));
    const makers = names.classes.flatMap((_, c) => genNew(c, names, out.strings));
    // Each class, made as the program starts (step 17a; D182): its name,
    // its parent, how many fields an instance has, its constructor, and
    // then its own methods, by their numbers; a parent's are its until
    // then.
    // Each role first (step 17b): an instance of `Role` (D182), which a
    // class that does it holds in its list, for `does`.
    const roles = names.classes.flatMap(info => {
        if (info.role === undefined) return [];
        const name = info.role;
        out.strings.push(`static const rt_str s${out.strings.length + 1} = { ${new TextEncoder().encode(name).length}, ${[...name].length}, ${cString(name)} };`);
        return [`    f[${names.slots[info.roleSlot]}] = rt_role_new(cx, &s${out.strings.length});`];
    });
    const made = names.classes.flatMap((info, c) => {
        const name = info.name;
        out.strings.push(`static const rt_str s${out.strings.length + 1} = { ${new TextEncoder().encode(name).length}, ${[...name].length}, ${cString(name)} };`);
        const at = `f[${names.slots[info.slot]}]`;
        return [`    ${at} = rt_class_new(cx, &s${out.strings.length}, ${info.parent < 0 ? 'rt_undef()' : `f[${names.slots[names.classes[info.parent]!.slot]}]`}, ${info.total}, new_${c}, ${names.methodIds.size});`,
            ...[...info.methods].map(([m, fn]) => `    rt_class_method(cx, ${at}, ${names.methodIds.get(m)}, ${cFn(names, fn)});`),
            ...info.does.map(r => `    rt_class_does(cx, ${at}, f[${names.slots[names.classes[r]!.roleSlot]}]);`)];
    });
    // Step 18a: each file's statements in the loader's order, a module's
    // under the `use` lines that led to it (T855), and when they end the
    // variables of its top level that no sub names are let go, as perl
    // lets a file's go when it has been loaded (T872), so that a handle
    // one of them held is closed by the next collection, which comes before
    // the next `open` (T700). (Step 21c's file tests will have to see
    // such a handle, as D276 says of any left open for writing.)
    const fileList = program.files ?? [];
    const uses: string[] = [];
    const body = fileList.length === 0 ? program.body.flatMap(s => genStmt(s, out))
        : fileList.map((f, k) => ({ f, k })).sort((x, y) => x.f.from - y.f.from).flatMap(({ f, k }) => {
            const own = program.body.slice(f.from, f.to).flatMap(s => genStmt(s, out));
            if (k === 0) return ['rt_uses(cx, NULL, 0);', ...own];
            uses.push(`static const int64_t uses_${k}[] = { ${f.chain.map(lineAt).join(', ')} };`);
            const dropped = (names.dropped.get(k) ?? []).map(id => `f[${names.slots[id]}] = rt_undef();`);
            return [`rt_uses(cx, uses_${k}, ${f.chain.length});`, ...own, ...dropped];
        });
    // A frame has a slot at least: C has no array of none.
    const slots = Math.max(1, names.frames[0]! + out.frame.temporaries);
    return [
        '#include "rt.h"',
        // A sub whose only ways out are a `die` and a call of itself is a
        // Perl program perl compiles in silence (t/3010), and gcc 13 calls
        // it infinite recursion, as rt_die is noreturn. The program's C
        // only: the runtime keeps the warning.
        '#pragma GCC diagnostic ignored "-Winfinite-recursion"',
        '',
        ...out.strings,
        ...(out.strings.length ? [''] : []),
        ...(fileList.length ? [`static const char *const curly_files[] = { ${fileList.map(f => cString(f.path)).join(', ')} };`, ...uses, ''] : []),
        ...names.subs.map((_, n) => `${prototype(names, n + 1)};`),
        ...names.classes.map((_, c) => `static rt_value new_${c}(rt_ctx *cx, int want, int64_t argc, rt_value **argv, rt_value *flat, rt_value *self);`),
        ...(names.subs.length ? [''] : []),
        ...subs,
        ...makers,
        'static void curly_main(rt_ctx *cx) {',
        `    rt_value f[${slots}];`,
        '    rt_frame frame;',
        `    rt_enter(cx, &frame, f, ${slots});`,
        `    frame.base = ${names.frames[0]};`,
        ...(fileList.length ? ['    rt_files(cx, curly_files);'] : []),
        // The file's variables: undef before anything runs, a sub
        // included, and reached by the subs through the context (T134).
        ...names.names.flatMap((_, id) => (names.owner[id] === 0 && names.slots[id]! < names.file && isFileSlot(names, id)
            ? [`    f[${names.slots[id]}] = ${names.isHash[id] ? 'rt_hash_new(cx)' : names.isArray[id] ? 'rt_array_new(cx)' : 'rt_undef()'};`,
                // `@ARGV` and `%ENV`, filled (step 21a; D215, D216).
                ...(names.builtins.get(id) === 'ARGV' ? [`    rt_argv(cx, &f[${names.slots[id]}]);`] : []),
                ...(names.builtins.get(id) === 'ENV' ? [`    rt_environ(cx, &f[${names.slots[id]}]);`] : []),
                // One whose reference is taken has one cell from the start
                // (step 13c; T255).
                ...(inCell(names, id) ? [`    rt_cell_wrap(cx, &f[${names.slots[id]}]);`] : [])] : [])),
        // The one value of each sub that has one (step 14; D161).
        ...[...names.constants].map(([n, id]) => `    f[${names.slots[id]}] = rt_code_new(cx, ${cFn(names, n)}, 0);`),
        ...(names.classes.length ? ['    rt_core(cx);'] : []),
        ...roles,
        ...made,
        // The file's typed arrays and hashes, stamped before anything of
        // the program runs (step 25b, T959), a class being there by now.
        ...names.names.flatMap((_, id) => (names.owner[id] === 0 && names.slots[id]! < names.file && isFileSlot(names, id) ? indent(stamp(names, 0, id, `f[${names.slots[id]}]`)) : [])),
        '    cx->shared = f;',
        ...indent(body),
        '    rt_leave(cx, &frame);',
        '}',
        '',
        ...untested(names),
        'int main(int argc, char **argv) {',
        `    return rt_run_args(curly_main, ${cString(file)}, argc, argv);`,
        '}',
        '',
    ].join('\n');
};

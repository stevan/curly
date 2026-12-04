// Names to their declarations (D29): every `$x` is tied to the `my` it
// means before any code is made, and the three ways that can fail are
// refused here, as perl refuses or warns of each (D56):
//   a variable with no `my` in sight (perl: `Global symbol requires
//   explicit package name`);
//   a second `my` of a name in one scope (perl warns that it masks the
//   first);
//   `my $x = $x` with no outer `$x`, which is the first again: a `my` is
//   seen from the statement after its own (T58).
// A scope is a block, and an `if` with its tests: a `my` in a test is
// seen in the blocks of that `if`, in its later tests, and no further. A
// loop is one too, for its test or its first part.
//
// And each `last` and `next` to its loop (D59, D61, D62), refused when
// there is none: perl looks for the loop as the program runs, and dies
// there.
//
// And each call to its sub (D72), wherever in the file the sub is; one
// the program doesn't have is refused, where perl dies when it gets
// there. A sub is a function of its own: its parameters and its
// variables are its frame's, it may name the file's variables that were
// declared before it, and no `last` or `next` in it reaches a loop
// outside it (T60).
import { refuse } from './errors.ts';
import type { AnonSub, Binder, CallRef, Class, ClassCall, Expr, Field, Foreach, Sort, Invoke, Isa, Jump, Loop, My, MyArray, New, Pos, Program, Stmt, Sub, SubRef } from './ast.ts';
import { listSubs, loneRange } from './shapes.ts';
import type { Types } from './types.ts';
import { CORE_CLASSES, REFTYPE_NAMES, HELD_PACKAGES, METHOD_RESERVED, NAMES, PERL_WORDS, isVersionString } from './names.ts';

// Step 17a. A class, as the program declares it (D170 to D178): `parent`
// its index, -1 for none; `fields` its own, each with its declaration and
// its place in an instance, after every field of its parents (`base`);
// `params` its own fields' parameters, in order; `init` the function of
// its fields, and `adjusts` its `ADJUST` blocks; `methods` its own, a
// reader and a writer too, and `lexicals` its `my method`s, each by name
// to its function; `table` every method its objects answer to, its
// parent's where it has none of its own; `slot` the file declaration whose
// slot holds the class, made as the program starts. `subs` its own class
// methods (D323), and `classTable` every class method a call on its name
// reaches, its parent's where it has none of its own.
export type ClassInfo = {
    name: string; decl: Class; parent: number;
    fields: { id: number; field: Field; index: number }[];
    params: { name: string; field: Field; required: boolean }[];
    base: number; total: number; init: number; adjusts: number[];
    methods: Map<string, number>; lexicals: Map<string, { fn: number; item: number }>; table: Map<string, number>; slot: number;
    subs: Map<string, number>; classTable: Map<string, number>;
    // Step 17b: `role`, the role's name when this is the class a role is
    // read in where it stands (compose.ts), and `roleSlot` the file
    // declaration whose slot holds the role, an instance of `Role` (D182);
    // `does`, every role the class does, by the index of each role's class.
    role?: string; roleSlot: number; does: number[];
    // Step 17c (D339): the representation, the class's own or its parent's.
    repr?: string;
};

// A class method's call (D323): the class methods it may reach, each with
// the class whose name chooses it as the program runs; `literal`, the
// class a call on a class's name names, whose one method is found as the
// program compiles.
export type ClassReach = { literal?: number; reach: readonly { cls: number; fn: number }[] };

const opens = (name: string): boolean => {
    const found = NAMES.get(name);
    return found?.kind === 'function' && found.opens === true;
};

// A declaration is a number, in the order the `my`s are met; `of` says
// which one each variable in the tree means, and `names` what each is
// called. A loop is a number too: `loops` gives each its own, and `jumps`
// says which loop each `last` and `next` is for.
//
// `slots` says where each declaration's value is kept as the program runs
// (D66): the slot of its function's frame that is its depth among the
// variables in scope, so that the variables of a block that has ended
// leave their slots to the next one.
//
// A function is the file, 0, or a sub, numbered from 1 in the order they
// are written: `owner` says whose frame a declaration is in, `frames` how
// many slots each function's variables take at most, `subs` the subs, and
// `calls` which one each call is of. **A file variable**, a `my` at the
// top level, has a slot that nothing else is ever given, the first `file`
// slots of the file's frame: a sub may be called before the `my` runs, and
// what it put there is still there after (T134).
//
// An array is a declaration like any other, with a name of its own: `@x`
// and `$x` are two (D80). `isArray` says which a declaration is, and `of`
// has every node that names one: an array, an element, a slice, `$#x`, a
// builtin that takes one.
export type Resolution = {
    // `@ARGV` and `%ENV` (step 21a): the declarations no `my` made, to the
    // name of each.
    builtins: ReadonlyMap<number, string>;
    of: ReadonlyMap<Expr, number>;
    names: readonly string[];
    isArray: readonly boolean[];
    // A hash is a declaration as an array is, `%x` a third name beside
    // `@x` and `$x` (step 12): `isArray` is true of it, and `isHash` too.
    isHash: readonly boolean[];
    slots: readonly number[];
    owner: readonly number[];
    frames: readonly number[];
    file: number;
    fileIds: ReadonlySet<number>;
    // Step 18a (T872): for each module, by its number, the variables of
    // its top level that no sub names: let go when its statements end.
    dropped: ReadonlyMap<number, readonly number[]>;
    subs: readonly Sub[];
    calls: ReadonlyMap<Invoke, number>;
    // Which functions give a list back (D18), by number.
    lists: readonly boolean[];
    loops: ReadonlyMap<Loop, number>;
    jumps: ReadonlyMap<Jump, number>;
    each: ReadonlyMap<Foreach | Binder | Sort, Each>;
    // The declarations that are a loop's variable or `$_`: read-only (D17).
    readonly: ReadonlySet<number>;
    // The arrays and hashes whose reference is taken anywhere in the
    // program, `\@a` or `\%h` (step 13a; D109): what a reference reaches
    // may be one of them, under any name.
    // And the scalar variables, `\$x` (step 13c): each lives in a cell,
    // its slot holding the cell and every use of it going through it.
    taken: ReadonlySet<number>;
    // Step 14. A sub with no name is a function too, numbered after the
    // named ones in the order met (`anonOf`); `parents` is the function each
    // is written in. `captures` is, for each function, the declarations of
    // another's it uses, in the order its reference holds them (D161): a
    // scalar among them lives in a cell, as a taken one does (`captured`).
    // A file variable is never captured: every function reaches it
    // through the context. `constants` gives the declaration whose slot, a
    // file variable's, holds the one value of a sub with no name that uses
    // nothing from outside it (D161), and of a named sub with a `\&name`.
    // `targets` is every function a call through a reference may be of
    // (D163). `capturedAt` is where each captured declaration is first used
    // in a sub that captures it; `loopVars` the variable of each `foreach`,
    // to what the loop holds.
    anonOf: ReadonlyMap<AnonSub, number>;
    parents: readonly number[];
    captures: readonly (readonly number[])[];
    captured: ReadonlySet<number>;
    constants: ReadonlyMap<number, number>;
    subrefs: ReadonlyMap<SubRef, number>;
    targets: readonly number[];
    capturedAt: ReadonlyMap<number, Pos>;
    loopVars: ReadonlyMap<number, Each>;
    // Step 17a. The classes, in the order declared; each method name's
    // number, by which the runtime dispatches (D172); every function a
    // method call or a `new` may run (a method call's every method of its
    // name, a `new`'s every field default and `ADJUST` of its class and
    // the parents, and for `__CLASS__->new` of every class below too,
    // D178); the class a `new` or an `isa` names; each function's `$self`
    // and class (-1 for none); and where each field is in an instance.
    classes: readonly ClassInfo[];
    classOf: ReadonlyMap<string, number>;
    // Step 17b: each role's class (compose.ts), by the role's name; an
    // `isa` with `does` names one in `isaOf`.
    roleOf: ReadonlyMap<string, number>;
    methodIds: ReadonlyMap<string, number>;
    targetsOf: ReadonlyMap<Expr, readonly number[]>;
    newOf: ReadonlyMap<New, number>;
    isaOf: ReadonlyMap<Isa, number>;
    selfOf: readonly (number | undefined)[];
    fnClass: readonly number[];
    fieldOf: ReadonlyMap<number, { cls: number; index: number }>;
    // D323: each class method's call (a `classcall`, or a method call on a
    // class method's first parameter) and what it reaches; each
    // `$c->new(...)` and the classes `$c` may name.
    classCalls: ReadonlyMap<Expr, ClassReach>;
    newVia: ReadonlyMap<New, readonly number[]>;
    classParams: ReadonlySet<number>;
    // Step 21b (T700): for each call of a sub, by name or through a
    // reference, and each `open`, how many of its function's slots that
    // are numbered by depth are in scope while it runs, the statement's own
    // declarations and a `map`'s in it counted. The slots past them are
    // dead then, and a collection may empty them: a handle left in one by
    // a block that has ended is closed, as perl closes it at the brace.
    live: ReadonlyMap<Expr, number>;
    // Step 25a: what types.ts says the generated C tests; none before it runs.
    types?: Types;
};

// What a `foreach` has beside its variable: `list`, a declaration no
// program can name, whose slot holds the loop's list while it runs; and
// `arrays`, every array named anywhere in the list, which the loop
// freezes (D80, T162).
// And `frozen`, when an element through a reference stands anywhere in
// the list (step 13a; D114, T251): another such declaration, whose slot
// holds every container the list went through, which the loop freezes too.
export type Each = { list: number; arrays: readonly number[]; frozen?: number };

// What is round a statement that perl counts as a loop: a loop, or a
// bare block, which runs once (T32).
// And the block of a `map` or a `grep`, which no `last` or `next` may leave
// (T59).
// And a sub with no name, which no `last` or `next` may leave (T365,
// D165): `anon`.
type Round = { loop: Loop } | { bare: Pos; post?: string } | { wall: string };

export const resolve = (program: Program): Resolution => {
    const of = new Map<Expr, number>();
    const names: string[] = [];
    const isArray: boolean[] = [];
    const isHash: boolean[] = [];
    // An array's name in a scope: with its sigil, so that it is its own.
    const key = (d: My | MyArray): string => (d.kind === 'myarray' ? (d.hash ? '%' : '@') : '') + d.name;
    // The hash a node names, looked up as it is met. `counted`: by `keys`,
    // which names nothing (T218): its list is copies.
    const hash = (e: Expr, name: string, counted = false): void => {
        // (A builtin's hash is at its own place, after the word.)
        const at = e.kind === 'hashop' ? e.at : e.pos;
        if (name === 'ENV') builtin(name, true);
        const found = [...scopes].reverse().find(scope => scope.has('%' + name));
        if (found === undefined) return refuse(`%${name} is not declared: my %${name}`, at);
        of.set(e, found.get('%' + name)!);
        fieldGuard(found.get('%' + name)!, '%' + name, e.pos);
        seen(found.get('%' + name)!, at);
        // A hash named in the list of a loop, a map, a grep or a sort is
        // frozen while it runs, as an array is (D17, T217): not by its
        // `keys`, which are copies, and not in a string, which is one.
        if (!quoted && !counted) naming.forEach(set => set.add(found.get('%' + name)!));
    };
    // The array a node names, looked up as it is met.
    // A reference to it, `\@a`, names nothing (`counted`): the list it
    // stands in holds the reference, which no change to the array changes.
    const array = (e: Expr, name: string, counted = false): void => {
        if ((e.kind === 'array' || e.kind === 'elem' || e.kind === 'slice') && e.hash) return hash(e, name, counted);
        if (name === 'ARGV') builtin(name, false);
        const found = [...scopes].reverse().find(scope => scope.has('@' + name));
        if (found === undefined) {
            // In a string, what was read may not be what was meant.
            const meant = !quoted ? '' : e.kind === 'elem'
                ? `; in a string $${name}[ is an element of @${name}: for the scalar and a bracket, \${${name}}[ or $${name}\\[`
                : '; in a string, \\@ is the character';
            return refuse(`@${name} is not declared: my @${name}${meant}`, e.pos);
        }
        of.set(e, found.get('@' + name)!);
        fieldGuard(found.get('@' + name)!, '@' + name, e.pos);
        seen(found.get('@' + name)!, e.pos);
        // A string is a copy: an array in one is not named by the list
        // the string stands in (T209).
        if (!quoted && !counted) naming.forEach(set => set.add(found.get('@' + name)!));
    };
    // Whether what is being read is a piece of a string (step 11a).
    let quoted = false;
    // The arrays named while the list of a `foreach`, a `map` or a `grep`
    // is read: one set for each list that is being read.
    const naming: Set<number>[] = [];
    // And for each, whether an element through a reference stands in it.
    const chains: boolean[] = [];
    const taken = new Set<number>();
    const each = new Map<Foreach | Binder | Sort, Each>();
    const readonly = new Set<number>();
    // The most slots in use since the statement in hand began: a `map`
    // in it has slots of its own while it runs.
    let peak = 0;
    // The calls and `open`s of the statement in hand (T700), and what is
    // known of each.
    let sites: Expr[] | undefined;
    const live = new Map<Expr, number>();
    const slots: number[] = [];
    const owner: number[] = [];
    const frames: number[] = [0];
    // The function being read, and of its variables that share slots, how
    // many are in scope and how many there have been at once.
    let fn = 0;
    let inScope = 0;
    let variables = 0;
    let file = 0;
    const fileSlots = new Set<number>();
    // Step 18a (D344): a `my` at a file's top level is that file's, so each
    // file has a scope of its own, `fileScope` the one of the file being
    // read. A role's method copied into a class of another file is read
    // against the role's file (T864).
    const fileScopes = new Map<number, Map<string, number>>();
    const scopeFor = (file: number): Map<string, number> => {
        if (!fileScopes.has(file)) fileScopes.set(file, new Map());
        return fileScopes.get(file)!;
    };
    let fileScope = scopeFor(0);
    let scopes: Map<string, number>[] = [fileScope];
    // What a file may name (D344.3): what is declared in itself, and in the
    // files it uses itself. perl has then run each in full before any of
    // the file runs (T850, T858, T859).
    const fileAt = (p: Pos): number => p.file ?? 0;
    // Each module's top-level variables, by its number, and of all the
    // files' the ones a sub names (T872).
    const roleReads: { cls: number; origin: string; id: number }[] = [];
    const declaredIn = new Map<number, number[]>();
    const heldBySub = new Set<number>();
    const sees = (from: Pos, declared: Pos): boolean => fileAt(from) === fileAt(declared) || program.files === undefined || program.files[fileAt(from)]!.uses.includes(fileAt(declared));
    const pathOf = (p: Pos): string => program.files?.[fileAt(p)]?.path ?? 'this file';
    const unseen = (what: string, from: Pos, declared: Pos): never => refuse(`${what}: it is declared in ${pathOf(declared)}, which ${fileAt(from) === 0 ? 'the main file' : pathOf(from)} does not use itself; a file names what it and the files it uses declare (D344): ${fileAt(declared) === 0 ? 'and no module names the main file\'s (T850)' : 'say the use at its top'}`, from);
    // The package of a file's package line, for a message.
    const packageAt = (p: Pos): string => {
        if (program.files !== undefined) return program.files[fileAt(p)]!.package;
        const line = program.body.find(s => s.kind === 'package' && !s.block);
        return line?.kind === 'package' ? line.name : 'main';
    };
    const close = (): void => {
        inScope -= scopes.pop()!.size;
    };
    const loops = new Map<Loop, number>();
    const jumps = new Map<Jump, number>();
    let round: Round[] = [];

    // The subs, before anything is read: a call may come before its sub.
    // The subs with no name are added as they are met (step 14).
    const named: Sub[] = program.body.filter(s => s.kind === 'sub');
    // Step 17a: the functions of the classes after the named subs, each
    // class's fields first and then its subs in the order written.
    const classDecls: Class[] = program.body.filter(s => s.kind === 'class');
    const subs: Sub[] = [...named, ...classDecls.flatMap(c => [c.init, ...c.body.filter(b => b.kind === 'sub')])];
    const anonOf = new Map<AnonSub, number>();
    const parents: number[] = [0, ...subs.map(() => 0)];
    const captures: number[][] = [[], ...subs.map(() => [])];
    const uses: boolean[] = [false, ...subs.map(() => false)];
    const isAnon: boolean[] = [false, ...subs.map(() => false)];
    const captured = new Set<number>();
    const capturedAt = new Map<number, Pos>();
    const subrefs = new Map<SubRef, number>();
    const referred = new Set<number>();
    const loopVars = new Map<number, Each>();
    // The functions the one being read is written in, the file first.
    let nest: number[] = [0];
    // The names `$_`, `$a` and `$b` that a sub with no name does not see,
    // and the declarations of the statements it stands in, not yet seen
    // (T362, T376).
    let hidden = new Set<string>();
    const pending: { fn: number; ds: (My | MyArray)[] }[] = [];
    const called = new Map<string, number>();
    for (const [n, s] of named.entries()) {
        if (called.has(s.name)) refuse(`a second sub called ${s.name}: perl warns that it is redefined, and takes this one`, s.named);
        called.set(s.name, n + 1);
    }
    const calls = new Map<Invoke, number>();
    // Step 18d (D350): every name a `use` lists is a sub its module marks
    // `:export`. (The referee dies as perl compiles the line; with nothing
    // marked in the module perl warns of an import method that is not
    // there, and runs.)
    for (const u of program.body) {
        if (u.kind !== 'usemod') continue;
        for (const f of u.imports) {
            const found = called.get(`${u.name}::${f.name}`);
            if (found === undefined) refuse(`use ${u.name} with ${f.name} in its list: package ${u.name} has no sub called ${f.name} (D350)`, f.pos);
            if (!named[found! - 1]!.exported) refuse(`use ${u.name} with ${f.name} in its list: sub ${f.name} of ${u.name} is not marked :export (D350); mark it, or call it ${u.name}::${f.name}(...)`, f.pos);
        }
    }
    // Step 18a: the program's packages, by name, and what to say of a sub
    // that is not there: `Name::f` of a class is a method called as a
    // function (T411, T874), and of nothing is of a package nobody
    // declared.
    const packages = new Map<string, Pos>();
    for (const s of program.body) if (s.kind === 'package') packages.set(s.name, s.named);
    const noSub = (name: string): string => {
        if (!name.includes('::')) return `the program has no sub called ${name}`;
        const [of_, last] = [name.slice(0, name.lastIndexOf('::')), name.slice(name.lastIndexOf('::') + 2)];
        if (classOf.has(of_) || roleOf.has(of_)) return `${name}(...): a method or a sub of a ${classOf.has(of_) ? 'class' : 'role'} called as a function, which is not in the language (T411, T874); call a method as $obj->${last}(...) and a class method as ${of_}->${last}(...)`;
        if (packages.has(of_)) return `package ${of_} has no sub called ${last}: perl dies "Undefined subroutine &${name}" at the call (T854)`;
        return `${name}(...): the program has no package ${of_} (D344): a sub of another package is one of a package line or a package ${of_} { ... } block of this file or of a file it uses`;
    };

    // ---- step 17a: the classes, before anything is read, since a class
    // may be used above its declaration (17-used-before).
    const classes: ClassInfo[] = [];
    const classOf = new Map<string, number>();
    const roleOf = new Map<string, number>();
    const methodIds = new Map<string, number>();
    const fnClass: number[] = [-1, ...subs.map(() => -1)];
    const selfOf: (number | undefined)[] = [];
    const fieldOf = new Map<number, { cls: number; index: number }>();
    // D323: what each class method's call reaches; the classes a
    // `$c->new` may make; every class method's name; and, by declaration,
    // a class method's first parameter and the class it is written in.
    const classCalls = new Map<Expr, ClassReach>();
    const newVia = new Map<New, number[]>();
    const classSubNames = new Set<string>();
    const classParam = new Map<number, number>();
    const targetsOf = new Map<Expr, readonly number[]>();
    const newOf = new Map<New, number>();
    const isaOf = new Map<Isa, number>();
    const itemOf = new Map<Sub, number>();
    {
        let fnNext = named.length + 1;
        for (const c of classDecls) {
            // (A role's class, compose.ts's, takes a role's name, and a
            // role's name a class's rules: D333.)
            const what = c.role ? 'role' : 'class';
            const parts = c.name.split('::');
            if (parts.some(p => !/^[A-Z]/.test(p))) refuse(`${what} ${c.name}: every part of a ${what}'s name begins with a capital letter (D178${c.role ? ', D333' : ''}): perl takes other names for its own words, its packages or a version (T426)`, c.named);
            const own = parts.find(p => PERL_WORDS.has(p) || NAMES.has(p) || METHOD_RESERVED.has(p));
            if (own !== undefined) refuse(`${what} ${c.name}: ${own} is perl's own name (D178, T426)`, c.named);
            if (HELD_PACKAGES.has(parts[0]!)) refuse(`${what} ${c.name}: perl holds the package ${parts[0]} by the end of the preamble, and a ${what} of it is that package or one inside it (D178, T426)`, c.named);
            if (CORE_CLASSES.has(c.name)) refuse(`${what} ${c.name}: Object, Role and Class are the runtime's own, held back until the metaobject protocol shows them (D177, T415)`, c.named);
            if (REFTYPE_NAMES.has(c.name)) refuse(`${what} ${c.name}: ${c.name} is a name perl gives as a reftype, and its isa is true of it for any object of that reftype, whatever the class (D341, T838)`, c.named);
            if (classOf.has(c.name)) refuse(`class ${c.name} again: perl dies, "Cannot reopen existing class" (T409)`, c.named);
            if (packages.has(c.name)) refuse(`${what} ${c.name} and a package of the same name: perl makes them one, the package's subs the ${what}'s (D344); a name is declared once`, c.named);
            if (called.has(c.name)) refuse(`${what} ${c.name} and a sub of the same name: perl calls the sub, and takes what it gives for the ${what}${c.role ? ' (T817, D335)' : ' (T407)'}`, c.named);
            let parent = -1;
            if (c.isa !== undefined) {
                if (CORE_CLASSES.has(c.isa.name)) refuse(`:isa(${c.isa.name}): Object, Role and Class are held back (D177)`, c.isa.pos);
                const found = classOf.get(c.isa.name);
                if (found === undefined && roleOf.has(c.isa.name)) refuse(`:isa(${c.isa.name}): ${c.isa.name} is a role; perl dies "Class :isa attribute requires a class" (D333): :does takes a role`, c.isa.pos);
                if (found === undefined) refuse(`:isa(${c.isa.name}): the parent is a class declared above this one; to perl any other is a module to load (T410)`, c.isa.pos);
                if (!sees(c.isa.pos, classes[found!]!.decl.pos)) unseen(`:isa(${c.isa.name})`, c.isa.pos, classes[found!]!.decl.pos);
                parent = found!;
            }
            const base = parent < 0 ? 0 : classes[parent]!.total;
            // (Each origin's fields once; compose.ts said so across them.)
            const ownFields = c.body.filter(b => b.kind === 'field');
            // Step 17c (D339): a representation is a root class's, and a
            // subclass has its parent's; no field and no role in either.
            if (c.repr !== undefined && c.isa !== undefined) refuse(`:repr(${c.repr.name}) beside :isa: a representation is a root class's, and a subclass has its parent's (D339)`, c.repr.pos);
            const repr = c.repr?.name ?? (parent >= 0 ? classes[parent]!.repr : undefined);
            if (repr !== undefined) {
                const kind = c.repr !== undefined ? `class ${c.name}, whose representation is ${repr}` : `class ${c.name}, a subclass of a class whose representation is ${repr}`;
                if (c.does !== undefined) refuse(`:does in ${kind}: the roles perl composes roles into its own class alone, which a blessed ${repr === 'SCALAR' ? 'scalar' : repr === 'CODE' ? 'sub' : repr.toLowerCase()} is not (D339)`, c.does[0]!.pos);
                if (ownFields.length > 0) refuse(`field in ${kind}: an instance is the ${repr === 'SCALAR' ? 'scalar' : repr === 'CODE' ? 'sub' : repr.toLowerCase()} itself, with no place for a field (D339)`, ownFields[0]!.pos);
            }
            const keys = new Set<string>();
            for (const f of ownFields) {
                const k = (f.var.kind === 'myarray' ? (f.var.hash ? '%' : '@') : '$') + f.var.name;
                if (keys.has(k)) refuse(`field ${k} again in one ${what}: perl warns that it masks the first`, f.var.pos);
                keys.add(k);
            }
            const index = classes.length;
            const init = fnNext++;
            fnClass[init] = index;
            const info: ClassInfo = {
                name: c.name, decl: c, parent, fields: [], base, total: base + ownFields.length, init, adjusts: [],
                params: ownFields.filter(f => f.param !== undefined).map(f => ({ name: f.param!.name, field: f, required: f.default === undefined })),
                methods: new Map(), lexicals: new Map(), table: new Map(parent < 0 ? [] : classes[parent]!.table), slot: -1,
                subs: new Map(), classTable: new Map(parent < 0 ? [] : classes[parent]!.classTable),
                roleSlot: -1, does: [], ...(c.role ? { role: c.name } : {}), ...(repr !== undefined ? { repr } : {}),
            };
            // A parameter's name once along the chain (17-param-collide).
            const taken_ = new Set<string>();
            for (let p = parent; p >= 0; p = classes[p]!.parent) classes[p]!.params.forEach(q => taken_.add(q.name));
            for (const q of info.params) {
                if (taken_.has(q.name)) refuse(`:param(${q.name}) where the name is a parameter of this class or a parent already: perl dies, "that name is already in use"`, q.field.param!.pos);
                taken_.add(q.name);
            }
            const origins = new Set<string>();
            for (const [k, b] of c.body.entries()) {
                if (b.kind !== 'sub') continue;
                const fn = fnNext++;
                fnClass[fn] = index;
                itemOf.set(b, k);
                const how = b.method!.how;
                if (how === 'adjust') {
                    info.adjusts.push(fn);
                    continue;
                }
                const name = b.name;
                const said = how === 'lexical' ? `my method ${name}` : how === 'reader' ? `the reader ${name}` : how === 'writer' ? `the writer ${name}` : how === 'classsub' ? `sub ${name}` : `method ${name}`;
                if (METHOD_RESERVED.has(name)) refuse(`${said}: perl gives the name a meaning of its own, and the method is not what a call of it reaches (D178, T409, T416, T423)`, b.named);
                if (name.startsWith('__') || isVersionString(name)) refuse(`${said}: a name perl reads as one of its own words or a version`, b.named);
                // (perl keeps `_` and `SIG` in main whatever the package, as it
                // does the file handles' names, so a class never has them: T732.)
                if (name === '_' || name === 'SIG') refuse(`${said}: perl keeps the name ${name} in main, whatever the class, so the class never has the method and the call dies (T732)`, b.named);
                if (how === 'lexical' && (PERL_WORDS.has(name) || NAMES.has(name))) refuse(`${said}: a my method of a word of perl's takes every use of the word below it (D178, T424)`, b.named);
                // (A class method is a sub of the class's package, and a sub
                // named for a builtin makes perl warn "Ambiguous call" at the
                // builtin's every use in the class: D21, T28, D323.)
                if (how === 'classsub' && (PERL_WORDS.has(name) || NAMES.has(name))) refuse(`${said}: a class method named for a word of perl's, which perl warns is an ambiguous call wherever the class uses the word (D21, T28, D323)`, b.named);
                // (A `my method` is its origin's, a role's or the class's own:
                // two of one name from two roles are two, 17b-lexical.)
                const origin = b.method!.origin ?? '';
                if ((how !== 'lexical' && info.methods.has(name)) || info.lexicals.has(`${origin} ${name}`) || info.subs.has(name) || (how === 'lexical' && origins.has(`${origin} ${name}`)) || (how !== 'lexical' && how !== 'classsub' && info.lexicals.has(`${origin} ${name}`))) {
                    refuse(`${said} again in ${what} ${c.name}${b.method!.origin ? ` (from role ${b.method!.origin})` : ''}: perl warns that it is redefined, and takes the last (T409)`, b.named);
                }
                if (how !== 'lexical' && how !== 'classsub') origins.add(`${origin} ${name}`);
                if (how === 'lexical') info.lexicals.set(`${origin} ${name}`, { fn, item: k });
                else if (how === 'classsub') {
                    info.subs.set(name, fn);
                    info.classTable.set(name, fn);
                    classSubNames.add(name);
                } else {
                    info.methods.set(name, fn);
                    info.table.set(name, fn);
                    if (!methodIds.has(name)) methodIds.set(name, methodIds.size);
                }
            }
            // The ADJUST blocks in the order they run (compose.ts): the
            // class's own, then its roles', a role before its sub-roles (T799).
            if (c.adjusts !== undefined) info.adjusts = c.adjusts.map(a => subs.indexOf(a) + 1);
            classes.push(info);
            if (c.role) roleOf.set(c.name, index);
            else classOf.set(c.name, index);
        }
        // Every role a class does (step 17b), by its class.
        // A package's sub named as a class or a role (step 18a, the review
        // of the build): in that package perl reads the bare name before
        // `->`, and after `isa` and `does`, as a call of the sub, and takes
        // what it gives for the class (T876). T407's refusal, for a sub
        // whose whole name is longer than the class's.
        for (const s of named) {
            const last = s.name.slice(s.name.lastIndexOf('::') + 2);
            if (!s.name.includes('::') || !(classOf.has(last) || roleOf.has(last))) continue;
            refuse(`sub ${last} in package ${s.name.slice(0, s.name.lastIndexOf('::'))} and a ${classOf.has(last) ? 'class' : 'role'} called ${last}: in the package perl calls the sub for the bare name, and takes what it gives for the ${classOf.has(last) ? 'class' : 'role'} (T407, T876)`, s.named);
        }
        for (const info of classes) info.does = (info.decl.roles ?? []).map(r => roleOf.get(r)!);
        // (A role named by `:does` is one of a file this one uses: step 18a.)
        for (const info of classes) {
            for (const a of info.decl.does ?? []) {
                const r = roleOf.get(a.name);
                if (r !== undefined && !sees(a.pos, classes[r]!.decl.pos)) unseen(`:does(${a.name})`, a.pos, classes[r]!.decl.pos);
            }
        }
        // A method named as a class is, or `N` of `C` beside a class `C::N`,
        // hides the class (T425): checked once every class is known.
        for (const info of classes) {
            for (const b of info.decl.body) {
                if (b.kind !== 'sub' || b.method!.how === 'adjust') continue;
                // A name is a method or a class method in the whole
                // program (D323): perl makes the two one sub in a class,
                // and `$x->m` reaches every method of its name (D172).
                if (b.method!.how === 'classsub' && classes.some(k => k.methods.has(b.name))) {
                    refuse(`sub ${b.name}: a class method with the name of a method of the program's (D323): perl makes the two one sub in a class, and the language cannot tell at $x->${b.name} an object from a class's name`, b.named);
                }
                if (classOf.has(b.name) || classOf.has(`${info.name}::${b.name}`)) {
                    refuse(`${b.method!.how === 'lexical' ? 'my method' : b.method!.how === 'reader' ? 'the reader' : b.method!.how === 'writer' ? 'the writer' : b.method!.how === 'classsub' ? 'sub' : 'method'} ${b.name} where a class is called ${classOf.has(b.name) ? b.name : `${info.name}::${b.name}`}: perl takes the class's name for a call of the method (D178, T425)`, b.named);
                }
                // And a role's name (step 17b, T817): perl calls the method
                // at `does NAME`, or for the name, and dies or answers wrong.
                if (roleOf.has(b.name) || roleOf.has(`${info.name}::${b.name}`)) {
                    refuse(`${b.method!.how === 'lexical' ? 'my method' : b.method!.how === 'reader' ? 'the reader' : b.method!.how === 'writer' ? 'the writer' : b.method!.how === 'classsub' ? 'sub' : 'method'} ${b.name} where a role is called ${roleOf.has(b.name) ? b.name : `${info.name}::${b.name}`}: perl takes the role's name for a call of the method (T817, D335)`, b.named);
                }
            }
        }
    }
    // The number of a class's sub.
    const fnOf = (b: Sub): number => subs.indexOf(b) + 1;
    // The class whose functions are being read (-1 for none), and the item
    // of its block being read.
    let inClass = -1;
    let inItem = -1;
    // Step 17b: the role the function being read was copied from (D332),
    // '' for the class's own; what it sees of the fields is its origin's.
    let inOrigin = '';
    // In a role's `my method`, or a sub with no name in one: the roles perl
    // compiles its fields at their places in the role and never moves them,
    // so in a class it reads another's (the review of the build, T827).
    let inRoleLexical = false;
    // While a field's default is read, the origin it is read for, and each
    // origin's file variables its defaults have named (T828).
    let readingDefault: string | undefined;
    const fileRead = new Map<string, Set<string>>();
    // The package perl looks a name up in, there: the role's (T433), or
    // the class's.
    const pkg = (): string => inOrigin || classes[inClass]!.name;
    // Whether the function being read is a class method, or a sub with no
    // name inside one (D323): it sees no field, no `$self`, no `__CLASS__`.
    let inClassSub = false;
    // Every field name of the class being read: no `my` or parameter may
    // take one, nor `$self` (D178, T430).
    const guardName = (d: My | MyArray): void => {
        // (A class method sees no field and no `$self`, so nothing is
        // hidden there: D323.)
        if (inClass < 0 || inClassSub || d.name.startsWith(' ')) return;
        const k = (d.kind === 'myarray' ? (d.hash ? '%' : '@') : '$') + d.name;
        if (d.kind === 'my' && d.name === 'self') refuse('$self declared again in a class: perl hides the object behind it, in silence (D178, T430); choose another name', d.pos);
        const fields = classes[inClass]!.decl.body.filter((b): b is Field => b.kind === 'field' && (b.origin ?? '') === inOrigin);
        if (fields.some(f => (f.var.kind === 'myarray' ? (f.var.hash ? '%' : '@') : '$') + f.var.name === k)) {
            refuse(`${k} declared in a ${inOrigin ? `role, ${inOrigin},` : 'class'} with a field ${k}: perl hides the field behind it, in silence (D178, T430); choose another name`, d.pos);
        }
    };

    // `@ARGV` and `%ENV` (step 21a; D215, D216): the program does not
    // declare them. Each is a file variable, made the first time it is
    // named, wherever that is, and filled as the program starts.
    const builtins = new Map<number, string>();
    const builtin = (name: string, hash: boolean): void => {
        const k = (hash ? '%' : '@') + name;
        if (fileScope.has(k)) return;
        // One for the program, under every file's name for it (step 18a).
        const made = [...builtins].find(([, n]) => n === name);
        if (made !== undefined) { fileScope.set(k, made[0]); return; }
        const id = names.length;
        names.push(name);
        isArray.push(true);
        isHash.push(hash);
        fileScope.set(k, id);
        owner[id] = 0;
        fileSlots.add(id);
        slots[id] = file;
        file += 1;
        builtins.set(id, name);
    };

    // A declaration comes into scope: a file variable in a slot of its
    // own, any other at its depth among those in scope.
    const declare = (d: My | MyArray): void => {
        const id = of.get(d)!;
        scopes.at(-1)!.set(key(d), id);
        owner[id] = fn;
        if (scopes.at(-1) === fileScope) {
            fileSlots.add(id);
            slots[id] = file;
            file += 1;
            if (fileAt(d.pos) !== 0) declaredIn.set(fileAt(d.pos), [...(declaredIn.get(fileAt(d.pos)) ?? []), id]);
            return;
        }
        slots[id] = inScope;
        inScope += 1;
        variables = Math.max(variables, inScope);
        peak = Math.max(peak, inScope);
    };

    // A declaration used in the function being read (step 14): one of
    // another function's is used by every sub with no name between the two,
    // which captures it, unless it is a file variable (D161, T375).
    const seen = (id: number, at: Pos): void => {
        const o = owner[id]!;
        // (A file's variable that a sub names outlives the file's
        // statements: step 18a, T872.)
        if (o === 0 && fn !== 0) heldBySub.add(id);
        // A role's code that names a variable of its file, read in a class
        // (T880): which class, which role, which variable.
        if (o === 0 && inClass >= 0 && inOrigin !== '' && !builtins.has(id)) roleReads.push({ cls: inClass, origin: inOrigin, id });
        if (o === fn) return;
        for (const f of nest.slice(nest.lastIndexOf(o) + 1)) {
            if (!isAnon[f]) continue;
            uses[f] = true;
            if (fileSlots.has(id)) continue;
            if (!captures[f]!.includes(id)) captures[f]!.push(id);
            captured.add(id);
            if (!capturedAt.has(id)) capturedAt.set(id, at);
        }
    };

    // The variables an expression uses, each looked up as it is met; and
    // the ones it declares, which are returned and not yet seen.
    const walk = (e: Expr, declared: (My | MyArray)[]): void => {
        switch (e.kind) {
        case 'var': {
            const found = [...scopes].reverse().find(s => s.has(e.name));
            // (In a sub with no name: perl's are the globals, read when the
            // sub runs, T362.)
            // (A `$_` the program left out, D330, says what left it out.)
            const said = e.implicit === undefined ? `$${e.name}` : `${e.implicit}, which reads $_,`;
            if (found === undefined && hidden.has(e.name)) return refuse(`${said} in a sub with no name: to perl it is the global $${e.name}, read when the sub runs, and not the ${e.name === '_' ? "for's, map's or grep's" : "sort's"} round it (D162); take the value into a my first`, e.pos);
            if (found === undefined && pending.some(q => q.fn !== fn && q.ds.some(d => d.kind === 'my' && d.name === e.name))) {
                return refuse(`$${e.name} is not declared yet: a my is seen from the statement after it (D55), and the sub is made before the store; write my $${e.name}; $${e.name} = sub { ... };, or __SUB__ for the sub itself`, e.pos);
            }
            if (found === undefined && (e.name === 'a' || e.name === 'b')) return refuse(`$${e.name} outside the block of a sort: $a and $b are the two values a sort gives its block, and are seen there alone`, e.pos);
            if (found === undefined && e.name === '_') return refuse(`${said} outside the block of a for, a map or a grep: ${e.implicit === undefined ? 'it' : '$_'} is the value they give their block, and is seen there alone (D17)`, e.pos);
            if (found === undefined && e.name === 'self' && inClassSub) return refuse('$self in a class method: it is called on a class, and has no object; perl does not compile it (D323)', e.pos);
            if (found === undefined && e.name === 'self' && inClass >= 0) return refuse("$self in a field's default: perl does not compile it (T401); a field's default sees the fields above it, and an ADJUST block sees $self", e.pos);
            if (found === undefined) {
                return refuse(`$${e.name} is not declared: my $${e.name}${quoted ? '; in a string, \\$ is the character, and ${name} ends a name sooner' : ''}`, e.pos);
            }
            of.set(e, found.get(e.name)!);
            fieldGuard(found.get(e.name)!, '$' + e.name, e.pos);
            seen(found.get(e.name)!, e.pos);
            return;
        }
        // Step 14: a sub with no name, a function of its own read where it
        // stands; a call through a reference, its arguments first (T370);
        // `\&name`; `__SUB__`.
        case 'anonsub': {
            const n = subs.push(e.sub);
            anonOf.set(e, n);
            parents[n] = fn;
            captures[n] = [];
            uses[n] = false;
            isAnon[n] = true;
            pending.push({ fn, ds: declared });
            function_(e.sub, n);
            pending.pop();
            return;
        }
        case 'callref':
            sites?.push(e);
            e.args.forEach(a => walk(a, declared));
            return walk(e.head, declared);
        case 'subref': {
            if (inClass >= 0 && !e.name.includes('::')) return refuse(inOrigin ? `\\&${e.name} in a role: perl takes the role's package's sub, \\&${pkg()}::${e.name} (D178, T433); write \\&main::${e.name}` : `\\&${e.name} in a class: perl takes the class's package's sub, \\&${pkg()}::${e.name} (D178, T422); write \\&main::${e.name}`, e.pos);
            const found = called.get(e.name.replace(/^main::/, ''));
            if (found === undefined) return refuse(`\\&${e.name}: ${noSub(e.name.replace(/^main::/, ''))}`, e.pos);
            if (!sees(e.pos, subs[found - 1]!.pos)) return unseen(`\\&${e.name}`, e.pos, subs[found - 1]!.pos);
            subrefs.set(e, found);
            referred.add(found);
            return;
        }
        case 'cursub':
            if (!isAnon[fn]) return refuse("__SUB__ outside a sub with no name: perl gives undef at the top of the file and the sub itself in a named one; write the sub's name, or \\&name", e.pos);
            return;
        case 'interp': {
            const outer = quoted;
            quoted = true;
            e.parts.forEach(x => walk(x, declared));
            quoted = outer;
            return;
        }
        case 'my':
        case 'myarray':
            // perl takes `my @ARGV` and `my %ENV` in silence, and the
            // program's own then hides perl's (T505).
            if (e.kind === 'myarray' && ((e.name === 'ARGV' && !e.hash) || (e.name === 'ENV' && e.hash))) {
                refuse(`my ${e.hash ? '%' : '@'}${e.name}: perl takes it, and the program's own then hides the ${e.hash ? 'environment' : 'arguments'} (D${e.hash ? 216 : 215}); give it another name`, e.pos);
            }
            of.set(e, names.length);
            isArray.push(e.kind === 'myarray');
            isHash.push(e.kind === 'myarray' && e.hash === true);
            names.push(e.name);
            declared.push(e);
            return;
        case 'array':
        case 'lastindex':
            return array(e, e.name);
        case 'elem':
            walk(e.index, declared);
            return array(e, e.name);
        // Step 13a: an element through a reference, its head first; a new
        // container; a reference to a variable's.
        case 'chain':
            walk(e.head, declared);
            walk(e.index, declared);
            if (!quoted) chains.fill(true);
            return;
        case 'anon': return e.items.forEach(x => walk(x, declared));
        // Step 13b: the whole container through a reference, which a loop
        // over it freezes as it does an element's (T237, T251).
        case 'deref':
            walk(e.head, declared);
            if (!quoted) chains.fill(true);
            return;
        // Step 13c: the scalar through a reference, its head first. (What a
        // loop freezes on its way is its head's: an element of a named
        // container, or a chain, which says so itself. The cell is frozen
        // by nothing: D77 keeps the block from storing to it.)
        case 'sderef':
            return walk(e.head, declared);
        case 'ref': {
            if (e.of.kind === 'array') array(e.of, e.of.name, true);
            else walk(e.of, declared);
            const id = of.get(e.of)!;
            // `\$x` (step 13c; D110): a loop's variable, `$_`, `$a` and `$b`
            // are the list's own elements to perl, and a reference to one
            // reaches into the list (D17, T12).
            // `\$self` (D178, T432): to perl the variable that holds the
            // object, which a store through the reference replaces.
            if (e.of.kind === 'var' && e.of.name === 'self' && inClass >= 0) return refuse('\\$self: to perl it is the variable that holds the object, and a store through it replaces the object (D178, T432); the object itself, $self, is a reference already', e.pos);
            if (e.of.kind === 'var' && readonly.has(id)) {
                return refuse(['_', 'a', 'b'].includes(e.of.name) ? `\\$${e.of.name}: a reference to $${e.of.name} is cut (D110): to perl it is the list's own element; take the value into a my first`
                    : `\\$${e.of.name}: a reference to a loop's variable is cut (D110): to perl it is the list's own element; take the value into a my first`, e.pos);
            }
            taken.add(id);
            return;
        }
        case 'slice':
            // Its indexes are worked out first (T163).
            e.indexes.forEach(x => walk(x, declared));
            e.items?.forEach(x => walk(x, declared));
            if (e.deref !== undefined) return walk(e.deref, declared);
            return e.name === undefined ? undefined : array(e, e.name);
        case 'list': return e.items.forEach(x => walk(x, declared));
        case 'arrayop':
            if (e.deref !== undefined) walk(e.deref, declared);
            e.args.forEach(x => walk(x, declared));
            return e.deref === undefined ? array(e, e.name) : undefined;
        case 'hashop':
            if (e.chain !== undefined) return walk(e.chain, declared);
            if (e.key !== undefined) walk(e.key, declared);
            e.keys?.forEach(x => walk(x, declared));
            if (e.deref !== undefined) return walk(e.deref, declared);
            return hash(e, e.name, e.op === 'keys' || e.op === 'count');
        case 'listop': return e.args.forEach(x => walk(x, declared));
        case 'sort': {
            // As a `map`: the list where the sort stands, then the block,
            // with `$a` and `$b` its own.
            const arrays = new Set<number>();
            naming.push(arrays);
            chains.push(false);
            e.items.forEach(x => walk(x, declared));
            naming.pop();
            const chained = chains.pop()!;
            if (e.body === undefined) return;
            scopes.push(new Map());
            bind(e, [e.a!, e.b!], arrays, chained);
            round.push({ wall: 'sort' });
            inner(e.body);
            round.pop();
            close();
            return;
        }
        case 'binder': {
            // The list is read where the binder stands, so a `$_` in it is
            // the one outside; then the block, in a scope of its own.
            const arrays = new Set<number>();
            naming.push(arrays);
            chains.push(false);
            e.items.forEach(x => walk(x, declared));
            naming.pop();
            const chained = chains.pop()!;
            scopes.push(new Map());
            bind(e, [e.var], arrays, chained);
            round.push({ wall: e.op });
            inner(e.body);
            round.pop();
            close();
            return;
        }
        case 'listassign':
            walk(e.value, declared);
            return e.targets.forEach(x => walk(x, declared));
        case 'assign':
            // The right side first: it is worked out first, and in `my $x
            // = $x` its `$x` is the outer one. (A sub with no name there that
            // uses `$x` is told so, T376.)
            if (e.target.kind === 'my') pending.push({ fn, ds: [e.target] });
            walk(e.value, declared);
            if (e.target.kind === 'my') pending.pop();
            return walk(e.target, declared);
        case 'step': return walk(e.target, declared);
        // Step 17a: a method call, its invocant first (T429); `new`; the
        // class of the object; `isa`.
        // A method call and a `new` (step 17a) are calls too, for T700's
        // watermark: the frame says which of its slots are in use.
        case 'methcall': {
            sites?.push(e);
            walk(e.invocant, declared);
            e.args.forEach(a => walk(a, declared));
            // D323: on a class method's first parameter, a class method's
            // call, found as the program runs among the classes it may name.
            const named = e.invocant.kind === 'var' ? classParam.get(of.get(e.invocant) ?? -1) : undefined;
            if (named !== undefined) {
                if (e.super) return refuse(`->SUPER::${e.name} on a class method's first parameter: not in the language (D323)`, e.pos);
                if (e.lexical) return refuse(`->&${e.name} on a class method's first parameter: a my method is called on $self alone (D178, T424)`, e.pos);
                return classReach(e, named, e.name, false);
            }
            if (!e.lexical && !e.super && classSubNames.has(e.name)) {
                return refuse(`->${e.name}: ${e.name} is a class method, called on a class's name, NAME->${e.name}(...), on __CLASS__ in a method, or on a class method's first parameter (D323); perl would hand it whatever stands before the arrow`, e.pos);
            }
            const self = e.invocant.kind === 'var' && e.invocant.name === 'self' && inClass >= 0;
            if (e.lexical) {
                if (!self) return refuse(`->&${e.name}: a my method is called on $self alone (D178, T424): perl calls it on any object, of any class, with no dispatch`, e.pos);
                const lexical = classes[inClass]!.lexicals.get(`${inOrigin} ${e.name}`);
                if (lexical === undefined) return refuse(`->&${e.name}: ${inOrigin ? `role ${inOrigin}` : `class ${classes[inClass]!.name}`} has no my method called ${e.name}; perl calls the sub of that name in the ${inOrigin ? 'role' : 'class'}'s package, with no dispatch (D178, T424)`, e.pos);
                if (lexical.item > inItem) return refuse(`->&${e.name} above its my method: perl does not see it there, and dies (D178, T424); declare the my method first`, e.pos);
                // (perl 5.42 does not see a `my method` in its own body either: T730.)
                if (lexical.item === inItem) return refuse(`->&${e.name} in the my method ${e.name} itself: perl does not see a my method in its own body, and dies "Undefined subroutine" when the call is made (D300, T730); a method that calls itself is a method`, e.pos);
                targetsOf.set(e, [lexical.fn]);
                return;
            }
            if (e.super) {
                if (inOrigin) return refuse(`->SUPER::${e.name} in role ${inOrigin}: perl takes the parent of the role's package, which has none, and dies "Can't locate object method" (T433, D178)`, e.pos);
                if (!self) return refuse(`->SUPER::${e.name} on what is not $self: perl takes the parent of the class it is written in whatever the object, and the language calls it on $self alone (D178, T431)`, e.pos);
                const parent = classes[inClass]!.parent;
                const fn = parent < 0 ? undefined : classes[parent]!.table.get(e.name);
                if (fn === undefined) return refuse(`->SUPER::${e.name}: ${parent < 0 ? `class ${classes[inClass]!.name} has no parent` : `no parent of ${classes[inClass]!.name} has a method called ${e.name}`}, and perl dies when the call is made`, e.pos);
                targetsOf.set(e, [fn]);
                return;
            }
            const found = classes.flatMap(c => (c.methods.has(e.name) ? [c.methods.get(e.name)!] : []));
            if (found.length === 0) return refuse(`->${e.name}: no class of the program has a method called ${e.name}, and perl dies when the call is made`, e.pos);
            targetsOf.set(e, found);
            return;
        }
        case 'classcall': {
            sites?.push(e);
            e.args.forEach(a => walk(a, declared));
            if (e.cls === undefined) {
                if (inClassSub) return refuse(`__CLASS__->${e.name} in a class method: perl does not compile __CLASS__ there; its first parameter names the class (D323)`, e.pos);
                if (inClass < 0 || isAnon[fn]) return refuse(`__CLASS__->${e.name} outside a method, an ADJUST block or a field's default: perl has no object there to take the class of`, e.pos);
                return classReach(e, inClass, e.name, false);
            }
            if (CORE_CLASSES.has(e.cls)) return refuse(`${e.cls}->${e.name}: Object, Role and Class are held back (D177)`, e.pos);
            const c = classOf.get(e.cls);
            if (c === undefined && roleOf.has(e.cls)) return refuse(`${e.cls}->${e.name}: ${e.cls} is a role, which makes no object and is called on nothing; the roles perl dies (17b-role-call, D333)`, e.pos);
            if (c === undefined) return refuse(`${e.cls}->${e.name}: the program has no class called ${e.cls}${packages.has(e.cls) ? `; ${e.cls} is a package, whose subs are called ${e.cls}::${e.name}(...) (D19, T854)` : ''}`, e.pos);
            if (!sees(e.pos, classes[c]!.decl.pos)) return unseen(`${e.cls}->${e.name}`, e.pos, classes[c]!.decl.pos);
            return classReach(e, c, e.name, true);
        }
        case 'new': {
            sites?.push(e);
            e.args.forEach(a => walk(a, declared));
            const chain = chainOf;
            const runs = (c: number): number[] => {
                const all = chain(c);
                return [...all.map(k => classes[k]!.init), ...all.flatMap(k => classes[k]!.adjusts)];
            };
            // `$c->new(...)` (D323): of any class `$c` may name, the class
            // its class method is written in or one below it.
            if (e.via !== undefined) {
                walk(e.via, declared);
                const named = classParam.get(of.get(e.via) ?? -1);
                if (named === undefined) return refuse(`$${e.via.name}->new: new is called on a class's name (D173): NAME->new(...), __CLASS__->new(...) in a method, or $c->new(...) on a class method's first parameter (D323)`, e.pos);
                const below = belowOf(named);
                newVia.set(e, below);
                targetsOf.set(e, [...new Set(below.flatMap(runs))]);
                return;
            }
            if (e.cls === undefined) {
                if (inClassSub) return refuse('__CLASS__->new in a class method: perl does not compile __CLASS__ there; its first parameter names the class, $c->new(...) (D323)', e.pos);
                if (inClass < 0 || isAnon[fn]) return refuse('__CLASS__->new outside a method, an ADJUST block or a field\'s default: perl has no object there to take the class of', e.pos);
                const below = classes.map((_, k) => k).filter(k => chain(k).includes(inClass));
                targetsOf.set(e, [...new Set(below.flatMap(runs))]);
                return;
            }
            if (CORE_CLASSES.has(e.cls)) return refuse(`${e.cls}->new: Object, Role and Class are held back (D177)`, e.pos);
            const c = classOf.get(e.cls);
            if (c === undefined && roleOf.has(e.cls)) return refuse(`${e.cls}->new: ${e.cls} is a role, which makes no object; the roles perl dies "Can't locate object method "new" via package "${e.cls}"" (17b-role-new, D333)`, e.pos);
            if (c === undefined) return refuse(`${e.cls}->new: the program has no class called ${e.cls}`, e.pos);
            if (!sees(e.pos, classes[c]!.decl.pos)) return unseen(`${e.cls}->new`, e.pos, classes[c]!.decl.pos);
            newOf.set(e, c);
            targetsOf.set(e, runs(c));
            return;
        }
        case 'curclass':
            if (inClassSub) return refuse('__CLASS__ in a class method: perl does not compile it there; its first parameter is the class\'s name (D323)', e.pos);
            if (inClass < 0 || isAnon[fn]) return refuse('__CLASS__ outside a method, an ADJUST block or a field\'s default: perl does not compile it there', e.pos);
            return;
        case 'isa': {
            walk(e.left, declared);
            const op = e.does ? 'does' : 'isa';
            if (CORE_CLASSES.has(e.cls)) return refuse(`${op} ${e.cls}: Object, Role and Class are held back until the metaobject protocol shows them (D177, T415)`, e.pos);
            // Step 17b (D333, T807): `isa` of a role and `does` of a class
            // are false whatever the object.
            const c = (e.does ? roleOf : classOf).get(e.cls);
            if (c === undefined && e.does && classOf.has(e.cls)) return refuse(`does ${e.cls}: ${e.cls} is a class, which no object does; the roles perl gives false whatever the object (T807, D333): isa says it`, e.pos);
            if (c === undefined && !e.does && roleOf.has(e.cls)) return refuse(`isa ${e.cls}: ${e.cls} is a role, which no object isa; the roles perl gives false whatever the object (T807, D333): does says it`, e.pos);
            if (c === undefined && e.cls === 'Regexp') return refuse(`${op} Regexp: Regexp is the class perl gives qr//, and its isa is true of every pattern (D341, T838)`, e.pos);
            if (c === undefined && REFTYPE_NAMES.has(e.cls)) return refuse(`${op} ${e.cls}: ${e.cls} is a name perl gives as a reftype, and its isa is true of it for any object of that reftype, whatever the class (D341, T838); ref or reftype says it`, e.pos);
            // (perl's isa is true of UNIVERSAL for every object, and of a
            // class's name written with main::: build review 3, T841.)
            if (c === undefined) return refuse(`${op} ${e.cls}: the program has no ${e.does ? 'role' : 'class'} called ${e.cls}${e.cls === 'UNIVERSAL' ? ', and perl\'s isa is true of UNIVERSAL for every object' : e.cls.startsWith('main::') ? `; name it ${e.cls.slice(6)}, without main::` : ''} (${e.does ? 'T807' : '17-isa'}${e.cls === 'UNIVERSAL' || e.cls.startsWith('main::') ? ', T841' : ''})`, e.pos);
            if (!sees(e.pos, classes[c]!.decl.pos)) return unseen(`${op} ${e.cls}`, e.pos, classes[c]!.decl.pos);
            isaOf.set(e, c);
            return;
        }
        case 'unary': return walk(e.operand, declared);
        case 'binary':
            walk(e.left, declared);
            return walk(e.right, declared);
        case 'ternary':
            walk(e.test, declared);
            walk(e.then, declared);
            return walk(e.else, declared);
        case 'apply':
            if (opens(e.name)) sites?.push(e);
            return e.args.forEach(a => walk(a, declared));
        // `<$fh>` reads the variable (step 21b).
        case 'readline': return e.handle === undefined ? undefined : walk(e.handle, declared);
        // (Step 19: a pattern has no variable in it, D229.)
        case 'match': return walk(e.subject, declared);
        case 'trans': return walk(e.subject, declared);
        // (Step 20c: the replacement is worked out after the subject, in
        // the scope it stands in; a group is no variable.)
        case 'subst':
            walk(e.subject, declared);
            return walk(e.replacement, declared);
        case 'group': return;
        case 'split':
            walk(e.subject, declared);
            return e.limit === undefined ? undefined : walk(e.limit, declared);
        case 'invoke': {
            sites?.push(e);
            e.args.forEach(a => walk(a, declared));
            // Step 17a: in a class a call by name is of the class's package
            // to perl, `P::helper`, which dies (T422); `main::helper(...)`
            // is the program's sub.
            const bare = e.name.replace(/^main::/, '');
            if (inClass >= 0 && bare === e.name && classes[inClass]!.classTable.has(bare)) return refuse(`${e.name}(...) in a class: perl calls the class method ${classes[inClass]!.name}::${e.name} as a sub, with no class first (D178, D323); call it on the class, ${classes[inClass]!.name}->${e.name}(...)`, e.pos);
            // In a class a bare name is the class's package's to perl
            // (T422): the sub is called by its whole name, its package's
            // (step 18a) or `main::`.
            if (inClass >= 0 && bare === e.name && !bare.includes('::')) {
                const own = packageAt(e.pos) === 'main' ? `main::${bare}` : `${packageAt(e.pos)}::${bare}`;
                if (called.has(bare) || called.has(own.replace(/^main::/, ''))) return refuse(`${e.name}(...) in a ${inOrigin ? 'role' : 'class'}: perl looks it up in the ${inOrigin ? 'role' : 'class'}'s package, ${pkg()}::${e.name}, and dies there (D178, ${inOrigin ? 'T433' : 'T422'}); write ${called.has(own.replace(/^main::/, '')) ? own : `main::${bare}`}(...)`, e.pos);
            }
            const found = called.get(bare);
            if (found === undefined) return refuse(noSub(bare), e.pos);
            if (!sees(e.pos, subs[found - 1]!.pos)) return unseen(`${e.name}(...)`, e.pos, subs[found - 1]!.pos);
            calls.set(e, found);
            return;
        }
        default: return;
        }
    };

    // An expression of a statement, or a test, or the expressions of one
    // part of a `for`: what it declares is seen once the whole of it has
    // been read.
    const whole = (...es: Expr[]): void => {
        const declared: (My | MyArray)[] = [];
        const before = peak;
        const outerSites = sites;
        if (outerSites === undefined) sites = [];
        peak = inScope;
        es.forEach(e => walk(e, declared));
        const most = peak;
        // What this declares is stored to as the statement begins, and a
        // `map` in the statement had slots of its own while it was read:
        // so these come after them (the slots between are let go with
        // the scope).
        if (declared.length > 0 && scopes.at(-1) !== fileScope) {
            for (; inScope < peak; inScope += 1) scopes.at(-1)!.set(` ${inScope}`, -1);
        }
        peak = Math.max(before, peak);
        // In the order they are written: the second of two is the one at
        // fault.
        declared.sort((a, b) => a.pos.line - b.pos.line || a.pos.col - b.pos.col);
        for (const d of declared) {
            guardName(d);
            const scope = scopes.at(-1)!;
            if (scope.has(key(d))) refuse(`my ${d.kind === 'myarray' ? (d.hash ? '%' : '@') : '$'}${d.name} again in one scope: perl warns that it masks the first`, d.pos);
            declare(d);
        }
        // The calls in it, a `map`'s block's included, have every slot in
        // use since it began, and what it declares.
        if (outerSites === undefined) {
            const k = Math.max(most, inScope);
            for (const site of sites!) live.set(site, k);
            sites = undefined;
        }
    };

    // What a `foreach`, a `map` or a `grep` has in its scope: its list,
    // a declaration no program can name (no name has a blank in it), and
    // its variable.
    const bind = (binder: Foreach | Binder | Sort, variables: readonly My[], arrays: ReadonlySet<number>, chained: boolean): void => {
        const list: MyArray = { kind: 'myarray', name: 'the list', pos: binder.pos };
        const frozen: MyArray = { kind: 'myarray', name: 'the frozen', pos: binder.pos };
        for (const d of [list, ...(chained ? [frozen] : []), ...variables]) {
            of.set(d, names.length);
            isArray.push(d.kind === 'myarray');
            isHash.push(false);
            names.push(d.name);
            declare(d);
        }
        variables.forEach(v => readonly.add(of.get(v)!));
        variables.forEach(guardName);
        const held: Each = chained ? { list: of.get(list)!, arrays: [...arrays], frozen: of.get(frozen)! } : { list: of.get(list)!, arrays: [...arrays] };
        each.set(binder, held);
        if (binder.kind === 'foreach') loopVars.set(of.get(binder.var)!, held);
    };

    const inner = (body: readonly Stmt[]): void => {
        scopes.push(new Map());
        body.forEach(statement);
        close();
    };

    // A sub: a function of its own, which sees the file's variables as
    // far as they have been declared. A default is read before its own
    // parameter exists, so `sub f($x = $x)` means the file's `$x` (T138);
    // the body is in the parameters' scope, so a `my` of a parameter's
    // name there is a second one (T141).
    // A sub with no name (step 14), `number` its function's, sees what is in
    // scope where it is written, but `$_`, `$a` and `$b` (T362), and no
    // `last` or `next` leaves it (T365). What the statement round it is
    // reading (a loop's list, the slots in use) is put aside while it is
    // read.
    // A sub of a class (step 17a), `inside` its class, the fields it sees
    // and its item in the class's block: a function of its own as a named
    // sub is, with the fields above it in a scope round its own, and its
    // `$self` first, read-only (D175).
    const function_ = (s: Sub, number?: number, inside?: { cls: number; fields: Map<string, number>; item: number }): void => {
        const outer = { fn, inScope, variables, scopes, fileScope, round, peak, quoted, nest, hidden, inClass, inItem, inClassSub, sites, inOrigin, inRoleLexical };
        sites = undefined;
        const lists = naming.splice(0);
        const chained = chains.splice(0);
        fn = number ?? called.get(s.name)!;
        inScope = 0;
        variables = 0;
        peak = 0;
        quoted = false;
        if (inside !== undefined) {
            // (Its own file's variables: a role's method in a class of
            // another file, T864.)
            fileScope = scopeFor(fileAt(s.pos));
            scopes = [fileScope, new Map(inside.fields), new Map()];
            round = [];
            nest = [0, fn];
            hidden = new Set();
            inClass = inside.cls;
            inItem = inside.item;
            inOrigin = s.method!.origin ?? '';
            inRoleLexical = s.method!.how === 'lexical' && s.method!.origin !== undefined;
            inClassSub = s.method!.how === 'classsub';
            if (!inClassSub) declareSelf(s.method!.how === 'init' ? ' self' : 'self', s.pos);
        } else if (number === undefined) {
            scopes = [fileScope, new Map()];
            round = [];
            nest = [0, fn];
            inClass = -1;
            inItem = -1;
            inOrigin = '';
            inRoleLexical = false;
            inClassSub = false;
        } else {
            hidden = new Set(hidden);
            scopes = [...scopes.map(scope => {
                const seen_ = new Map(scope);
                for (const name of ['_', 'a', 'b']) if (seen_.delete(name)) hidden.add(name);
                return seen_;
            }), new Map()];
            round = [{ wall: 'anon' }];
            nest = [...nest, fn];
        }
        for (const p of s.params) {
            if (p.default) whole(p.default);
            if (p.rest !== undefined) {
                of.set(p.rest, names.length);
                isArray.push(true);
                isHash.push(p.rest.hash === true);
                names.push(p.rest.name);
                declare(p.rest);
            }
            if (p.rest !== undefined) guardName(p.rest);
            if (p.my === undefined) continue;
            guardName(p.my);
            if (scopes.at(-1)!.has(p.my.name)) refuse(`two parameters called $${p.my.name}: perl warns that the second masks the first`, p.my.pos);
            of.set(p.my, names.length);
            isArray.push(false);
            isHash.push(false);
            names.push(p.my.name);
            declare(p.my);
        }
        // A class method's first parameter: the class's name, read-only as
        // `$self` is (D175), and the one value besides a class's name and
        // `__CLASS__` a class method or `new` is called on (D323).
        const first = s.params[0]?.my;
        if (s.method?.how === 'classsub' && first !== undefined) {
            readonly.add(of.get(first)!);
            classParam.set(of.get(first)!, inside!.cls);
        }
        if (s.method?.how === 'init') fields(inside!);
        else s.body.forEach(statement);
        frames[fn] = variables;
        ({ fn, inScope, variables, scopes, fileScope, round, peak, quoted, nest, hidden, inClass, inItem, inClassSub, sites, inOrigin, inRoleLexical } = outer);
        naming.push(...lists);
        chains.push(...chained);
    };

    // A class and its parents, the root first; and the classes at or below
    // one (step 17a).
    const chainOf = (c: number): number[] => (c < 0 ? [] : [...chainOf(classes[c]!.parent), c]);
    const belowOf = (c: number): number[] => classes.map((_, k) => k).filter(k => chainOf(k).includes(c));
    // A class method's call (D323), on class `c`'s name when `literal`, or
    // on what may name `c` or a class below it: the class method of that
    // name each such class has, its own or a parent's.
    const classReach = (e: Expr, c: number, name: string, literal: boolean): void => {
        const at = (e as ClassCall).pos;
        const shown = literal ? classes[c]!.name : e.kind === 'classcall' ? '__CLASS__' : 'its first parameter';
        if (!classSubNames.has(name)) {
            if (classes.some(k => k.methods.has(name))) return refuse(`${shown}->${name}: ${name} is a method, called on an object; perl dies "Cannot invoke method \"${name}\" on a non-instance" (T411, D323)`, at);
            return refuse(`${shown}->${name}: no class of the program has a class method called ${name}, and perl dies "Can't locate object method" (D323)`, at);
        }
        const reach = (literal ? [c] : belowOf(c)).flatMap(k => {
            const f = classes[k]!.classTable.get(name);
            return f === undefined ? [] : [{ cls: k, fn: f }];
        });
        // (A role's code is read where the role stands too, as a class of
        // its own that has no class method: the review of the build.)
        if (reach.length === 0 && classes[c]!.role !== undefined) return refuse(`${shown}->${name} in role ${classes[c]!.role}: a class method is a class's, and the language does not reach one from a role's code, which is read where the role stands, apart from the classes that do it (D323, D337); a method of the role, or of the class, says it`, at);
        if (reach.length === 0) return refuse(`${shown}->${name}: ${literal ? `class ${classes[c]!.name} and its parents have` : `class ${classes[c]!.name} and the classes below it have`} no class method called ${name}, and perl dies "Can't locate object method" (D323)`, at);
        classCalls.set(e, literal ? { literal: c, reach } : { reach });
        targetsOf.set(e, [...new Set(reach.map(x => x.fn))]);
    };

    // A field seen in a class method (D323): perl does not compile it.
    const fieldGuard = (id: number, shown: string, at: Pos): void => {
        if (inRoleLexical && fieldOf.has(id)) refuse(`the field ${shown} in a my method of role ${inOrigin}: the roles perl finds a role's field from a my method at the field's place in the role, which in a class is another's, and reads or changes that one (T827, D337); a method of the role says it`, at);
        if (readingDefault !== undefined && !fieldOf.has(id) && owner[id] === 0) {
            if (!fileRead.has(readingDefault)) fileRead.set(readingDefault, new Set());
            fileRead.get(readingDefault)!.add(shown);
        }
        if (inClassSub && fieldOf.has(id)) refuse(`the field ${shown} in a class method: it is called on a class, and has no object; perl does not compile it, "Field ${shown} is not accessible outside a method" (D323)`, at);
    };

    // `$self`, in the scope of a class's function before its parameters.
    const declareSelf = (name: string, at: Pos): void => {
        const d: My = { kind: 'my', name, pos: at };
        of.set(d, names.length);
        isArray.push(false);
        isHash.push(false);
        names.push(name);
        declare(d);
        readonly.add(of.get(d)!);
        selfOf[fn] = of.get(d);
    };

    // The fields of a class, in its function `init` (step 17a): each
    // default read with the fields above it in scope (T401, T430), and then
    // the field declared, a declaration of no function's, `owner` -1, whose
    // slot is its place in an instance. What each item of the block sees is
    // kept, for the subs, which are read after.
    const seenBy = new Map<Sub, Map<string, number>>();
    // Step 17b: what each item sees is its origin's fields alone, the
    // class's own or one role's (D332, 17b-field-private), and a default is
    // read as a sub of its origin would be (T433).
    const fields = (inside: { cls: number; fields: Map<string, number> }): void => {
        const info = classes[inside.cls]!;
        const byOrigin = new Map<string, Map<string, number>>();
        const seenIn = (o: string): Map<string, number> => {
            if (!byOrigin.has(o)) byOrigin.set(o, new Map());
            return byOrigin.get(o)!;
        };
        for (const b of info.decl.body) {
            const o = (b.kind === 'sub' ? b.method!.origin : b.origin) ?? '';
            if (b.kind === 'sub') {
                seenBy.set(b, new Map(seenIn(o)));
                continue;
            }
            scopes[0] = scopeFor(fileAt(b.pos));
            scopes[1] = new Map(seenIn(o));
            inOrigin = o;
            // A field named as a file variable that a default above it
            // named: perl goes on reading the file's in every default below
            // (T828, D337).
            const shown = (b.var.kind === 'myarray' ? (b.var.hash ? '%' : '@') : '$') + b.var.name;
            if (fileRead.get(o)?.has(shown)) refuse(`field ${shown}, named as a file variable that a field's default above it reads: perl goes on reading the file's ${shown} in every default below, and the field in the methods (T828, D337); give the field another name`, b.var.pos);
            readingDefault = o;
            if (b.default !== undefined) whole(b.default);
            readingDefault = undefined;
            const id = names.length;
            of.set(b.var, id);
            isArray.push(b.var.kind === 'myarray');
            isHash.push(b.var.kind === 'myarray' && b.var.hash === true);
            names.push(b.var.name);
            owner[id] = -1;
            const index = info.base + info.fields.length;
            slots[id] = index;
            info.fields.push({ id, field: b, index });
            fieldOf.set(id, { cls: inside.cls, index });
            seenIn(o).set(key(b.var), id);
        }
        scopes[0] = fileScope;
        inOrigin = '';
    };

    // perl's `last` in a `map` block leaves the loop round the `map`, and
    // warns (T59).
    const walled = (word: string, op: string): string => (op === 'anon'
        ? `${word} out of a sub with no name: perl leaves the loop of whatever called the sub, and warns (D165); give back a value that says to, and test it in the loop`
        : `${word} out of the block of a ${op}: a loop says it`);

    const statement = (s: Stmt): void => {
        switch (s.kind) {
        case 'sub': return function_(s);
        // Step 17a: a class's fields, then its subs, each seeing the fields
        // above it; its slot, a file declaration holding the class.
        case 'class': {
            const c = (s.role ? roleOf : classOf).get(s.name)!;
            const info = classes[c]!;
            function_(s.init, info.init, { cls: c, fields: new Map(), item: -1 });
            for (const [k, b] of s.body.entries()) {
                if (b.kind !== 'sub') continue;
                function_(b, fnOf(b), { cls: c, fields: seenBy.get(b)!, item: k });
            }
            return;
        }
        case 'return': case 'exit': return s.value === undefined ? undefined : whole(s.value);
        case 'call': return s.args.forEach(a => whole(a));
        case 'do': return whole(s.expr);
        case 'block':
            round.push({ bare: s.pos });
            inner(s.body);
            round.pop();
            return;
        case 'while':
            loops.set(s, loops.size);
            // `do { } while` (D253): the block, which no `last` or `next`
            // is for, then the test, which does not see the block's `my`s.
            if (s.post) {
                const only = s.body[0];
                if (s.body.length !== 1 || only?.kind !== 'block') throw new Error('a do while with no block');
                round.push({ bare: only.pos, post: s.negate ? 'until' : 'while' });
                inner(only.body);
                round.pop();
                return whole(s.test);
            }
            // As under `if`: the statement is written before its test.
            if (s.modifier) {
                s.body.forEach(statement);
                return whole(s.test);
            }
            scopes.push(new Map());
            whole(s.test);
            round.push({ loop: s });
            inner(s.body);
            round.pop();
            close();
            return;
        case 'for':
            loops.set(s, loops.size);
            scopes.push(new Map());
            whole(...s.first);
            if (s.test) whole(s.test);
            whole(...s.each);
            round.push({ loop: s });
            inner(s.body);
            round.pop();
            close();
            return;
        case 'foreach': {
            loops.set(s, loops.size);
            // The list is read where the loop stands: the loop's variable
            // is not in it.
            const arrays = new Set<number>();
            naming.push(arrays);
            chains.push(false);
            whole(...s.items);
            naming.pop();
            const chained = chains.pop()!;
            scopes.push(new Map());
            // A lone range freezes nothing its ends name (step 16d, D259):
            // perl works them out once, before the loop (T668).
            const lone = loneRange(s.items);
            bind(s, [s.var], lone ? new Set() : arrays, lone ? false : chained);
            round.push({ loop: s });
            inner(s.body);
            round.pop();
            close();
            return;
        }
        case 'jump': {
            if (s.label !== undefined) {
                const name = s.label.name;
                const found = [...round].reverse().find(r => 'wall' in r || ('loop' in r && r.loop.label?.name === name));
                if (found !== undefined && 'wall' in found) return refuse(walled(s.name, found.wall), s.pos);
                if (found === undefined || !('loop' in found)) return refuse(`no loop called ${name} is round this ${s.name}`, s.label.pos);
                jumps.set(s, loops.get(found.loop)!);
                return;
            }
            const nearest = round.at(-1);
            if (nearest === undefined) return refuse(`${s.name} outside a loop`, s.pos);
            if ('wall' in nearest) return refuse(walled(s.name, nearest.wall), s.pos);
            // To perl a bare block is a loop that runs once, and this
            // would leave it and nothing more (D59).
            if ('bare' in nearest && nearest.post) {
                return refuse(`${s.name} with no label in do { } ${nearest.post}: it is no loop to perl, which leaves the loop round it, or dies; label the loop it is for, and say ${s.name} NAME`, s.pos);
            }
            if ('bare' in nearest) {
                return refuse(`${s.name} with no label would leave only the bare block that begins on line ${nearest.bare.line}, to perl: label the loop it is for, and say ${s.name} NAME`, s.pos);
            }
            jumps.set(s, loops.get(nearest.loop)!);
            return;
        }
        // A `try` is no loop (T304): its block is a scope, and the catch's
        // variable is in a scope round the catch's block, so that a `my` of
        // its name there is a second variable, as in perl (T310).
        case 'try': {
            inner(s.body);
            scopes.push(new Map());
            guardName(s.var);
            of.set(s.var, names.length);
            isArray.push(false);
            isHash.push(false);
            names.push(s.var.name);
            declare(s.var);
            inner(s.handler);
            close();
            return;
        }
        case 'if':
            // A modifier's statement is in the scope it stands in, and is
            // written before its test; an `if` with blocks is a scope of
            // its own, for its tests.
            if (s.modifier) {
                s.arms[0]!.body.forEach(statement);
                return whole(s.arms[0]!.test);
            }
            scopes.push(new Map());
            for (const arm of s.arms) {
                whole(arm.test);
                inner(arm.body);
            }
            if (s.otherwise) inner(s.otherwise);
            close();
            return;
        default: return;
        }
    };

    // Each file's statements against its own variables (step 18a).
    for (const s of program.body) {
        if (scopeFor(fileAt(s.pos)) !== fileScope) {
            fileScope = scopeFor(fileAt(s.pos));
            scopes = [fileScope];
        }
        statement(s);
    }
    // A role of another file whose fields stand, in a class, after other
    // fields, a parent's or an earlier role's (T880; found by the fuzzer of
    // modules): the roles perl compiles the role's code again for the
    // class, the fields' places having moved, and by then the role's file
    // has been loaded and its variables are gone, `Variable "$x" is not
    // available`, undef from there on. In one file the variables are
    // there still, and it works. Refused, and to stay so (D348): a role
    // that keeps state in its file and is spread over other files' classes
    // is a bad use of one.
    for (const read of roleReads) {
        const [c, r] = [classes[read.cls]!, classes[roleOf.get(read.origin)!]!];
        if (fileAt(c.decl.pos) === fileAt(r.decl.pos)) continue;
        const [here, alone] = [c.fields.find(f => f.field.origin === read.origin), r.fields.find(f => f.field.origin === read.origin)];
        if (here === undefined || alone === undefined || here.index === alone.index) continue;
        const sigil = isHash[read.id] ? '%' : isArray[read.id] ? '@' : '$';
        refuse(`class ${c.name} does role ${read.origin}, of ${pathOf(r.decl.pos)}, after other fields, a parent's or another role's, and the role reads ${sigil}${names[read.id]}, a variable of its file: the roles perl compiles the role again for the class, where "Variable "${sigil}${names[read.id]}" is not available", and reads undef (T880); do the role first, or read the variable through a sub of its file`, c.decl.named);
    }
    // Each class's slot (step 17a): a file variable's, which the program
    // fills as it starts, before anything else runs.
    for (const info of classes) {
        const id = names.length;
        names.push(` the class ${info.name}`);
        isArray.push(false);
        isHash.push(false);
        owner[id] = 0;
        slots[id] = file;
        file += 1;
        fileSlots.add(id);
        info.slot = id;
    }
    // And each role's (step 17b): the role itself, an instance of `Role`
    // (D182), which `does` looks for in a class's list.
    for (const info of classes) {
        if (info.role === undefined) continue;
        const id = names.length;
        names.push(` the role ${info.role}`);
        isArray.push(false);
        isHash.push(false);
        owner[id] = 0;
        slots[id] = file;
        file += 1;
        fileSlots.add(id);
        info.roleSlot = id;
    }
    // The one value of each sub with no name that uses nothing from outside
    // it, and of each named sub with a `\&name` (D161): a file variable's
    // slot, which the program fills as it starts.
    const constants = new Map<number, number>();
    for (const f of [...subs.keys()].map(k => k + 1).filter(f => (isAnon[f] && !uses[f]) || referred.has(f))) {
        const id = names.length;
        names.push(` the sub ${f}`);
        isArray.push(false);
        isHash.push(false);
        owner[id] = 0;
        slots[id] = file;
        file += 1;
        fileSlots.add(id);
        constants.set(f, id);
    }
    const targets = [...subs.keys()].map(k => k + 1).filter(f => isAnon[f] || referred.has(f));
    // The file's own frame: its file variables first, and then the rest,
    // which were numbered from 0 before anyone knew how many those were.
    for (const id of names.keys()) {
        if (owner[id] === 0 && !fileSlots.has(id)) slots[id]! += file;
    }
    frames[0] = file + variables;
    return { builtins, of, names, isArray, isHash, slots, owner, frames, file, fileIds: fileSlots, dropped: new Map([...declaredIn].map(([f, ids]) => [f, ids.filter(id => !heldBySub.has(id))])), subs, calls, lists: listSubs(subs, calls, targets, targetsOf), loops, jumps, each, readonly, taken,
        anonOf, parents, captures, captured, constants, subrefs, targets, capturedAt, loopVars,
        classes, classOf, roleOf, methodIds, targetsOf, newOf, isaOf, selfOf, fnClass, fieldOf, classCalls, newVia, classParams: new Set(classParam.keys()), live };
};

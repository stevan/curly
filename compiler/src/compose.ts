// Roles (step 17b; D332, D333, D335, D336): composition, before the
// resolver reads anything. A role is code to copy into each class that
// does it, never a thing that runs, so this pass takes every role out of
// the program and gives each class a body with its roles' fields and subs
// copied in, deep, each marked with the role it came from:
//
//   [ each role's own fields and subs, in post-order: a role's sub-roles
//     before it, each role once however many paths reach it ]
//   [ the class's own fields and subs ]
//
// so that the resolver gives a role's fields their places before the
// class's (T799) and reads each sub with the fields above it, of its own
// origin alone. The ADJUST blocks run in another order, the class's own
// first and then each role's, a role before its sub-roles (pre-order,
// T799), which the class says in `adjusts`.
//
// What composition decides, as the mended roles perl does it (D336): a
// method is the same as another only when it comes from the same role; a
// role's own method or reader is over its sub-roles' (T820), and resolves
// their conflict; a class's own method is over every role's (and resolves
// a conflict), and its reader or writer is beside them, a conflict (T804,
// T818); a role's method is over an inherited one (T808). A required
// method is met by a method, a reader or a writer of the class, of a
// parent, or of another role (T808, T823). And where the roles perl is
// lax, or was wrong, a refusal (D333, D335).
//
// Each role is also a class of this pass's (`role` set), standing where
// the role is written and doing the role, so that the resolver reads the
// role's code there, against the file as it stands there, whether or not a
// class does it (D335, T815, T816). No program can name it.
import { refuse } from './errors.ts';
import type { Attribute, Class, Field, Program, Role, Stmt, Sub } from './ast.ts';

type Item = Field | Sub;

// What a slot of the method algebra is: defined by these roles (more than
// one, a conflict), or required; and whether a definer is a field's reader
// or writer, which composition treats apart (T804, T818).
type Slot = { origins: Set<string>; required: boolean };

const fieldKey = (f: Field): string => (f.var.kind === 'myarray' ? (f.var.hash ? '%' : '@') : '$') + f.var.name;
const isAccessor = (s: Sub): boolean => s.method?.how === 'reader' || s.method?.how === 'writer';
// A sub that is a method of the class's table: a method, a reader, a writer.
const isPublic = (s: Sub): boolean => s.method?.how === 'method' || isAccessor(s);
const listed = (names: Iterable<string>): string => [...names].map(n => `"${n}"`).join(' and ');

export const compose = (program: Program): Program => {
    const roleDecls = program.body.filter((s): s is Role => s.kind === 'role');
    const classDecls = program.body.filter((s): s is Class => s.kind === 'class');
    if (roleDecls.length === 0 && !classDecls.some(c => c.does !== undefined)) return program;

    const roles = new Map<string, Role>();
    const classNames = new Set(classDecls.map(c => c.name));

    // The roles a `:does` names: each a role declared above, once.
    const direct = (does: readonly Attribute[] | undefined, said: string, declared: ReadonlySet<string>): Role[] => {
        const seen = new Set<string>();
        return (does ?? []).map(a => {
            if (seen.has(a.name)) refuse(`:does(...) names ${a.name} twice: perl takes the second in silence (T803, D333); name it once`, a.pos);
            seen.add(a.name);
            const r = roles.get(a.name);
            if (r === undefined || !declared.has(a.name)) {
                if (classNames.has(a.name)) refuse(`:does(${a.name}): ${a.name} is a class, and the roles perl dies ":does attribute requires a role" (D333)`, a.pos);
                refuse(`:does(${a.name}) in ${said}: the role is one declared above it; to perl any other is a module to load (D20, 17b-role-later)`, a.pos);
            }
            return r!;
        });
    };

    // Each role's direct roles, its own items, and the checks perl makes as
    // it declares one.
    const doesOf = new Map<string, Role[]>();
    {
        const declared = new Set<string>();
        for (const r of roleDecls) {
            if (roles.has(r.name)) refuse(`role ${r.name} again: the roles perl dies "Cannot reopen existing role" (D333)`, r.named);
            if (classNames.has(r.name)) refuse(`role ${r.name} and a class of the same name: the roles perl dies "Cannot define role ${r.name} as it is already a class" (D333)`, r.named);
            roles.set(r.name, r);
            doesOf.set(r.name, direct(r.does, `role ${r.name}`, declared));
            declared.add(r.name);
            // `method m;` beside `method m { ... }`, or either twice (T826,
            // T409): a method twice in one role; and a reader or a writer
            // beside a method of its name, of which perl warns and takes the
            // first (the review of the build).
            const seen = new Map<string, string>();
            for (const b of r.body) {
                if (b.kind !== 'sub' || (!isPublic(b) && b.method!.how !== 'required')) continue;
                const had = seen.get(b.name);
                if (had !== undefined && (b.method!.how === 'required' || had === 'required')) refuse(`method ${b.name} twice in role ${r.name}, required and defined: perl takes the definition in silence, and a requirement the role meets itself says nothing (T826, D335)`, b.named);
                if (had !== undefined && (isAccessor(b) || had !== 'method')) refuse(`the ${b.method!.how} ${b.name} beside the ${had} ${b.name} in role ${r.name}: perl warns that it is redefined, and takes the first (T409, D337)`, b.named);
                if (had !== undefined) refuse(`method ${b.name} twice in role ${r.name}: perl warns that it is redefined, and takes the second (T803, D335)`, b.named);
                seen.set(b.name, b.method!.how);
            }
        }
    }

    // Every role a list of roles reaches, each once by identity (D336):
    // post-order, a role after its sub-roles, or pre-order, before them.
    const closure = (start: readonly Role[], post: boolean): Role[] => {
        const seen = new Set<string>();
        const out: Role[] = [];
        const visit = (r: Role): void => {
            if (seen.has(r.name)) return;
            seen.add(r.name);
            if (!post) out.push(r);
            doesOf.get(r.name)!.forEach(visit);
            if (post) out.push(r);
        };
        start.forEach(visit);
        return out;
    };

    // What a role gives: its sub-roles' slots composed, then its own over
    // them, its own method, reader or writer taking the name from theirs
    // (T820), its own requirement adding to them.
    const merge = (into: Map<string, Slot>, from: ReadonlyMap<string, Slot>): void => {
        for (const [name, slot] of from) {
            const had = into.get(name);
            if (had === undefined) into.set(name, { origins: new Set(slot.origins), required: slot.required });
            else if (had.required) into.set(name, { origins: new Set(slot.origins), required: slot.required });
            else if (!slot.required) slot.origins.forEach(o => had.origins.add(o));
        }
    };
    const memo = new Map<string, Map<string, Slot>>();
    const effective = (r: Role): Map<string, Slot> => {
        const known = memo.get(r.name);
        if (known !== undefined) return known;
        const slots = new Map<string, Slot>();
        for (const d of doesOf.get(r.name)!) merge(slots, effective(d));
        for (const b of r.body) {
            if (b.kind !== 'sub') continue;
            if (isPublic(b)) slots.set(b.name, { origins: new Set([r.name]), required: false });
            else if (b.method!.how === 'required' && !slots.has(b.name)) slots.set(b.name, { origins: new Set(), required: true });
        }
        memo.set(r.name, slots);
        return slots;
    };

    // A field's name with its sigil is once in a class or a role and in
    // every role it is made of (D335, T811, T821), parents apart.
    const fieldsOnce = (own: readonly Item[], made: readonly Role[], what: string): void => {
        const by = new Map<string, string>();
        const take = (f: Field, from: string): void => {
            const k = fieldKey(f);
            const had = by.get(k);
            if (had !== undefined && had !== from) refuse(`field ${k} of ${from === what ? what : `role ${from}`} beside the field ${k} of ${had === what ? what : `role ${had}`}: a field's name is once in ${what} and every role it is made of (D335, T811, T821)`, f.var.pos);
            by.set(k, from);
        };
        for (const r of made) for (const b of r.body) if (b.kind === 'field') take(b, r.name);
        for (const b of own) if (b.kind === 'field') take(b, what);
    };

    // The copy of a role's own items for a class (D332): deep, every node
    // new (T819), each marked with the role; its subs the class's. Which
    // public subs stay is `keep`'s to say; a required method is no sub.
    const copy = (r: Role, cls: string, keep: (s: Sub) => boolean): Item[] => {
        const items = structuredClone(r.body) as Item[];
        const out: Item[] = [];
        for (const b of items) {
            if (b.kind === 'field') {
                (b as { origin?: string }).origin = r.name;
                out.push(b);
                continue;
            }
            if (b.method!.how === 'required') continue;
            if (isPublic(b) && !keep(b)) continue;
            const m = b.method as { cls: string; origin?: string };
            m.cls = cls;
            m.origin = r.name;
            out.push(b);
        }
        return out;
    };

    // The class the resolver reads (D332): its roles' items, then its own;
    // `init` the defaults of every field, in that order; the ADJUST blocks,
    // its own then its roles' in pre-order.
    const build = (base: Class | Role, name: string, ownItems: readonly Item[], post: readonly Role[], pre: readonly Role[], keep: (r: Role, s: Sub) => boolean, extra: { role?: true; isa?: Attribute; repr?: Attribute; does?: readonly Attribute[] }, init?: Sub): Class => {
        const copies = new Map<string, Item[]>();
        for (const r of post) copies.set(r.name, copy(r, name, s => keep(r, s)));
        const body: Item[] = [...post.flatMap(r => copies.get(r.name)!), ...ownItems];
        const isAdjust = (b: Item): b is Sub => b.kind === 'sub' && b.method!.how === 'adjust';
        const adjusts: Sub[] = [...ownItems.filter(isAdjust), ...pre.flatMap(r => copies.get(r.name)!.filter(isAdjust))];
        const defaults: Stmt[] = body.flatMap(b => (b.kind === 'field' && b.default !== undefined ? [{ kind: 'do' as const, expr: b.default, pos: b.pos }] : []));
        const first: Sub = init ?? { kind: 'sub', name: ' init', params: [], body: [], pos: base.pos, named: base.named, end: base.pos, method: { cls: name, how: 'init' } };
        return {
            kind: 'class', name, ...(extra.isa ? { isa: extra.isa } : {}), ...(extra.repr ? { repr: extra.repr } : {}), ...(extra.does ? { does: extra.does } : {}),
            body, init: { ...first, body: defaults }, pos: base.pos, named: base.named,
            ...(extra.role ? { role: true as const } : {}), roles: pre.map(r => r.name), adjusts,
        };
    };

    // Each class's roles, every one, for its children's check (T802).
    const rolesOfClass = new Map<string, Set<string>>();
    // Each class's public subs, its own and its roles', and its parent, for
    // a requirement an inherited method meets (T808).
    const publicOf = new Map<string, { names: Set<string>; subs: Set<string>; parent?: string }>();

    const composeClass = (c: Class, declared: ReadonlySet<string>): Class => {
        const said = `class ${c.name}`;
        const mine = direct(c.does, said, declared);
        const post = closure(mine, true);
        const pre = closure(mine, false);
        const parent = c.isa?.name;
        const inherited = new Set<string>();
        for (let p = parent; p !== undefined; p = publicOf.get(p)?.parent) rolesOfClass.get(p)?.forEach(r => inherited.add(r));
        for (const r of pre) {
            if (inherited.has(r.name)) refuse(`${said} does ${r.name}, which a parent of it does already: the roles perl composes it again, two copies of its fields and its code run twice (T802, T825, D333)`, (c.does ?? []).find(a => a.name === r.name)?.pos ?? c.named);
        }
        fieldsOnce(c.body, post, said);

        const own = new Map<string, Sub>();
        for (const b of c.body) if (b.kind === 'sub' && (isPublic(b) || b.method!.how === 'classsub' || b.method!.how === 'lexical')) if (!own.has(b.name) || isPublic(b)) own.set(b.name, b);
        const slots = new Map<string, Slot>();
        for (const r of mine) merge(slots, effective(r));
        const errors: string[] = [];
        // A name inherited as a method (T808): a parent's, or its roles'.
        const fromParent = (name: string): boolean => {
            for (let p = parent; p !== undefined; p = publicOf.get(p)?.parent) if (publicOf.get(p)?.names.has(name)) return true;
            return false;
        };
        const parentSub = (name: string): boolean => {
            for (let p = parent; p !== undefined; p = publicOf.get(p)?.parent) if (publicOf.get(p)?.subs.has(name)) return true;
            return false;
        };
        for (const [name, slot] of slots) {
            const mineSub = own.get(name);
            if (slot.required) {
                if (mineSub !== undefined && isPublic(mineSub)) continue;
                if (fromParent(name)) continue;
                if (mineSub?.method!.how === 'classsub' || parentSub(name)) errors.push(`method ${name}, which a role requires, is a class method here: the roles perl takes a class method for it, and the language does not (T823, D323, D335)`);
                else if (mineSub?.method!.how === 'lexical') errors.push(`method ${name}, which a role requires, is a my method here, which meets no requirement: the roles perl dies "Method '${name}' is required but not provided by "${c.name}"" (T809)`);
                else errors.push(`method ${name} is required by a role of ${c.name} and not provided: the roles perl dies "Method '${name}' is required but not provided by "${c.name}"" (17b-required-missing)`);
                continue;
            }
            if (mineSub !== undefined && isAccessor(mineSub)) {
                errors.push(`the ${mineSub.method!.how} ${name} of ${c.name} beside the method ${name} of role ${listed(slot.origins)}: the roles perl dies "Method '${name}' conflicts", a reader or a writer of a class being no method of its own to composition (T804, T818, D335)`);
                continue;
            }
            if (mineSub !== undefined && mineSub.method!.how === 'method') continue;
            if (mineSub !== undefined && mineSub.method!.how === 'classsub') {
                errors.push(`the class method ${name} of ${c.name} beside the method ${name} of role ${listed(slot.origins)}: the roles perl takes the role's method in silence, and a call on the class dies (D323, D337)`);
                continue;
            }
            if (slot.origins.size > 1) errors.push(`method ${name} conflicts between roles ${listed(slot.origins)}: the roles perl dies "Method '${name}' conflicts", and a method of ${c.name}'s own, not a reader or an inherited one, resolves it (17b-conflict, T808, T814)`);
        }
        if (errors.length > 0) refuse(`role composition in ${said}: ${errors.join('; ')}`, c.named);

        // A role's public sub stays where it is the one the slot names, and
        // the class has no method of its name.
        const keep = (r: Role, s: Sub): boolean => {
            const slot = slots.get(s.name);
            if (slot === undefined || slot.required || slot.origins.size !== 1 || !slot.origins.has(r.name)) return false;
            const mineSub = own.get(s.name);
            return !(mineSub !== undefined && mineSub.method!.how === 'method');
        };
        const made = build(c, c.name, c.body, post, pre, keep, { ...(c.isa ? { isa: c.isa } : {}), ...(c.repr ? { repr: c.repr } : {}), ...(c.does ? { does: c.does } : {}) }, c.init);
        const names = new Set<string>();
        const subs = new Set<string>();
        for (const b of made.body) if (b.kind === 'sub' && isPublic(b)) names.add(b.name);
        for (const b of made.body) if (b.kind === 'sub' && b.method!.how === 'classsub') subs.add(b.name);
        publicOf.set(c.name, { names, subs, ...(parent ? { parent } : {}) });
        rolesOfClass.set(c.name, new Set(pre.map(r => r.name)));
        return made;
    };

    // A role read where it stands (D335): a class of this pass's that does
    // it, its unresolved conflicts left out, as the roles perl propagates
    // them, and its requirements unchecked; its fields checked.
    const composeRole = (r: Role): Class => {
        const post = closure([r], true);
        const pre = closure([r], false);
        fieldsOnce([], post, `role ${r.name}`);
        const slots = effective(r);
        const keep = (from: Role, s: Sub): boolean => {
            const slot = slots.get(s.name);
            return slot !== undefined && !slot.required && slot.origins.size === 1 && slot.origins.has(from.name);
        };
        // (Its own requirements are kept beside it, for what each says it
        // returns: step 25c, D388.)
        return { ...build(r, r.name, [], post, pre, keep, { role: true }), requires: r.body.filter((b): b is Sub => b.kind === 'sub' && b.method!.how === 'required') };
    };

    const declared = new Set<string>();
    const body: Stmt[] = program.body.map(s => {
        if (s.kind === 'role') {
            declared.add(s.name);
            return composeRole(s);
        }
        if (s.kind === 'class') return composeClass(s, declared);
        return s;
    });
    return { ...program, body };
};

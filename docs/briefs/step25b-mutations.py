#!/usr/bin/env python3
"""Break step 25b-i on purpose, one way at a time, in the parser, the type
pass, the generator and the runtime, and see that a test goes red each
time (D374 to D376, D378 to D380; T957 to T963).

    python3 docs/briefs/step25b-mutations.py            # all of them
    python3 docs/briefs/step25b-mutations.py "push"     # those named so
    python3 docs/briefs/step25b-mutations.py --match    # only see that each piece of text is there

As step 25a's (docs/briefs/step25a-mutations.py): nothing in the tree is
written, a broken compiler and runtime being a copy under
build/mut25b/tree/, run over the step's tests, t/9400 on, with the knobs
every test has. Each place of the runtime that holds a store to a
container's stamp is taken out in turn: that is the list the build was
most likely to have a hole in (D380).

A record of step 25b-i, and not part of make test."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

PARSE = 'compiler/src/parser.ts'
TYPES = 'compiler/src/types.ts'
GEN = 'compiler/src/codegen.ts'
RT = 'runtime/rt.c'
HASH = 'runtime/hash.c'

MUTATIONS = [
    # ---- the runtime: each place a store is held to the stamp (D374)
    ('a value appended is not held (a slurpy parameter)', RT, "static void append(rt_ctx *cx, rt_array *a, rt_value v) {\n    held(cx, a, v);", "static void append(rt_ctx *cx, rt_array *a, rt_value v) {"),
    ('a list pushed is not held', RT, "    held_all(cx, to, from->items, count);\n", ""),
    ('a list assigned is not held', RT, "    if (a == from) return;\n    held_all(cx, a, from->items, from->count);", "    if (a == from) return;"),
    ('the rest of a list assignment is not held', RT, "    if (count != 0) held_all(cx, a, from->items + n, count);\n", ""),
    ('an element stored is not held', RT, "    held(cx, a, v);\n    a->items[at] = scalar(cx, v);", "    a->items[at] = scalar(cx, v);"),
    ('a list unshifted is not held', RT, "    held_all(cx, a, from->items, more);\n", ""),
    ('what splice puts in is not held', RT, "    held_all(cx, a, in->items, came);\n", ""),
    ("a hash's value stored is not held", HASH, "    held(cx, h, v);\n    h->items[2 * pair + 1] = scalar(cx, v);", "    h->items[2 * pair + 1] = scalar(cx, v);"),
    ('a list assigned to a hash is not held', HASH, "        held(cx, h, from->items[k + 1]);\n", ""),
    ('a slurpy hash is not held', HASH, "        held(cx, hash_of(cx, hash), flat != NULL ? flat[n + 1] : *argv[n + 1]);\n", ""),
    # ---- the stamp itself
    ('undef is not in a stamp (D375)', RT, "    a->holds = mask | ((uint32_t)1 << RT_TAG_UNDEF);", "    a->holds = mask;"),
    ('a stamp takes every tag', RT, "    if (v.tag < 32 && ((a->holds >> v.tag) & 1)) return 1;", "    return 1;"),
    ('a class is never asked', RT, "    if (a->holds_of == NULL || (v.tag != RT_TAG_OBJ && !repr_instance(v))) return 0;", "    return 0;"),
    ('a role is asked as a class is', RT, "(a->holds_how & 3) == 2 ? rt_does(cx, v, named) : rt_isa(cx, v, named)", "rt_isa(cx, v, named)"),
    ('a class is no stamp', RT, "    a->holds_of = how == 0 ? NULL : cls.as.a;", "    a->holds_of = NULL;"),
    ('a stamp is no stamp', RT, "    a->holds = mask | ((uint32_t)1 << RT_TAG_UNDEF);", "    a->holds = 0;"),
    ("does is asked of what is no object, and faults in its own words", RT, "    if (a->holds_of == NULL || (v.tag != RT_TAG_OBJ && !repr_instance(v))) return 0;", "    if (a->holds_of == NULL || !a_scalar(v.tag)) return 0;"),
    ("a typed slurpy's fault names a default's line", GEN, "                    ...(names.types?.stamps.has(names.of.get(p.rest)!) ? ['cx->line = line_in;'] : []),\n", ""),
    ('a type may be on another line from its variable', PARSE, "        if (v.pos.line !== type.pos.line) refuse(", "        if (false) refuse("),
    # ---- the generator: where a block is stamped (T959)
    ("a file's containers are not stamped", GEN, "isFileSlot(names, id) ? indent(stamp(names, 0, id, `f[${names.slots[id]}]`)) : [])),", "isFileSlot(names, id) ? [] : [])),"),
    ('a my in a block is not stamped', GEN, "`rt_array_new(cx); // my @${e.name}`}`, ...stamp(b.names, b.fn, b.names.of.get(e)!, variable(b, e)));", "`rt_array_new(cx); // my @${e.name}`}`);"),
    ('a slurpy parameter is not stamped', GEN, "                    ...stamp(names, fn, names.of.get(p.rest)!, rest),\n", ""),
    ('a field with no default is not stamped', GEN, "// ${v.hash ? '%' : '@'}${v.name}`, ...stamp(names, fn, names.of.get(v)!, place));", "// ${v.hash ? '%' : '@'}${v.name}`);"),
    ('a field with a default is not stamped', GEN, "c => [`${place} = ${make}_new(cx);`, ...stamp(names, fn, names.of.get(v)!, place), `${make}_assign(cx, ${place}, ${c});`]);", "c => [`${place} = ${make}_new(cx);`, `${make}_assign(cx, ${place}, ${c});`]);"),
    ('a stamp not made is not noticed, and none is made', GEN, "    return [`rt_stamp(cx, ${at}, ${typeArgs(names, fn, t)});`];", "    return [];"),
    # ---- the type pass
    ('a Maybe of an element is taken (D375)', TYPES, "        if (node.type.name === 'Maybe') refuse(`my Maybe[...] ${said}", "        if (false) refuse(`my Maybe[...] ${said}"),
    ('an element is a T, and not a Maybe[T] (T958)', TYPES, "            return c === undefined ? ANY : maybe(c.type);", "            return c === undefined ? ANY : c.type;"),
    ('an element is an Any', TYPES, "            return c === undefined ? ANY : maybe(c.type);", "            return ANY;"),
    ('pop gives a T (D376)', TYPES, "            if (c !== undefined && (e.op === 'pop' || e.op === 'shift')) return maybe(c.type);", "            if (c !== undefined && (e.op === 'pop' || e.op === 'shift')) return c.type;"),
    ('delete gives an Any', TYPES, "            if (c !== undefined && e.op === 'delete' && e.keys === undefined) return maybe(c.type);", ""),
    ('a read at a typed place is refused (D376)', TYPES, "        if (direct(e) && s.k === 'maybe' && !sub(s, t)) { judge(s.of, t, what, at); return false; }", ""),
    ('a read at a typed place is trusted (D376)', TYPES, "        if (direct(e) && s.k === 'maybe' && !sub(s, t)) { judge(s.of, t, what, at); return false; }", "        if (direct(e) && s.k === 'maybe' && !sub(s, t)) { judge(s.of, t, what, at); return true; }"),
    ('a read at a typed place is held to no type', TYPES, "        if (direct(e) && s.k === 'maybe' && !sub(s, t)) { judge(s.of, t, what, at); return false; }", "        if (direct(e) && s.k === 'maybe' && !sub(s, t)) return false;"),
    ('a plain value stored is not refused (D379)', TYPES, "        judge(s.k === 'undef' ? atom('none') : s.k === 'maybe' ? s.of : s, into.type, `an element of ${into.said ?? container(into.id!)}`, e.pos);", ""),
    ('undef stored is refused (D375)', TYPES, "        judge(s.k === 'undef' ? atom('none') : s.k === 'maybe' ? s.of : s, into.type,", "        judge(s.k === 'maybe' ? s.of : s, into.type,"),
    ('a plain value pushed is not refused', TYPES, "            if (c !== undefined && (e.op === 'push' || e.op === 'unshift')) e.args.forEach((a, k) => { if (plainItem(a)) stored(a, args[k]!, c); });", ""),
    ("a hash's keys are held as its values are", TYPES, "if (plainItem(item) && (!hash || k % 2 === 1)) stored(item, typeOfPlain(item, ctx), c); });", "if (plainItem(item)) stored(item, typeOfPlain(item, ctx), c); });"),
    ('s/// of an element is not refused (T955)', TYPES, "        if (c !== undefined) stored(e, atom('str'), c);", ""),
    ('an element passed is not held where the call is written', TYPES, "            || e.kind === 'elem' || (e.kind === 'arrayop' && (e.op === 'pop' || e.op === 'shift')) || e.kind === 'anon'", "            || e.kind === 'anon'"),
    ('what a sub returns from an element is not held', TYPES, "        reaches(e, s, ctx.returns!, `what ${said} returns`, e.pos);", ""),
    # ---- the parser
    ('an array forgets its type', PARSE, "            if (v.kind === 'array') return { kind: 'myarray', name: v.name, pos: t.pos, ...(type ? { type } : {}) };", "            if (v.kind === 'array') return { kind: 'myarray', name: v.name, pos: t.pos };"),
    ('a hash forgets its type', PARSE, "            if (v.kind === 'hash') return { kind: 'myarray', name: v.name, hash: true, pos: t.pos, ...(type ? { type } : {}) };", "            if (v.kind === 'hash') return { kind: 'myarray', name: v.name, hash: true, pos: t.pos };"),
    ('an array in a list forgets its type', PARSE, "else if (d.kind === 'array') items.push({ kind: 'myarray', name: d.name, pos: d.pos, ...(itemType ? { type: itemType } : {}) });", "else if (d.kind === 'array') items.push({ kind: 'myarray', name: d.name, pos: d.pos });"),
    ('a type before a slurpy array with no name', PARSE, "                if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);\n                params.push(v.name === '' ? { slurpy: true, pos: v.pos }", "                params.push(v.name === '' ? { slurpy: true, pos: v.pos }"),
    ('a type before a slurpy hash with no name', PARSE, "                if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);\n                params.push(v.name === '' ? { slurpy: true, hash: true, pos: v.pos }", "                params.push(v.name === '' ? { slurpy: true, hash: true, pos: v.pos }"),
    ("a loop's variable may be an array", PARSE, "if (scalarOnly ? v.kind !== 'var' :", "if (false ? v.kind !== 'var' :"),
]

argv = sys.argv[1:]
WORK = 'build/mut25b'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/94[0-9][0-9]-types-in-*.pl')):
    tests.append((src, open(src[:-3] + '.expected', 'rb').read(), checks.headers(src)))
# The refusals, which are only compiled, before what runs.
tests.sort(key=lambda t: (t[2].get('kind') != 'refused', t[0]))


def passes(test, driver):
    src, expected, hdr = test
    name = os.path.basename(src)[:-3]
    exe = os.path.abspath(f'{WORK}/{name}')
    built = subprocess.run(['node', driver, *checks.inc_flags(src), '-o', exe, src], capture_output=True)
    if hdr.get('kind') == 'refused':
        return built.returncode != 0 and built.stderr + f'exit: {built.returncode}\n'.encode() == expected
    if built.returncode:
        return False
    try:
        with checks.run_dir(src, hdr) as d:
            run = checks.run_capped([exe], checks.program_environment(hdr), b'', 60, cwd=d)
    except checks.Runaway:
        return False
    if run is None:
        return False
    return run.stdout + run.stderr + (f'exit: {run.returncode}\n'.encode() if run.returncode else b'') == expected


def golden(driver, whole=False):
    """The tests that fail: the first few found, unless `whole`."""
    failed = []
    with ThreadPoolExecutor(int(os.environ.get('JOBS', '4'))) as pool:
        for k in range(0, len(tests), 24):
            batch = tests[k:k + 24]
            failed += [os.path.basename(t[0])[:-3] for t, ok in zip(batch, pool.map(lambda t: passes(t, driver), batch)) if not ok]
            if failed and not whole:
                return failed
    return failed


def copy():
    shutil.rmtree(f'{WORK}/tree', ignore_errors=True)
    for part in ('bin', 'compiler/src', 'runtime'):
        shutil.copytree(part, f'{WORK}/tree/' + part)


def fresh_runtime(rt):
    if os.path.exists(rt):
        os.remove(rt)


os.makedirs(WORK, exist_ok=True)
tree = f'{WORK}/tree'
driver = tree + '/bin/curlyc.ts'
rt = os.path.abspath(f'{WORK}/rt.o')
os.environ['CURLY_RT_OBJ'] = rt
fresh_runtime(rt)
if not only:
    copy()
    asis = golden(driver, whole=True)
    assert asis == [], f'things as they are fail: {asis}'
    print(f'{len(tests)} tests pass as things are', flush=True)
missed = []
for name, path, old, new in MUTATIONS:
    if only and not any(o in name for o in only):
        continue
    copy()
    text = open(path).read()
    assert text.count(old) == 1, (name, text.count(old))
    open(tree + '/' + path, 'w').write(text.replace(old, new))
    if path.startswith('runtime/'):
        fresh_runtime(rt)
    failed = golden(driver)
    if path.startswith('runtime/'):
        fresh_runtime(rt)
    if failed:
        print(f'{name}: caught ({", ".join(f[:4] if f[0].isdigit() else f for f in failed[:8])})', flush=True)
    else:
        print(f'{name}: 0   <-- NOT CAUGHT', flush=True)
        missed.append(name)
fresh_runtime(rt)
print(f'{len(missed)} not caught: {missed}')

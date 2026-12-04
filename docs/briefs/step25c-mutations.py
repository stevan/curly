#!/usr/bin/env python3
"""Break step 25c on purpose, one way at a time, in the parser, the
composition, the type pass and the generator, and see that a test goes
red each time (D383 to D389; T964 to T969).

    python3 docs/briefs/step25c-mutations.py            # all of them
    python3 docs/briefs/step25c-mutations.py "reader"   # those named so
    python3 docs/briefs/step25c-mutations.py --match    # only see that each piece of text is there

As step 25b-ii's (docs/briefs/step25b-ii-mutations.py): nothing in the
tree is written, a broken compiler being a copy under build/mut25c/tree/,
run over the step's tests, t/9600 on, with the knobs every test has.

Not here, each for its reason. That a call the checker typed is tested
under the knob (codegen.ts) shows in nothing while D385 holds: "a call
is held to another type" below is what shows the test is made and run.
That the oracle's own reading of an annotation takes `returns T;` is
t/checks.py's, broken by hand and seen red on t/9608 and t/9665.

A record of step 25c, and not part of make test."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

PARSE = 'compiler/src/parser.ts'
COMPOSE = 'compiler/src/compose.ts'
TYPES = 'compiler/src/types.ts'

MUTATIONS = [
    # ---- what a method says of itself (D383)
    ("a reader has no type", TYPES, "field!.var.kind === 'my' ? { ...(fieldType ? { ret: fieldType.type } : {}), params: [], bare: false }", "field!.var.kind === 'my' ? { params: [], bare: false }"),
    ("an array's reader is a method with no returns", TYPES, ": { gives: 'a list', params: [], bare: false };", ": { params: [], bare: false };"),
    ("a writer takes anything", TYPES, "[fieldType ? { type: fieldType.type, soft: false, what: fieldSaid } : 'free']", "['free']"),
    ("a writer is a method with no returns", TYPES, "sig = { gives: 'its object', params:", "sig = { params:"),
    ("returns Any is a type", TYPES, "...(ret !== undefined && ret.k !== 'any' ? { ret } : {}),", "...(ret !== undefined ? { ret } : {}),"),
    ("a slurpy parameter is one with no type", TYPES, "                    if (p.slurpy) return 'slurpy';\n", "                    if (p.slurpy) return 'free';\n"),
    ("a parameter with no name is one with no type", TYPES, "                    if (p.my === undefined) return 'nameless';\n", "                    if (p.my === undefined) return 'free';\n"),
    ("a method with no signature is one with none of the parameter", TYPES, "const q = has.bare ? 'bare' : has.params", "const q = has.params"),
    ("a //= parameter is held as any other", TYPES, "{ type: t.type, soft: soft(p.op), what: `the parameter", "{ type: t.type, soft: false, what: `the parameter"),
    # ---- the rule of the class as composed (D385)
    ("no class is held to anything", TYPES, "                if (mine !== undefined && mine !== decl) keeps(c, name, mine, decl);\n", ""),
    ("a class is not held to its parent", TYPES, "[...(info.parent >= 0 ? [info.parent] : []), ...rolesOf(c)];", "[...rolesOf(c)];"),
    ("a class is not held to its roles", TYPES, "[...(info.parent >= 0 ? [info.parent] : []), ...rolesOf(c)];", "[...(info.parent >= 0 ? [info.parent] : [])];"),
    ("a requirement declares nothing", TYPES, "for (const [name, decl] of [...declared, ...(names.classes[u]!.decl.requires ?? []).map(q => [q.name, q] as const)]) {", "for (const [name, decl] of [...declared]) {"),
    ("a return must be the declared type exactly", TYPES, "else if (!sub(has.ret, says.ret)) refuse(", "else if (!same(has.ret, says.ret)) refuse("),
    ("a return may be wider than the declared type", TYPES, "else if (!sub(has.ret, says.ret)) refuse(", "else if (!sub(says.ret, has.ret)) refuse("),
    ("a method with no returns keeps to a declared one", TYPES, "            if (has.ret === undefined) refuse(`${what} ${has.gives", "            if (false) refuse(`${what} ${has.gives"),
    ("a reader of a field with no type is told to write returns", TYPES, ": mine.method!.how === 'reader' ? `give the field $${mine.method!.field!.var.name} the type` : 'write returns'}", ": 'write returns'}"),
    ("parameters are not held", TYPES, "            if (typeof p === 'string') return;\n            const q =", "            return;\n            const q ="),
    ("a parameter may be of a type under the declared one", TYPES, "typeof q !== 'string' && same(q.type, p.type)) return;", "typeof q !== 'string' && sub(q.type, p.type)) return;"),
    ("a slurpy parameter before a typed place is not across it", TYPES, "has.params.slice(0, k).includes('slurpy') ? 'slurpy' : has.params[k];", "has.params[k];"),
    ("a Maybe is the same as any other Maybe", TYPES, "a.k === 'maybe' ? b.k === 'maybe' && same(a.of, b.of)", "a.k === 'maybe' ? b.k === 'maybe'"),
    ("a reference is the same as any other of its kind", TYPES, "a.k === 'refof' ? b.k === 'refof' && a.hash === b.hash && same(a.of, b.of) : true);", "a.k === 'refof' ? b.k === 'refof' && a.hash === b.hash : true);"),
    ("a refusal stands at the class, whoever wrote the method", TYPES, "info.decl.body.includes(mine) ? mine.named : info.decl.named;", "info.decl.body.includes(mine) ? info.decl.named : info.decl.named;"),
    ("a declaration is named by the class it was reached through", TYPES, "`${decl.method!.origin !== undefined ? `role ${decl.method!.origin}` : `class ${decl.method!.cls}`}'s ${name}`;", "`class ${decl.method!.cls}'s ${name}`;"),
    ("a role's method is called the class's own", TYPES, "const whence = mine.method!.origin !== undefined ? `role ${mine.method!.origin}'s` : mine.method!.cls === info.name", "const whence = mine.method!.cls === info.name"),
    # ---- a call's type (D383, D387)
    ("$self is of no class", TYPES, "        const self = s.anon ? outer.self : selfOfMethod(s, fn);", "        const self = s.anon ? outer.self : undefined;"),
    ("a Maybe[C] receiver is no receiver", TYPES, "            const recv = whole.k === 'maybe' ? whole.of : whole;", "            const recv = whole;"),
    ("SUPER:: and a my method are found by the receiver's type", TYPES, "            if (e.lexical || e.super) {", "            if (false) {"),
    ("a call has no type", TYPES, "        calls.set(e, testOf(sig.ret, `what ${methodSaid(decl)} returns`, true));\n        return sig.ret;", "        return ANY;"),
    ("a call is held to another type under the knob", TYPES, "        calls.set(e, testOf(sig.ret, `what ${methodSaid(decl)} returns`, true));", "        calls.set(e, testOf(atom('code'), `what ${methodSaid(decl)} returns`, true));"),
    ("a role's requirement is no method of the role's", TYPES, "const decl = methodOf(recv.cls, e.name) ?? (recv.role ? requirementOf(recv.cls, e.name) : undefined);", "const decl = methodOf(recv.cls, e.name);"),
    ("a role's role's requirement is not the role's", TYPES, "        for (const k of [r, ...rolesOf(r)]) {", "        for (const k of [r]) {"),
    ("a class method on a class's name is found as it runs", TYPES, "            if (exact !== undefined) return called(e, e.args, ctx, exact, 1);\n", ""),
    ("a class method's first parameter is held as an argument's", TYPES, "            if (exact !== undefined) return called(e, e.args, ctx, exact, 1);", "            if (exact !== undefined) return called(e, e.args, ctx, exact, 0);"),
    # ---- a method the type has not (D384)
    ("a method the type has not is called all the same", TYPES, "            if (!self && !unwritten.has(recv)) {", "            if (false) {"),
    ("$self is refused a method its class has not", TYPES, "            if (!self && !unwritten.has(recv)) {", "            if (!unwritten.has(recv)) {"),
    ("what new gives is refused a method its class has not (T969)", TYPES, "            if (!self && !unwritten.has(recv)) {", "            if (!self) {"),
    # ---- arguments, and new's pairs (D386)
    ("a [ ... ] given to a method is at no typed place", TYPES, "        reach((k, p) => expect(args[k]!, p.type));\n", ""),
    ("an argument that cannot fit is not refused", TYPES, "        reach((k, p) => { if (!p.soft) reaches(args[k]!, types[k]!, p.type, p.what, args[k]!.pos); });\n", ""),
    ("a //= place is refused its undef", TYPES, "        reach((k, p) => { if (!p.soft) reaches(", "        reach((k, p) => { if (true) reaches("),
    ("an argument after a list is held by its place (T968)", TYPES, "for (let k = 0; k < args.length && k < places.length && oneValue(args[k]!); k++) if (places[k] !== undefined) then(k, places[k]!);", "for (let k = 0; k < args.length && k < places.length; k++) if (places[k] !== undefined) then(k, places[k]!);"),
    ("the pairs of new are not held", TYPES, "            held(e.args, ctx, e.args.map((a, k) => {", "            held(e.args, ctx, []); e.args.map((a, k) => {"),
    ("a parent's field is no field of new's", TYPES, "            for (let k = cls; k >= 0; k = names.classes[k]!.parent) {\n                for (const p of names.classes[k]!.params) {", "            for (let k = cls; k === cls; k = names.classes[k]!.parent) {\n                for (const p of names.classes[k]!.params) {"),
    ("a //= field is refused its undef", TYPES, "soft: p.field.op === '//=' || p.field.op === '||=', what: `the field", "soft: false, what: `the field"),
    ("a value is taken for a key", TYPES, "const key = k % 2 === 1 ? behind(e.args[k - 1]!) : undefined;", "const key = k > 0 ? behind(e.args[k - 1]!) : undefined;"),
    # ---- a requirement's return (D388)
    ("a requirement forgets what it returns", PARSE, "method: { cls, how: 'required' }, returns: required! };", "method: { cls, how: 'required' } };"),
    ("a requirement may be written over two lines", PARSE, "                        if (end.pos.line !== word.pos.line) refuse(`method ${word.text} returns", "                        if (false) refuse(`method ${word.text} returns"),
    ("composition drops the requirements", COMPOSE, "requires: r.body.filter((b): b is Sub => b.kind === 'sub' && b.method!.how === 'required') };", "requires: [] };"),
]

argv = sys.argv[1:]
WORK = 'build/mut25c'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/9[67][0-9][0-9]-types-*.pl') + ['t/9594-types-of-fault-new-argument.pl']):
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

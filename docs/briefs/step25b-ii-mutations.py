#!/usr/bin/env python3
"""Break step 25b-ii on purpose, one way at a time, in the type pass, the
generator and the runtime, and see that a test goes red each time (D377,
D382).

    python3 docs/briefs/step25b-ii-mutations.py            # all of them
    python3 docs/briefs/step25b-ii-mutations.py "exact"    # those named so
    python3 docs/briefs/step25b-ii-mutations.py --match    # only see that each piece of text is there

As step 25b-i's (docs/briefs/step25b-mutations.py): nothing in the tree is
written, a broken compiler and runtime being a copy under
build/mut25b-ii/tree/, run over the step's tests, t/9500 on, and the two
of the earlier steps whose words it changed, with the knobs every test
has.

A record of step 25b-ii, and not part of make test."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

TYPES = 'compiler/src/types.ts'
GEN = 'compiler/src/codegen.ts'
TYPE = 'runtime/type.c'

HELD = "        return a->holds == (mask | ((uint32_t)1 << RT_TAG_UNDEF)) && a->holds_of == ((how & 3) ? cls.as.a : NULL);"
MUTATIONS = [
    # ---- the runtime: what a reference to a typed container is asked (D377)
    ('a reference to any array passes', TYPE, HELD, "        return 1;"),
    ("the stamp's tags are not asked", TYPE, HELD, "        return (a->holds != 0 || a->holds_of != NULL) && a->holds_of == ((how & 3) ? cls.as.a : NULL);"),
    ("the stamp's class is not asked", TYPE, HELD, "        return a->holds == (mask | ((uint32_t)1 << RT_TAG_UNDEF));"),
    ('a stamp that takes more passes: an Int array as an ArrayRef[Num]', TYPE, HELD, "        return a->holds != 0 && (a->holds & ~(mask | ((uint32_t)1 << RT_TAG_UNDEF))) == 0 && a->holds_of == ((how & 3) ? cls.as.a : NULL);"),
    ('undef passes where no Maybe is', TYPE, "        if (v.tag == RT_TAG_UNDEF) return (how & RT_TYPE_OR_UNDEF) != 0;", "        if (v.tag == RT_TAG_UNDEF) return 1;"),
    ('undef fails a Maybe', TYPE, "        if (v.tag == RT_TAG_UNDEF) return (how & RT_TYPE_OR_UNDEF) != 0;", "        if (v.tag == RT_TAG_UNDEF) return 0;"),
    ('an array passes for a hash', TYPE, "        if (v.tag != ((how & RT_TYPE_ARRAY_OF) ? RT_TAG_AREF : RT_TAG_HREF)) return 0;", "        if (v.tag != RT_TAG_AREF && v.tag != RT_TAG_HREF) return 0;"),
    ("the fault does not say what the container holds", TYPE, "    type_given_to(cx, v, how, given, sizeof given);\n    if (proven) {", "    type_given(cx, v, given, sizeof given);\n    if (proven) {"),
    ("a return's fault does not say what the container holds", TYPE, "    type_given_to(cx, v, how, given, sizeof given);\n    snprintf(both, sizeof both, \"type: %.200s returns", "    type_given(cx, v, given, sizeof given);\n    snprintf(both, sizeof both, \"type: %.200s returns"),
    # ---- the generator
    ('a test of a typed reference is a test of a tag', GEN, "    const ref = t.ref === undefined ? '' : ` | ${t.ref === 'hash' ? 'RT_TYPE_HASH_OF' : 'RT_TYPE_ARRAY_OF'}${t.undef ? ' | RT_TYPE_OR_UNDEF' : ''}`;", "    const ref = '';"),
    ("a hash's test is an array's", GEN, "${t.ref === 'hash' ? 'RT_TYPE_HASH_OF' : 'RT_TYPE_ARRAY_OF'}", "${'RT_TYPE_ARRAY_OF'}"),
    ('a Maybe of a typed reference does not take undef', GEN, "${t.undef ? ' | RT_TYPE_OR_UNDEF' : ''}", ""),
    ('a [ ... ] at a typed place is made as any other, which the generator notices', GEN, "        if (as !== undefined) {\n            stamped.add(as);", "        if (false) {\n            stamped.add(as);"),
    ('a [ ... ] at a typed place is made and not stamped', GEN, "            b.lines.push(`rt_stamp(cx, ${typed.c}, ${typeArgs(b.names, b.fn, as)});`, `${make}_assign(cx, ${typed.c}, ${values.c});`);", "            b.lines.push(`${make}_assign(cx, ${typed.c}, ${values.c});`);"),
    ('a [ ... ] at a typed place is stamped and left empty', GEN, "            b.lines.push(`rt_stamp(cx, ${typed.c}, ${typeArgs(b.names, b.fn, as)});`, `${make}_assign(cx, ${typed.c}, ${values.c});`);", "            b.lines.push(`rt_stamp(cx, ${typed.c}, ${typeArgs(b.names, b.fn, as)});`);"),
    # ---- the type pass: exactly (D377)
    ('an ArrayRef[Int] is an ArrayRef[Num]', TYPES, "        if (t.k === 'refof') return s.k === 'refof' && s.hash === t.hash && same(s.of, t.of);", "        if (t.k === 'refof') return s.k === 'refof' && s.hash === t.hash && sub(s.of, t.of);"),
    ('an ArrayRef[Square] is an ArrayRef[Shape]', TYPES, "a.k === b.k && (a.k !== 'class' || (b.k === 'class' && a.cls === b.cls && a.role === b.role));", "a.k === b.k;"),
    ('an ArrayRef[Int] is a HashRef[Int]', TYPES, "        if (t.k === 'refof') return s.k === 'refof' && s.hash === t.hash && same(s.of, t.of);", "        if (t.k === 'refof') return s.k === 'refof' && same(s.of, t.of);"),
    ('an ArrayRef[Int] is no ArrayRef', TYPES, "        if (s.k === 'refof') return t.k === (s.hash ? 'href' : 'aref');", "        if (s.k === 'refof') return false;"),
    ('an ArrayRef[Int] is a HashRef', TYPES, "        if (s.k === 'refof') return t.k === (s.hash ? 'href' : 'aref');", "        if (s.k === 'refof') return t.k === 'href' || t.k === 'aref';"),
    ('a reference of no known stamp is refused', TYPES, "        if (into.k === 'refof' && s.k === (into.hash ? 'href' : 'aref')) return false;\n", ""),
    ('a reference of no known stamp is trusted', TYPES, "        if (into.k === 'refof' && s.k === (into.hash ? 'href' : 'aref')) return false;", "        if (into.k === 'refof' && s.k === (into.hash ? 'href' : 'aref')) return true;"),
    ('a HashRef is tested as an ArrayRef[T], and not refused', TYPES, "        if (into.k === 'refof' && s.k === (into.hash ? 'href' : 'aref')) return false;", "        if (into.k === 'refof' && (s.k === 'href' || s.k === 'aref')) return false;"),
    ('\\@ints is an ArrayRef', TYPES, "            return c === undefined ? atom(e.of.hash ? 'href' : 'aref') : { k: 'refof', hash: e.of.hash === true, of: c.type };", "            return atom(e.of.hash ? 'href' : 'aref');"),
    ('\\%h is an ArrayRef[T]', TYPES, "{ k: 'refof', hash: e.of.hash === true, of: c.type };", "{ k: 'refof', hash: false, of: c.type };"),
    # ---- the type pass: how the type is written (D377, D379, D375)
    ('a type inside a type is taken (D379)', TYPES, "            if (a.arg.arg !== undefined) return refuse(`${a.name}[${a.arg.name}[...]]: no type inside a type yet", "            if (false) return refuse(`${a.name}[${a.arg.name}[...]]: no type inside a type yet"),
    ('a Maybe inside is taken for nesting (D375)', TYPES, "            if (a.arg.name === 'Maybe') return refuse(", "            if (false) return refuse("),
    ("a typed reference is an element's type (D379)", TYPES, "            if (element) return refuse(", "            if (false) return refuse("),
    ('ArrayRef[Any] asks for a stamp', TYPES, "            return of.k === 'any' ? atom(a.name === 'ArrayRef' ? 'aref' : 'href') : { k: 'refof', hash: a.name === 'HashRef', of };", "            return { k: 'refof', hash: a.name === 'HashRef', of };"),
    ('HashRef[T] is ArrayRef[T]', TYPES, "{ k: 'refof', hash: a.name === 'HashRef', of };", "{ k: 'refof', hash: false, of };"),
    # ---- the type pass: [ ... ] written at a typed place (D377)
    ('a [ ... ] is taken for a { ... }', TYPES, "        if (e.kind === 'anon' && into.k === 'refof' && (e.hash === true) === into.hash) expected.set(e, into);", "        if (e.kind === 'anon' && into.k === 'refof') expected.set(e, into);"),
    ('a [ ... ] at a Maybe is not made with the stamp', TYPES, "        const e = behind(in_);\n        const into = t.k === 'maybe' ? t.of : t;\n        if (e.kind === 'anon'", "        const e = behind(in_);\n        const into = t;\n        if (e.kind === 'anon'"),
    ('assigned', TYPES, "            if (t !== undefined && (e.op === '=' || e.op === '//=' || e.op === '||=')) expect(e.value, t.type);\n", ""),
    ('assigned by //=', TYPES, "(e.op === '=' || e.op === '//=' || e.op === '||=')) expect", "(e.op === '=' || e.op === '||=')) expect"),
    ('assigned by ||=', TYPES, "(e.op === '=' || e.op === '//=' || e.op === '||=')) expect", "(e.op === '=' || e.op === '//=')) expect"),
    ("a parameter's default", TYPES, "            if (t !== undefined && p.default !== undefined) expect(p.default, t.type);\n", ""),
    ('an argument', TYPES, "                if (t !== undefined) expect(e.args[k]!, t.type);\n", ""),
    ('an argument of a //= parameter', TYPES, "                const t = p.my === undefined || p.slurpy ? undefined : typedVar(p.my);\n                if (t !== undefined) expect", "                const t = p.my === undefined || p.slurpy || p.op === '//=' ? undefined : typedVar(p.my);\n                if (t !== undefined) expect"),
    ('what a return gives', TYPES, "            if (ctx.returns !== undefined) expect(s.value, ctx.returns);\n", ""),
    ("a sub's last expression", TYPES, "        if (ret !== undefined && last?.kind === 'do' && last.novalue !== true) expect(last.expr, ret);\n", ""),
    ("a field's default", TYPES, "                if (t !== undefined && m.default !== undefined) expect(m.default, t.type);\n", ""),
    ('a plain value in a [ ... ] is not refused (D379)', TYPES, "e.items.forEach((item, k) => { if (plainItem(item) && (!e.hash || k % 2 === 1)) stored(item, args[k]!, into); });", ""),
    ("a { ... }'s keys are held as its values are", TYPES, "if (plainItem(item) && (!e.hash || k % 2 === 1)) stored(item, args[k]!, into); });", "if (plainItem(item)) stored(item, args[k]!, into); });"),
    # (That a [ ... ] at a typed place is of the place's type to the checker, and
    # its test proven, shows in nothing a program prints: the runtime's test
    # passes either way. compiler/tests/types.test.ts holds it.)
    ("a reference passed is not held where the call is written", TYPES, "            || e.kind === 'ref';", "            ;"),
]

argv = sys.argv[1:]
WORK = 'build/mut25b-ii'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/95[0-9][0-9]-types-of-*.pl') + ['t/9246-types-ref-class-of.pl', 't/9432-types-in-ref-nested.pl']):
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

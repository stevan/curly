#!/usr/bin/env python3
"""Break step 25d on purpose, one way at a time, in the type pass and the
generator, and see that a test goes red each time (D391 to D397; T970 to
T975).

    python3 docs/briefs/step25d-mutations.py            # all of them
    python3 docs/briefs/step25d-mutations.py "guard"    # those named so
    python3 docs/briefs/step25d-mutations.py --match    # only see that each piece of text is there

As step 25c's (docs/briefs/step25c-mutations.py): nothing in the tree is
written, a broken compiler being a copy under build/mut25d/tree/, run
over the step's tests, t/9800 on, with the knobs every test has.

Not here: that `$v OP= E` reads `$v` narrowed shows in nothing a program
prints, the store being tested either way; compiler/tests/types.test.ts
holds it.

A record of step 25d, and not part of make test."""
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

MUTATIONS = [
    # ---- a read (D397)
    ("no read is narrowed", TYPES, "            const narrowed = ctx.narrow?.get(t.id);\n            if (narrowed === undefined) return t.type;", "            const narrowed = undefined as Type | undefined;\n            if (narrowed === undefined) return t.type;"),
    ("a narrowed read is held to another type under the knob", TYPES, "            calls.set(e, testOf(narrowed, sigil(t.id), true));", "            calls.set(e, testOf(atom('code'), sigil(t.id), true));"),
    # ---- what is narrowed (D391, D392)
    ("a variable a sub writes is narrowed", TYPES, "declared.has(id) && !foreign.has(id) && names.owner[id] === ctx.fn", "declared.has(id) && names.owner[id] === ctx.fn"),
    ("a variable is narrowed in a closure of the function that declares it", TYPES, "declared.has(id) && !foreign.has(id) && names.owner[id] === ctx.fn", "declared.has(id) && !foreign.has(id)"),
    ("a field is narrowed", TYPES, " && names.owner[id] === ctx.fn && !names.fieldOf.has(id);", " && (names.owner[id] === ctx.fn || names.fieldOf.has(id));"),
    ("a field a method writes is called a variable a sub writes", TYPES, "if (names.owner[id] !== fn && !names.fieldOf.has(id)) foreign.add(id);", "if (names.owner[id] !== fn) foreign.add(id);"),
    ("the refusal does not say that a sub writes the variable", TYPES, "id !== undefined && foreign.has(id) && s.k === 'maybe' ? `; no test narrows", "false ? `; no test narrows"),
    # ---- the writes (D368, D391)
    ("++ is no write", TYPES, "        if (e.kind === 'assign' || e.kind === 'step') return ids([e.target]);", "        if (e.kind === 'assign') return ids([e.target]);"),
    ("an assignment is no write", TYPES, "        if (e.kind === 'assign' || e.kind === 'step') return ids([e.target]);", "        if (e.kind === 'step') return ids([e.target]);"),
    ("a list assignment is no write", TYPES, "        if (e.kind === 'listassign') return ids(e.targets);\n", ""),
    ("s/// and tr are no writes", TYPES, "        if ((e.kind === 'subst' && !e.copy) || (e.kind === 'trans' && e.table.mode === 'change')) return ids([behind(e.subject)]);\n", ""),
    # ---- the tests (D393)
    ("! does not change true for false", TYPES, "const x = of(e.operand, env); return { t: x.f, f: x.t }; }", "const x = of(e.operand, env); return x; }"),
    ("defined of an assignment says nothing", TYPES, "const v = x.kind === 'assign' && x.op === '=' && (x.target.kind === 'var' || x.target.kind === 'my') ? x.target : x.kind === 'var' ? x : undefined;", "const v = x.kind === 'var' ? x : undefined;"),
    ("isa narrows to any class", TYPES, "return base.k === 'class' && sub(to, base) ? to : undefined; }, env)", "return base.k === 'class' ? to : undefined; }, env)"),
    ("isa says nothing", TYPES, "            if (e.kind === 'isa' && e.left.kind === 'var') {", "            if (false && e.kind === 'isa' && e.left.kind === 'var') {"),
    ("the truth of any Maybe is defined", TYPES, "cur => (cur.k === 'maybe' && REFS.has(cur.of.k) ? cur.of : undefined), env), f: NOTHING };", "cur => (cur.k === 'maybe' ? cur.of : undefined), env), f: NOTHING };"),
    ("the truth of a variable says nothing", TYPES, "            if (e.kind === 'var') return { t: one(names.of.get(e)!,", "            if (false && e.kind === 'var') return { t: one(names.of.get(e)!,"),
    ("what the left of && says outlives a write on its right (T970)", TYPES, "const before: Narrow = new Map([...(and ? l.t : l.f)].filter(([id]) => !written.has(id)));", "const before: Narrow = new Map([...(and ? l.t : l.f)]);"),
    ("A && B false says what A says when false", TYPES, "return and ? { t: merged(before, r.t), f: NOTHING } : { t: NOTHING, f: merged(before, r.f) };", "return and ? { t: merged(before, r.t), f: l.f } : { t: NOTHING, f: merged(before, r.f) };"),
    ("A || B true says what A says when true", TYPES, "return and ? { t: merged(before, r.t), f: NOTHING } : { t: NOTHING, f: merged(before, r.f) };", "return and ? { t: merged(before, r.t), f: NOTHING } : { t: l.t, f: merged(before, r.f) };"),
    ("a test with a write of the variable still speaks of it", TYPES, "return w === undefined || (w.length === 1 && assigned.has(w[0]!)); }));", "return true; }));"),
    ("defined of an assignment is a write like any other", TYPES, "return w === undefined || (w.length === 1 && assigned.has(w[0]!)); }));", "return w === undefined; }));"),
    # ---- the regions that are expressions (D394)
    ("the right side of && is no region", TYPES, "const says = e.op === '&&' || e.op === 'and' ? factsOf(e.left, ctx).t : e.op === '||'", "const says = e.op === '&&' || e.op === 'and' ? NOTHING : e.op === '||'"),
    ("the right side of || is no region", TYPES, ": e.op === '||' || e.op === 'or' ? factsOf(e.left, ctx).f : NOTHING;", ": NOTHING;"),
    ("the right side of || is read as of &&", TYPES, ": e.op === '||' || e.op === 'or' ? factsOf(e.left, ctx).f : NOTHING;", ": e.op === '||' || e.op === 'or' ? factsOf(e.left, ctx).t : NOTHING;"),
    ("an arm of ?: is no region", TYPES, "return join(typeOf(e.then, region(ctx, says.t, e.then)), typeOf(e.else, region(ctx, says.f, e.else)));", "return join(typeOf(e.then, ctx), typeOf(e.else, region(ctx, says.f, e.else)));"),
    ("the other arm of ?: is no region", TYPES, "return join(typeOf(e.then, region(ctx, says.t, e.then)), typeOf(e.else, region(ctx, says.f, e.else)));", "return join(typeOf(e.then, region(ctx, says.t, e.then)), typeOf(e.else, ctx));"),
    ("an expression with a write of the variable is narrowed (T971)", TYPES, "return { ...ctx, narrow: merged(ctx.narrow, new Map([...says].filter(([id]) => !written.has(id)))) };", "return { ...ctx, narrow: merged(ctx.narrow, says) };"),
    # ---- a block (D394)
    ("a narrowing goes on after a write", TYPES, "                    if (w === undefined) continue;\n                    env = without(env, id);", "                    if (w === undefined) continue;"),
    ("the statement that writes is read narrowed (T972)", TYPES, "                    if (!plain) here = without(here, id);\n", ""),
    ("no statement that writes is read narrowed, $v = E among them", TYPES, "                    if (!plain) here = without(here, id);", "                    here = without(here, id);"),
    ("any assignment's right side is read narrowed", TYPES, "s.expr.target.kind === 'var' && w.length === 1 && w[0] === s.expr;", "s.expr.target.kind === 'var';"),
    ("what a guard says is forgotten", TYPES, "            if (more !== undefined && more.size > 0) env = merged(env, more);\n", ""),
    # ---- if, and its guards (D394)
    ("an arm is read as the tests before it left it", TYPES, "                walkBody(arm.body, { ...ctx, narrow: merged(carry, last.t) });", "                walkBody(arm.body, { ...ctx, narrow: carry });"),
    ("the arms after a test know nothing of its failing", TYPES, "                carry = merged(carry, last.f);\n", ""),
    ("unless is read as if", TYPES, "                last = arm.negate ? { t: said.f, f: said.t } : said;", "                last = said;"),
    ("a write in an elsif's test ends nothing (T970)", TYPES, "                carry = new Map([...carry].filter(([id]) => !written.has(id)));\n", ""),
    ("any arm of an if may be a guard (T974)", TYPES, "return s.arms.length === 1 && s.otherwise === undefined && leaves(", "return s.otherwise === undefined && leaves("),
    ("a guard may have an else (T974)", TYPES, "return s.arms.length === 1 && s.otherwise === undefined && leaves(", "return s.arms.length === 1 && leaves("),
    ("a block that does not leave is a guard", TYPES, "return s.arms.length === 1 && s.otherwise === undefined && leaves(s.arms[0]!.body.at(-1)) ? last.f : undefined;", "return s.arms.length === 1 && s.otherwise === undefined ? last.f : undefined;"),
    ("return is no leaving", TYPES, "s !== undefined && (s.kind === 'return' || s.kind === 'exit' ||", "s !== undefined && (s.kind === 'exit' ||"),
    ("exit is no leaving", TYPES, "s !== undefined && (s.kind === 'return' || s.kind === 'exit' ||", "s !== undefined && (s.kind === 'return' ||"),
    ("next and last are no leaving", TYPES, "(s.kind === 'jump' && (s.name === 'next' || s.name === 'last'))", "false"),
    ("last is no leaving", TYPES, "(s.kind === 'jump' && (s.name === 'next' || s.name === 'last'))", "(s.kind === 'jump' && s.name === 'next')"),
    ("die is no leaving", TYPES, "        || (s.kind === 'do' && behind(s.expr).kind === 'listop' && (behind(s.expr) as Expr & { kind: 'listop' }).op === 'die'));", "        );"),
    # ---- while (D394, D396)
    ("the block of do { } while is read as a while's (T975)", TYPES, "            if (s.post) { typeOf(s.test, ctx); walkBody(s.body, ctx); return; }\n", ""),
    ("until is read as while", TYPES, "merged(ctx.narrow, s.negate ? said.f : said.t) });", "merged(ctx.narrow, said.t) });"),
    ("a while's block is no region", TYPES, "            walkBody(s.body, { ...ctx, narrow: merged(ctx.narrow, s.negate ? said.f : said.t) });\n            return;", "            walkBody(s.body, ctx);\n            return;"),
    ("a typed loop over input is refused as it was", TYPES, "            if (line !== undefined) lineLoops.add(line);\n", ""),
    ("any assignment in a while's test is the loop over input", TYPES, "a.target.kind !== 'my' || behind(a.value).kind !== 'readline') return undefined;", "a.target.kind !== 'my') return undefined;"),
    ("the line is not held to its type in the loop's body", GEN, "const hold = held === undefined ? [] : [`cx->line = ${lineAt(s.pos)};`, typeTest(out.names, out.fn, declValue(out.names, line!), held)];", "const hold: string[] = [];"),
    # ---- a default (D395)
    ("$v //= E narrows nothing", TYPES, "            return new Map([[id, type.of]]);\n        }\n        case 'block':", "            return;\n        }\n        case 'block':"),
    ("$v //= E narrows whatever E is (T975)", TYPES, "given === undefined || !sub(given, type.of)) return;", "given === undefined) return;"),
    ("$v ||= E narrows as //= does", TYPES, "            if (a.kind !== 'assign' || a.op !== '//=' || a.target.kind !== 'var') return;", "            if (a.kind !== 'assign' || (a.op !== '//=' && a.op !== '||=') || a.target.kind !== 'var') return;"),
]

argv = sys.argv[1:]
WORK = 'build/mut25d'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/9[89][0-9][0-9]-types-*.pl')):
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
            run = checks.run_capped([exe], checks.program_environment(hdr), checks.printf_b(hdr.get('stdin', '')), 60, cwd=d)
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

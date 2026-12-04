# broken.py DIR NAME...: copies of the compiler (compiler/, bin/, runtime/) under
# DIR/NAME, each with one rule of step 25d's taken out of types.ts, to see the
# generators go red: CURLY_ROOT=DIR/NAME python3 writes.py, or reach.py. The
# tree itself is not touched. Each replacement must match once.
#   m1   a block's narrowing does not end at a write (the statements after it)
#   m1b  nor does the writing statement itself read un-narrowed
#   m2   an expression region is narrowed whatever it writes
#   m3   a test with a write of the variable still speaks of it (see the write-up:
#        the other rules cover everything this one does, and nothing goes red)
#   m4   A || B, true, says what A and B say when true
#   m5   a guard is any one-armed if, leaving or not
#   m6   the block of do { } while is narrowed by its test
#   m7   a variable a sub writes is narrowed
#   m8   a write in an elsif's test does not end what the tests before it said
#   m9   what the left of && says outlives a write on its right
#   m10  a chain whose first arm leaves is a guard of its last test
#   m11  `$v //= E;` narrows whatever E is
import os, shutil, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../..'))
S = os.path.abspath(sys.argv[1])
M = {
 'm1': [("                    env = without(env, id);\n", "")],
 'm1b': [("                    if (!plain) here = without(here, id);\n", "")],
 'm2': [("return { ...ctx, narrow: merged(ctx.narrow, new Map([...says].filter(([id]) => !written.has(id)))) };", "return { ...ctx, narrow: merged(ctx.narrow, says) };")],
 'm3': [("return { t: keep(said.t), f: keep(said.f) };", "return said;")],
 'm4': [("return and ? { t: merged(before, r.t), f: NOTHING } : { t: NOTHING, f: merged(before, r.f) };", "return and ? { t: merged(before, r.t), f: NOTHING } : { t: merged(l.t, r.t), f: merged(before, r.f) };")],
 'm5': [("return s.arms.length === 1 && s.otherwise === undefined && leaves(s.arms[0]!.body.at(-1)) ? last.f : undefined;", "return s.arms.length === 1 && s.otherwise === undefined ? last.f : undefined;")],
 'm6': [("if (s.post) { typeOf(s.test, ctx); walkBody(s.body, ctx); return; }", "")],
 'm7': [("const narrowable = (id: number, ctx: Ctx): boolean => declared.has(id) && !foreign.has(id) &&", "const narrowable = (id: number, ctx: Ctx): boolean => declared.has(id) &&")],
 'm8': [("carry = new Map([...carry].filter(([id]) => !written.has(id)));", "")],
 'm9': [("const before: Narrow = new Map([...(and ? l.t : l.f)].filter(([id]) => !written.has(id)));", "const before: Narrow = and ? l.t : l.f;")],
 'm10': [("return s.arms.length === 1 && s.otherwise === undefined && leaves(s.arms[0]!.body.at(-1)) ? last.f : undefined;", "return s.otherwise === undefined && leaves(s.arms[0]!.body.at(-1)) ? last.f : undefined;")],
 'm11': [("if (!narrowable(id, ctx) || type?.k !== 'maybe' || given === undefined || !sub(given, type.of)) return;", "if (!narrowable(id, ctx) || type?.k !== 'maybe' || given === undefined) return;")],
}
for name in sys.argv[2:]:
    d = os.path.join(S, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for sub in ('compiler', 'bin', 'runtime'):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(d, sub))
    for f in ('package.json',):
        if os.path.exists(os.path.join(ROOT, f)): shutil.copy(os.path.join(ROOT, f), d)
    p = os.path.join(d, 'compiler/src/types.ts')
    s = open(p).read()
    for a, b in M[name]:
        assert s.count(a) == 1, (name, a, s.count(a))
        s = s.replace(a, b)
    open(p, 'w').write(s)
    print('made', name)

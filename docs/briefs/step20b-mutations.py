#!/usr/bin/env python3
"""Break step 20b on purpose, one way at a time, in the regex compiler, the
parser, the checker, shapes.ts, the generator and the runtime, and see that
a test goes red each time (D356, D357, D359; T891 to T939).

    python3 docs/briefs/step20b-mutations.py            # all of them
    python3 docs/briefs/step20b-mutations.py "unseen"   # those named so
    python3 docs/briefs/step20b-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken compiler is a copy of bin/,
compiler/src/ and runtime/ under build/mut20b/tree/. Each breakage is run
over the step's tests, t/8900 to t/8992, the refused ones first, until one
fails. A breakage of the runtime is run on a runtime compiled from the
broken copy, and the next breakage on one compiled again.

A record of step 20b, and not part of make test: each breakage is a piece
of the text as it was then, and one that no longer matches stops the run."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

REGEX = 'compiler/src/regex.ts'
PARSE = 'compiler/src/parser.ts'
CHECK = 'compiler/src/checker.ts'
SHAPES = 'compiler/src/shapes.ts'
GEN = 'compiler/src/codegen.ts'
RT = 'runtime/split.c'

MUTATIONS = [
    # ---- the pattern (D356)
    ('the empty pattern is refused to split', REGEX, "if (end === 0 && !split) refuse(", "if (end === 0) refuse("),
    ('^ alone is not ^ under /m (T892)', REGEX, "    if (split && startOnly(tree)) multi = true;\n", ""),
    ('(?:^) is not ^ alone (T915)', REGEX, "(n.k === 'group' && n.n === 0 && startOnly(n.body)) || ", ""),
    ('a string with a character a pattern reads is taken as its characters', PARSE, "} else if (meta !== undefined) {", "} else if (false) {"),
    ("a string of one space is no awk's way (T893)", PARSE, "if (v === ' ') {", "if (false) {"),
    ('/g on the pattern is taken', PARSE, "if (first.flags.includes('g')) refuse(", "if (false) refuse("),
    ('what follows the pattern is taken (T939)', PARSE, "if (!alone && after.kind !== ',' && !over(after)) {", "if (false) {"),
    ('a fourth argument is taken', PARSE, "if (peek().kind === ',') refuse('a fourth argument of split", "if (false) refuse('a fourth argument of split"),
    # ---- the unseen limit (T891, T919)
    ('no unseen limit', PARSE, "                    if (scalars) value = unseen(value) ?? value;\n", ""),
    ('no unseen limit through brackets', PARSE, "                        if (v.kind !== 'list' || v.items.length !== 1) return undefined;\n", "                        return undefined;\n"),
    ('an unseen limit with an array among the targets', PARSE, "const scalars = targets.every(x =>", "const scalars = targets.some(x =>"),
    ('an unseen limit in place of a written one', PARSE, "return v.limit === undefined || (v.limit.kind === 'int' && v.limit.value === 0n) ? { ...v, unseen: targets.length + 1 } : undefined;", "return { ...v, unseen: targets.length + 1 };"),
    ('the generator does not tell the runtime of the unseen limit', GEN, "const how = (e.awk ? 1 : 0) | (e.unseen !== undefined || e.limit !== undefined ? 2 : 0);", "const how = (e.awk ? 1 : 0) | (e.limit !== undefined ? 2 : 0);"),
    # ---- the limit and the count (D357, D359)
    ('a limit made of constants is taken (T916)', CHECK, "if (l !== undefined && !written && folds(l)) {", "if (false) {"),
    ('a written negative limit is refused', CHECK, "(l.kind === 'unary' && l.op === '-' && l.operand.kind === 'int' && l.operand.value !== 0n)", "false"),
    ('a count with captures is taken (T912)', CHECK, "if (e.kind === 'split' && e.regex.groups > 0) refuse(", "if (false) refuse("),
    ('a sub that gives back a split gives no list', SHAPES, "|| handsOn(e, gives) || counted(e))", "|| handsOn(e, gives))"),
    ('split is no list in a list', SHAPES, "        || e.kind === 'split'\n", ""),
    ("the generator does not tell the runtime of awk's way", GEN, "const how = (e.awk ? 1 : 0) |", "const how = 0 |"),
    # ---- the runtime's walk (T894, T895, T914, T924)
    ('a match of no length where a field begins is taken (T894)', RT, "if (!re_search(&m, at, at)) break;", "if (!re_search(&m, at, -1)) break;"),
    ('trailing empty fields are kept', RT, "    } else if (given == 0) {\n", "    } else if (0) {\n"),
    ('a trailing undef is not taken away (T895)', RT, "(m.found[2 * n - 2] < 0 || m.found[2 * n - 1] <= m.found[2 * n - 2])", "(m.found[2 * n - 2] >= 0 && m.found[2 * n - 1] <= m.found[2 * n - 2])"),
    ('a trailing empty value is not taken away, only undef (T914)', RT, "(m.found[2 * n - 2] < 0 || m.found[2 * n - 1] <= m.found[2 * n - 2])", "(m.found[2 * n - 2] < 0)"),
    ('the field after the last match is not kept for a limit', RT, "if (at < len || (n > 0 && given != 0)) {", "if (at < len) {"),
    ('a limit is one field more', RT, "int64_t left = given > 0 ? given : INT64_MAX;", "int64_t left = given > 0 ? given + 1 : INT64_MAX;"),
    ("awk's way skips no blanks (T924)", RT, "    if (how & RT_SPLIT_AWK) {\n", "    if (0) {\n"),
    ('no captures between the fields', RT, "        for (int32_t k = 1; k <= groups; k++) {\n            m.found[m.nfound++] = m.caps[2 * k];\n            m.found[m.nfound++] = m.caps[2 * k + 1];\n        }\n        n += 1 + (uint64_t)groups;", "        n += 1;"),
    ('a limit that is not an Int is taken', RT, "if (limit.tag != RT_TAG_INT) rt_fault(", "if (0) rt_fault("),
    ('a count with captures given back by a sub does not fault (T912)', RT, 'if (re->groups > 0) rt_fault(cx, "split where one value', 'if (0) rt_fault(cx, "split where one value'),
    ('what was tried where the last match ended is remembered (D240)', RT, "        re_forget(&m, at);\n", ""),
]

argv = sys.argv[1:]
WORK = 'build/mut20b'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/89[0-9][0-9]-split-*.pl')):
    tests.append((src, open(src[:-3] + '.expected', 'rb').read(), checks.headers(src)))
# The refusals, which are only compiled, before what runs.
tests.sort(key=lambda t: (t[2].get('kind') != 'refused', t[0]))


def passes(test, driver):
    src, expected, hdr = test
    name = os.path.basename(src)[:-3]
    exe = os.path.abspath(f'{WORK}/{name}')
    built = subprocess.run(['node', driver, '-o', exe, src], capture_output=True)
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

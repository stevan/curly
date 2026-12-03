#!/usr/bin/env python3
"""Break step 20a on purpose, one way at a time, in the lexer, the tr
compiler, the parser, the checker, the generator and the runtime, and see
that a test goes red each time (D351 to D361; T891 to T938).

    python3 docs/briefs/step20a-mutations.py            # all of them
    python3 docs/briefs/step20a-mutations.py "squeeze"  # those named so
    python3 docs/briefs/step20a-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken compiler is a copy of bin/,
compiler/src/ and runtime/ under build/mut20a/tree/. Each breakage is run
over the step's tests, t/8800 to t/8893 and t/5467, the refused ones
first, until one fails. A breakage of the runtime is run on a runtime
compiled from the broken copy, and the next breakage on one compiled again.

A record of step 20a, and not part of make test: each breakage is a piece
of the text as it was then, and one that no longer matches stops the run."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

LEX = 'compiler/src/lexer.ts'
TRANS = 'compiler/src/trans.ts'
PARSE = 'compiler/src/parser.ts'
CHECK = 'compiler/src/checker.ts'
GEN = 'compiler/src/codegen.ts'
RT = 'runtime/trans.c'
MUTATIONS = [
    # ---- the lexer
    ("a '#' between the two parts is skipped as a comment (T937)", LEX, "if (at() === '#') refuse(`a '#' between the two parts", "if (false) refuse(`a '#' between the two parts"),
    ('a blank after tr is taken', LEX, "' \\t\\n'.includes(src[wordEnd(i)] ?? 'a') && '/{([<'.includes(src[past(wordEnd(i), true)] ?? 'a') && !src.startsWith('=>', past(wordEnd(i), true))) {", "false) {"),
    # ---- the lists (D358)
    ('$ and @ are taken as characters (T902)', TRANS, "if (ch === '$' || ch === '@') {", "if (false) {"),
    ('a case escape is taken for its letter (T920)', TRANS, "} else if (CASE_ESCAPES.includes(e)) {\n", "} else if (CASE_ESCAPES.includes(e)) {\n            atoms.push({ c: e.codePointAt(0)!, pos: where, hyphen: false });\n            i += 1;\n            continue;\n"),
    ('an escaped - makes a range (T917)', TRANS, "atoms.push({ c: e.codePointAt(0)!, pos: where, hyphen: false });\n            i += e.length;", "atoms.push({ c: e.codePointAt(0)!, pos: where, hyphen: e === '-' });\n            i += e.length;"),
    ('a - made by \\x makes a range (T917)', TRANS, "atoms.push({ c: parseInt(digits, 16), pos: where, hyphen: false });", "atoms.push({ c: parseInt(digits, 16), pos: where, hyphen: parseInt(digits, 16) === 45 });"),
    ('a - hard after a range is taken (T920)', TRANS, "if (afterRange && a.hyphen && k + 1 < atoms.length) {", "if (false) {"),
    ('a range downward is taken (T907)', TRANS, "if (a.c > to.c) refuse(", "if (false) refuse("),
    ('a character given twice takes its last place (T907)', TRANS, "    const held = firstWins(pieces);\n", "    const held = firstWins(pieces.slice().reverse());\n"),
    ('past a short replacement a character is deleted, not the last again', TRANS, "kind = d ? TR.DELETE : rlen === 0 ? TR.IDENTITY : TR.CONSTANT;", "kind = d || rlen > 0 ? TR.DELETE : TR.IDENTITY;"),
    ('under /d an empty replacement deletes nothing (T922)', TRANS, "kind = d ? TR.DELETE : rlen === 0 ? TR.IDENTITY : TR.CONSTANT;", "kind = d && rlen > 0 ? TR.DELETE : rlen === 0 ? TR.IDENTITY : TR.CONSTANT;"),
    ('a replacement longer than the search list is taken (T907)', TRANS, "if (rlen > slen) refuse(", "if (false) refuse("),
    ('/d with a replacement as long is taken (T922)', TRANS, "if (d && rlen > 0 && rlen === slen) refuse(", "if (false) refuse("),
    ('/d with an empty replacement is refused as useless (T922)', TRANS, "if (d && rlen > 0 && rlen === slen) refuse(", "if (d && rlen === slen) refuse("),
    ('under /c a replacement of two is taken (T903)', TRANS, "if (rlen > 1) refuse('under /c a replacement of more", "if (false) refuse('under /c a replacement of more"),
    ('under /cd a replacement is taken (T913)', TRANS, "if (rlen === 1 && d) refuse(", "if (false) refuse("),
    ('/c takes what the list holds', TRANS, "return { ranges, complement: true,", "return { ranges, complement: false,"),
    ('a table across U+0100 is taken (T910)', TRANS, "if (made > 0xff) {", "if (false) {"),
    ('a crossing by the last repeated is not seen (T910)', TRANS, ": p.kind === TR.CONSTANT ? p.to : -1;", ": p.kind === TR.CONSTANT ? -1 : -1;"),
    ('a replacement that makes every character itself is taken (T911)', TRANS, "if (rlen > 0 && !d && !s && held.every(", "if (false && held.every("),
    ('an empty replacement under /s is a count, which stores nothing', TRANS, "const mode = r ? 'copy' : rlen === 0 && !d && !s ? 'count' : 'change';", "const mode = r ? 'copy' : rlen === 0 && !d ? 'count' : 'change';"),
    ('a flag given twice is taken', TRANS, "if (seen.has(f)) refuse(`/${f} given twice`, flagsAt);", ""),
    ('a flag perl does not know is taken', TRANS, "if (!'cdsr'.includes(f)) refuse(", "if (false) refuse("),
    # ---- the parser (D354, D355)
    ("'!~' with tr is taken (T935)", PARSE, "if (t.text === '!~') refuse(`'!~' with ${right.word}", "if (false) refuse(`'!~' with ${right.word}"),
    ("'**' after tr is taken (T918)", PARSE, "if (peek().kind === 'op' && peek().text === '**') {\n            refuse(`'**' after the ${t.word}", "if (false) {\n            refuse(`'**' after the ${t.word}"),
    ('any value is a place', PARSE, "} else if (!place) {\n                refuse(`what stands left of", "} else if (false) {\n                refuse(`what stands left of"),
    ('an assigning operator to an element in brackets is taken', PARSE, "if (!(target.kind === 'var' || target.kind === 'my') && !(", "if (false && !("),
    # ---- the checker (D355, D360, D361)
    ('a tr is no change, for D76 and the rest', CHECK, "const transStep = (e: Expr): Step | undefined => {\n", "const transStep = (e: Expr): Step | undefined => {\n    if (e.kind === 'trans') return undefined;\n"),
    ('a tr changes nothing a read-only rule sees (D360)', CHECK, "    const ts = transStep(e);\n    if (ts !== undefined) return changesItself(w, ts, direct);\n", ""),
    ('a tr that changes is no statement', CHECK, "            || transStep(s.expr) !== undefined", ""),
    ('a count alone has the words of any value (D361)', CHECK, "if (!does && !last && s.expr.kind === 'trans') {", "if (false) {"),
    ('the my of a bracketed assignment before a tr is refused', CHECK, "if (s.expr.kind === 'trans' && s.expr.subject.kind === 'assign' && s.expr.subject.target.kind === 'my') {", "if (false) {"),
    # ---- the generator (T911, T928)
    ('an element is worked out again for the store (T928)', GEN, "return change(held.c, now => b.lines.push(`${elem(t)}_put(cx, ${array}, ${at}, ${now});`));", "return change(held.c, now => b.lines.push(`${elem(t)}_put(cx, ${array}, ${made(b, t, array, last)}, ${now});`));"),
    ('a variable is stored only when a character was taken (T911)', GEN, "return change(v, now => b.lines.push(`${v} = ${now};`));", "return change(v, now => b.lines.push(`if (rt_is_true(cx, rt_trans_count(cx, &${table}, ${v}))) ${v} = ${now};`));"),
    ('the count is of the new string', GEN, "const count = temp(b, `rt_trans_count(cx, &${table}, ${held})`);\n            const now = temp(b, `rt_trans_apply(cx, &${table}, ${held})`);", "const now = temp(b, `rt_trans_apply(cx, &${table}, ${held})`);\n            const count = temp(b, `rt_trans_count(cx, &${table}, ${now.c})`);"),
    ('a copy stores', GEN, "if (e.table.mode !== 'change') {", "if (e.table.mode === 'count') {"),
    # ---- the runtime (T903, T925)
    ('a deleted character ends a run (T925)', RT, "        if (to == TR_GONE) continue;\n", "        if (to == TR_GONE) { last = -1; continue; }\n"),
    ('a character the table does not take does not end a run (T925)', RT, "            *chars += 1;\n            last = -1;\n            continue;\n", "            *chars += 1;\n            continue;\n"),
    ('a deleted character is not counted', RT, "for (uint64_t at = 0; at < s->len; at += (uint64_t)size) n += trans_one(t, decode(s->bytes + at, &size), &to);", "for (uint64_t at = 0; at < s->len; at += (uint64_t)size) { int took = trans_one(t, decode(s->bytes + at, &size), &to); n += took && to != TR_GONE; }"),
    ('under /c the table takes what a range holds', RT, "        if (r != NULL) return 0;\n", "        if (r == NULL) return 0;\n"),
    ('a range is one off past its first character', RT, "case RT_TR_LINEAR: *to = (int64_t)base + ((int64_t)c - r[0]); break;", "case RT_TR_LINEAR: *to = (int64_t)base + ((int64_t)c - r[0]) + (c > (uint32_t)r[0]); break;"),
]

argv = sys.argv[1:]
WORK = 'build/mut20a'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/88[0-9][0-9]-tr-*.pl') + ['t/5467-re-transliteration.pl']):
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

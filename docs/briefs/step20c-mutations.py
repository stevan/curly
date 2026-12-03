#!/usr/bin/env python3
"""Break step 20c on purpose, one way at a time, in the lexer, the parser,
the checker, the generator and the runtime, and see that a test goes red
each time (D352 to D355, D360, D361, D364; T896 to T938).

    python3 docs/briefs/step20c-mutations.py            # all of them
    python3 docs/briefs/step20c-mutations.py "group"    # those named so
    python3 docs/briefs/step20c-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken compiler is a copy of bin/,
compiler/src/ and runtime/ under build/mut20c/tree/. Each breakage is run
over the step's tests, t/9000 to t/9112 and the three older ones it moved
(t/5408, t/5468, t/8886), the refused ones first, until one fails. A breakage of the runtime is run on a runtime compiled from the
broken copy, and the next breakage on one compiled again.

A record of step 20c, and not part of make test: each breakage is a piece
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
PARSE = 'compiler/src/parser.ts'
CHECK = 'compiler/src/checker.ts'
GEN = 'compiler/src/codegen.ts'
RT = 'runtime/subst.c'

MUTATIONS = [
    # ---- the lexer: the replacement's text and the /e code
    ('$1 in a replacement is no group', LEX, "        if (groups && sigil === '$') {\n            const n = group(where);", "        if (false) {\n            const n = group(where);"),
    ('\\1 in a replacement is a character (T933)', LEX, "if (replacing && at() >= '1' && at() <= '9' && !isDigit(src[i + 1] ?? '')) refuse(", "if (false) refuse("),
    ("a backslash before the replacement's bracket is a qq's (T929)", LEX, "if (brackets.includes(at()) && replacing) refuse(", "if (false) refuse("),
    ('a subscript after $1 is text (T931)', LEX, "        if (at() === '[' || at() === '{' || (src.startsWith('->', i) && (then === '[' || then === '{'))) {\n            const next = at() === '-' ? '->' + then : at();\n            refuse(`'${next}' hard after ${name} in a replacement", "        if (false) {\n            const next = at() === '-' ? '->' + then : at();\n            refuse(`'${next}' hard after ${name} in a replacement"),
    ('$0 is group 0 (T932)', LEX, "if (digits[0] === '0') refuse(", "if (false) refuse("),
    ('$10 is group 10', LEX, "if (digits.length > 1) refuse(`${shown(digits)} in a replacement: of the groups", "if (false) refuse(`${shown(digits)} in a replacement: of the groups"),
    ('a group is no key in a replacement (D364)', LEX, "if (groups && (isDigit(at()) || at() === '&')) found = { kind: 'group'", "if (false) found = { kind: 'group'"),
    ('a group is no index in a replacement (D364)', LEX, "if (groups && (isDigit(at()) || at() === '&')) return { kind: 'group', n: group(where)!, pos: where };", ""),
    ("a comment in /e code runs past its delimiter", LEX, "run(ch => ch !== '\\n' && (region === undefined || i < region.end), true);", "run(ch => ch !== '\\n', true);"),
    ('a backslash before the delimiter in /e code is read (T930)', LEX, "                if (at() === '\\\\' && delimiters.includes(src[i + 1] ?? '')) {\n                    refuse(", "                if (false) {\n                    refuse("),
    ("a '#' between the parts is no refusal of its own (T937)", LEX, "if (at() === '#') refuse(`a '#' between the two parts of an s///", "if (false) refuse(`a '#' between the two parts of an s///"),
    ('/ee is /e', LEX, "        if (flags.split('e').length > 2) refuse(", "        if (false) refuse("),
    ('/e code that runs past its delimiter goes on (T936)', LEX, "            if (i > region.end) refuse(", "            if (false) refuse("),
    ('an s/// in /e code is lexed', LEX, "                if (region !== undefined) refuse('an s/// in an /e replacement", "                if (false) refuse('an s/// in an /e replacement"),
    ('a heredoc in /e code is read', LEX, "            if (region !== undefined) refuse('a heredoc in an /e replacement", "            if (false) refuse('a heredoc in an /e replacement"),
    ('a slash after a tr begins a pattern', LEX, "            || last?.kind === 'trans' || last?.kind === 'substEnd' || last?.kind === 'group'", "            || last?.kind === 'substEnd' || last?.kind === 'group'"),
    ("a slash after an /e's code begins a pattern", LEX, "            || last?.kind === 'trans' || last?.kind === 'substEnd' || last?.kind === 'group'", "            || last?.kind === 'trans' || last?.kind === 'group'"),
    ('$1 in /e code is a variable a match sets', LEX, "            if (groups && (isDigit(at()) || at() === '&' ||", "            if (false && (isDigit(at()) || at() === '&' ||"),
    # ---- the parser
    ('a group past the pattern\'s is taken (T898)', PARSE, "if (n > groupsOf) refuse(", "if (false) refuse("),
    ('/r is no copy', PARSE, "const copy = r > 0;", "const copy = false;"),
    ("'**' after an s/// is taken (T918)", PARSE, "refuse(`'**' after the s/// of '${op}'", "(() => {})(`'**' after the s/// of '${op}'"),
    ('what is no place is changed (D354)', PARSE, "                refuse(`what stands left of '${op}' is no place, and this s/// changes", "                (() => {})(`what stands left of '${op}' is no place, and this s/// changes"),
    ("'!~' with s/// is taken (T935)", PARSE, "if (t.text === '!~') refuse(`'!~' with s///", "if (false) refuse(`'!~' with s///"),
    ('an empty /e is no refusal of its own', PARSE, "if (peek().kind === 'substEnd') refuse(", "if (false) refuse("),
    ('$1 = ... is no refusal of its own (T934)', PARSE, "                if (left.kind === 'group') {", "                if (false) {"),
    ('$1++ is no refusal of its own (T934)', PARSE, "if (after.kind === 'op' && stepOp(after.text)) refuse(", "if (false) refuse("),
    # ---- the checker
    ('an s/// is no change of its place (D355)', CHECK, " && !(e.kind === 'subst' && !e.copy)) return undefined;", ") return undefined;"),
    ('a match in /e code is taken (T899)', CHECK, "    if (e.code) look(e.replacement);", ""),
    ('a sub in /e code is taken (T926)', CHECK, "        if (x.kind === 'anonsub') refuse(", "        if (false) refuse("),
    ('/e code may change the place (T900)', CHECK, "        if (held.has(id)) refuse(`this replacement can change", "        if (false) refuse(`this replacement can change"),
    ('s///r alone is no refusal of its own (T921)', CHECK, "        if (!does && !last && s.expr.kind === 'subst') {", "        if (false) {"),
    ('perl warns of 1 alone (D361)', CHECK, "    if (n === 0 || n === 1) return 'the constants 0 and 1 there';", ""),
    ('perl warns of a match alone (D361)', CHECK, "    if (e.kind === 'match' && e.negate !== true) return 'a match there';", ""),
    ("$_'s refusal does not say /r (D360)", CHECK, " : e.kind === 'subst' ? ', or make a new string, s/.../.../r' : '';", " : '';"),
    # ---- the generator
    ('the place is stored when nothing was replaced (T906, T911)', GEN, "        b.lines.push(`if (${n} > 0) {`, `${made_.c} = rt_subst_rest(", "        b.lines.push(`if (1) {`, `${made_.c} = rt_subst_rest("),
    ("an element's index is worked out again for the store (T928)", GEN, "                const at = index.place ? temp(b, index.c) : index;", "                const at = index;"),
    ('/r that matched nothing gives the new string (T927)', GEN, "e.copy ? `${n} > 0 ? ${made_.c} : ${held.c}`", "e.copy ? `${made_.c}`"),
    ('none replaced is 0, not false (T896)', GEN, ": `${n} > 0 ? rt_int(${n}) : rt_bool(0)`", ": `rt_int(${n})`"),
    # ---- the runtime
    ('without /g every match is replaced', RT, "        if (!re->global) break;\n", ""),
    ("split's rule for empty matches in place of /g's (T897)", RT, "        notempty = m.caps[0] == m.caps[1] ? m.caps[1] : -1;", "        notempty = m.caps[1];"),
    ('what was tried where the last match ended is remembered (D240)', RT, "        re_forget(&m, from);\n", ""),
    ('the text before a match is from its start', RT, "    int64_t from = k == 0 ? 0 : subst_bound(cx, re, found, k - 1, 1);", "    int64_t from = k == 0 ? 0 : subst_bound(cx, re, found, k - 1, 0);"),
    ('the text after the last match is dropped', RT, "    return subst_append(cx, made, s, from, (int64_t)s->len, &STR_FALSE);", "    return subst_append(cx, made, s, from, from, &STR_FALSE);"),
    ("a group's end is the next group's start", RT, "    int64_t to = subst_bound(cx, re, found, k, 2 * n + 1);", "    int64_t to = subst_bound(cx, re, found, k, 2 * n + 2);"),
    ('a character past ASCII counts once a byte', RT, "    for (int64_t k = from; k < to; k++) gap_chars += !continues(subject->bytes[k]);", "    for (int64_t k = from; k < to; k++) gap_chars += 1;"),
    ('the replacement is no string first, and undef is nothing', RT, "    scratch y;\n    const rt_str *t = to_str(cx, replacement, &y);", "    scratch y;\n    const rt_str *t = replacement.tag == RT_TAG_UNDEF ? &STR_FALSE : to_str(cx, replacement, &y);"),
]

argv = sys.argv[1:]
WORK = 'build/mut20c'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/90[0-9][0-9]-*.pl') + glob.glob('t/91[01][0-9]-subst-*.pl') + ['t/5408-re-substitution.pl', 't/5468-re-substitution-alone.pl', 't/8886-tr-ref-substitution.pl']):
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

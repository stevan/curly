#!/usr/bin/env python3
"""Break steps 21c and 22d on purpose, one way at a time, in the lexer, the
parser, the checker, shapes.ts, the generator and the runtime, and see that
a test goes red each time (D399 to D412; T976 to T990).

    python3 docs/briefs/step21c-22d-mutations.py            # all of them
    python3 docs/briefs/step21c-22d-mutations.py "errno"    # those named so
    python3 docs/briefs/step21c-22d-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken compiler is a copy of bin/,
compiler/src/ and runtime/ under build/mut21c/tree/. Each breakage is run
over the steps' tests, t/7100 to t/7299 and t/976 to t/978, the refused
ones first, until one fails. A breakage of the runtime is run on a runtime
compiled from the broken copy, and the next breakage on one compiled again.

A record of the two steps, and not part of make test: each breakage is a
piece of the text as it was then, and one that no longer matches stops the
run."""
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
SHAPES = 'compiler/src/shapes.ts'
GEN = 'compiler/src/codegen.ts'
NAMES = 'compiler/src/names.ts'
DIR = 'runtime/dir.c'
FILE = 'runtime/file.c'
DATE = 'runtime/date.c'

MUTATIONS = [
    # ---- a file test's grammar (D400)
    ('a file test before => is a test', LEX, " && !src.startsWith('=>', past(i + 2, true))) {\n            // A file test", ") {\n            // A file test"),
    ('a file test where an operator is wanted is let by', PARSE, "            if (t.kind === 'word' && isFileTest(t.text)) {\n                refuse(`${t.text} where an operator", "            if (false) {\n                refuse(`${t.text} where an operator"),
    ("a file test's brackets end its operand", PARSE, "        if (name.test) return fileTest(head);\n", ""),
    ('more after the brackets is taken (T976)', PARSE, "if (open.kind === '(' && arg.bracketed !== true) {", "if (false) {"),
    ('a list in the brackets is taken', PARSE, "if (arg.kind === 'list') refuse(`${head.text} of a list", "if (false) refuse(`${head.text} of a list"),
    ('a stacked test is taken (T976)', PARSE, "        if (open.kind === 'word' && isFileTest(open.text)) {\n", "        if (false) {\n"),
    ('a test with nothing after it is refused', PARSE, "            return { kind: 'apply', name: head.text, args: [topic(head)], pos: head.pos };\n        }\n        if (open.kind === '?' || open.kind === ':' || open.kind === '}'", "            refuse('no topic', head.pos);\n        }\n        if (open.kind === '?' || open.kind === ':' || open.kind === '}'"),
    ('a test before ? reads $_', PARSE, "            refuse(`${head.text} before ${show(open)}: perl may read on for its operand; write ${head.text} $_`, head.pos);", "            return { kind: 'apply', name: head.text, args: [topic(head)], pos: head.pos };"),
    ('a test that is cut is not named', PARSE, "/^[lpSbctoORWXugkTBMAC]$/.test(word.text) && touching(k)", "false"),
    # ---- what a test gives (D401, D402)
    ('-e of nothing is false, not undef', DIR, "return file_ask(cx, path, &st, 0) ? rt_bool(1) : file_failed(cx, rt_undef());", "return file_ask(cx, path, &st, 0) ? rt_bool(1) : file_failed(cx, rt_bool(0));"),
    ('-f is -e', DIR, "rt_bool(S_ISREG(st.st_mode))", "rt_bool(1)"),
    ('-d is of a file too', DIR, "rt_bool(S_ISDIR(st.st_mode))", "rt_bool(!S_ISREG(st.st_mode) || 1)"),
    ('-s of an empty file is the empty string (T978)', DIR, "    return rt_int((int64_t)st.st_size);", "    return st.st_size > 0 ? rt_int((int64_t)st.st_size) : rt_bool(0);"),
    ('-z is of any file', DIR, "rt_bool(st.st_size == 0)", "rt_bool(1)"),
    ('-x is -r', DIR, "rt_bool(file_may(&st, S_IXUSR))", "rt_bool(file_may(&st, S_IRUSR))"),
    ('root may not run a directory', DIR, " || S_ISDIR(st->st_mode);", ";"),
    ('a test that cannot ask leaves errno (D405)', DIR, "static rt_value file_failed(rt_ctx *cx, rt_value gives) {\n    cx->perl_errno = errno;\n    cx->open_failed = 1;", "static rt_value file_failed(rt_ctx *cx, rt_value gives) {"),
    ('a failure does not make $! readable (D405)', DIR, "    cx->perl_errno = errno;\n    cx->open_failed = 1;\n    // (A number", "    cx->perl_errno = errno;\n    // (A number"),
    ('the size of a file open for writing is given (T980)', DIR, 'if (file_written(cx, st)) rt_fault(cx, "the size of a file the program has open for writing");', ''),
    ('no collection before the size of a dropped handle (D402)', DIR, "        rt_collect(cx);\n        if (stat(name, st) != 0) return 0;\n", ""),
    ('a file open for reading counts as written', DIR, "g->f != NULL && g->mode == FILE_WRITE && g->dev", "g->f != NULL && g->dev"),
    ('a name that ends in a newline is asked of in silence (T987)', DIR, "if (n > 0 && name[n - 1] == '\\n') {", "if (0) {"),
    # ---- unlink, rename, mkdir, rmdir (D403)
    # (Not caught on Linux, whose unlink says EISDIR of a directory itself; a
    # Mac's says EPERM, and there t/7106 sees it.)
    ('a directory is unlinked, or the system says why not (T979)', DIR, "    if (S_ISDIR(st.st_mode)) {\n        errno = EISDIR;\n        return file_failed(cx, rt_int(0));\n    }\n", ""),
    ('unlink gives a boolean', DIR, "if (lstat(name, &st) != 0) return file_failed(cx, rt_int(0));", "if (lstat(name, &st) != 0) return file_failed(cx, rt_bool(0));"),
    ('rename the wrong way round', DIR, "rename(cx->read_buf, cx->read_buf + first) == 0", "rename(cx->read_buf + first, cx->read_buf) == 0"),
    ('rename\'s second name is over its first', DIR, "    file_name_at(cx, to, first);\n", "    file_name_at(cx, to, 0);\n"),
    ('a mode that is a string is taken', DIR, "if (mode.tag != RT_TAG_INT || mode.as.i < 0 || mode.as.i > 07777) rt_fault(", "if (0) rt_fault("),
    ('unlink of two is counted as arguments', PARSE, "if (head.text === 'unlink' && args.length > 1) refuse(", "if (false) refuse("),
    ('unlink of a list is its count', CHECK, "if (e.kind === 'apply' && e.name === 'unlink' && (shaped(e.args[0]!, () => false) || listy(e.args[0]!))) {", "if (false) {"),
    ('unlink alone is no statement', CHECK, "new Set(['close', 'closedir', 'unlink', 'rename', 'mkdir', 'rmdir'])", "new Set(['close', 'closedir', 'rename', 'mkdir', 'rmdir'])"),
    # ---- directories (D404)
    ('opendir of a handle whose file is open (T984)', DIR, 'if (f->f != NULL) rt_fault(cx, "opendir of a file handle whose file is open");', ''),
    ('open of a handle whose directory is open (T984)', FILE, 'if (f->d != NULL) rt_fault(cx, "open of a file handle whose directory is open");', ''),
    ('opendir again leaves the old directory open', DIR, "    if (f->d != NULL) closedir(f->d);\n    f->d = opendir(name);", "    if (f->d == NULL) f->d = opendir(name);\n    else return rt_int(1);"),
    ('a failed opendir is false, not undef', DIR, "return f->d != NULL ? rt_int(1) : file_failed(cx, rt_undef());", "return f->d != NULL ? rt_int(1) : file_failed(cx, rt_int(0));"),
    ('no collection when too many are open', DIR, "    if (f->d == NULL && (errno == EMFILE || errno == ENFILE)) {\n", "    if (0) {\n"),
    ("a collection does not close a handle's directory", FILE, "    if (f->d != NULL) closedir(f->d);\n    f->d = NULL;\n    if (f->f == NULL) return 0;", "    if (f->f == NULL) return 0;"),
    ('readdir skips . and ..', DIR, "    if (e == NULL) return rt_undef();\n", "    while (e != NULL && e->d_name[0] == '.') e = readdir(f->d);\n    if (e == NULL) return rt_undef();\n"),
    ('readdir of no directory gives undef', DIR, "    if (f->d == NULL) {\n        char said[96];", "    if (0) {\n        char said[96];"),
    ('closedir leaves it open', DIR, "    closedir(f->d);\n    f->d = NULL;\n    return rt_int(1);", "    return rt_int(1);"),
    ('readdir is one name where a list is wanted', NAMES, "['readdir', { kind: 'function', min: 1, rt: ['rt_readdir'], list: 'rt_list_add_names' }]", "['readdir', { kind: 'function', min: 1, rt: ['rt_readdir'] }]"),
    ('a readdir assigned in a while is tested for truth (T982)', SHAPES, "(x.kind === 'apply' && x.name === 'readdir' && x.one !== true)", "false"),
    ('scalar(readdir) in a while is tested with defined (T983)', SHAPES, "(x.kind === 'apply' && x.name === 'readdir' && x.one !== true)", "(x.kind === 'apply' && x.name === 'readdir')"),
    ('a sub that gives a readdir back gives one value', SHAPES, "    case 'apply': return lists(e);\n", ""),
    ('scalar of a date is its list', PARSE, "            return { ...of, one: true };", "            return of;"),
    # ---- dates (D407, D408)
    ('a Num is cut toward zero (T981)', DATE, "double d = x.is_int ? 0.0 : floor(x.n);", "double d = x.is_int ? 0.0 : trunc(x.n);"),
    ('no last year', DATE, "x.i < DATE_FIRST || x.i > DATE_LAST", "x.i < DATE_FIRST"),
    ('no first year', DATE, "x.i < DATE_FIRST || x.i > DATE_LAST", "x.i > DATE_LAST"),
    ('a Num out of the years is taken', DATE, "!(d >= (double)DATE_FIRST && d <= (double)DATE_LAST)", "0"),
    ('localtime is gmtime', DATE, 'date_of(cx, v, "localtime", 1, &tm);\n    return date_string', 'date_of(cx, v, "localtime", 0, &tm);\n    return date_string'),
    ("localtime's list is gmtime's", DATE, 'date_of(cx, v, "localtime", 1, &tm);\n    date_list', 'date_of(cx, v, "localtime", 0, &tm);\n    date_list'),
    ('the day of the month has a zero before it', DATE, '"%.3s %.3s %2d %02d:%02d:%02d %d"', '"%.3s %.3s %02d %02d:%02d:%02d %d"'),
    ('the year is the C library\'s', DATE, "tm->tm_sec, tm->tm_year + 1900);", "tm->tm_sec, tm->tm_year);"),
    ('the list ends in 0 always', DATE, "tm->tm_wday, tm->tm_yday, tm->tm_isdst };", "tm->tm_wday, tm->tm_yday, 0 };"),
    ('what the zone\'s file left in errno is dropped (T988)', DATE, "        if (errno != 0) {\n            cx->perl_errno = errno;", "        if (0) {\n            cx->perl_errno = errno;"),
    ('a date is its string where a list is wanted', NAMES, "bare: 'rt_gmtime0', list: 'rt_list_add_gmtime', volatile: true", "bare: 'rt_gmtime0', volatile: true"),
    # ---- sleep, floor, ceil (D409, D410)
    ('sleep does not move the clock', DATE, "        cx->clock += (uint64_t)n;\n", ""),
    ('sleep below zero gives 0', DATE, 'if (x.is_int ? x.i < 0 : d < 0.0) rt_fault(cx, "sleep of a time below zero");', 'if (x.is_int ? x.i < 0 : d < 0.0) return rt_int(0);'),
    ('sleep alone is a statement that needs an argument', PARSE, "if (ends && head.text === 'sleep') refuse(", "if (false) refuse("),
    ('sleep is no statement', NAMES, "['sleep', { kind: 'unary', rt: 'rt_sleep', effect: true, volatile: true }]", "['sleep', { kind: 'unary', rt: 'rt_sleep', volatile: true }]"),
    ('floor is trunc', DATE, 'return whole_or_num(cx, floor(float_arg(cx, v, "floor")));', 'return whole_or_num(cx, trunc(float_arg(cx, v, "floor")));'),
    ('ceil is floor', DATE, 'return whole_or_num(cx, ceil(float_arg(cx, v, "ceil")));', 'return whole_or_num(cx, floor(float_arg(cx, v, "ceil")));'),
    ('a whole result is an Int up to 2^53 (T989)', DATE, "fabs(d) < 1e15) return rt_int", "fabs(d) < TWO_53) return rt_int"),
    ('a whole result is never an Int', DATE, "    if (d == trunc(d) && fabs(d) < 1e15) return rt_int((int64_t)d);\n", ""),
    ('times is a word like any other', NAMES, ", ['times', 'D411'],", ","),
]

argv = sys.argv[1:]
WORK = 'build/mut21c'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/7[12][0-9][0-9]-*.pl') + glob.glob('t/97[678]-*.pl')):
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

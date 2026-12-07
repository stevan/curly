#!/usr/bin/env python3
"""Break step 21d on purpose, one way at a time, in the runtime, and see
that a test goes red each time (D413; T990, T993 to T1000).

    python3 docs/briefs/step21d-mutations.py            # all of them
    python3 docs/briefs/step21d-mutations.py "unlink"   # those named so
    python3 docs/briefs/step21d-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken runtime is a copy of bin/,
compiler/src/ and runtime/ under build/mut21d/tree/. Each breakage is run
over the step's tests, t/7300 on, and the tests of files and directories
before it, until one fails.

Not here, because nothing a program can do shows it: the file of a
dropped handle written at the collection and not as the program ends (the
program may not read it back, which is the step), and a file remembered
twice.

A record of the step, and not part of make test: each breakage is a piece
of the text as it was then, and one that no longer matches stops the
run."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

DIR = 'runtime/dir.c'
FILE = 'runtime/file.c'

MUTATIONS = [
    ('a dropped handle\'s file is not remembered', FILE, "if (written && !file_dropped(cx, f->dev, f->ino)) {", "if (0) {"),
    ('an open of a dropped file is let by', FILE, "if (stat(name, &was) == 0 && file_dropped(cx, was.st_dev, was.st_ino)) {", "if (0) {"),
    ('a size of a dropped file is given', DIR, "if (size && file_dropped(cx, st->st_dev, st->st_ino)) {", "if (0) {"),
    ('-e of a dropped file is a fault too', DIR, "if (size && file_dropped(cx, st->st_dev, st->st_ino)) {", "if (file_dropped(cx, st->st_dev, st->st_ino)) {"),
    ('a handle for reading bars its file (Q2)', FILE, "int written = f->f != NULL && f->mode == FILE_WRITE;", "int written = f->f != NULL;"),
    ('a handle that was closed bars its file', FILE, "int written = f->f != NULL && f->mode == FILE_WRITE;", "int written = f->mode == FILE_WRITE || f->dev != 0;"),
    ('no collection before an open that finds the file open (D276)', FILE, "        // A handle nothing holds is closed by a collection.\n        rt_collect(cx);\n", ""),
    ('the one remembered is another', FILE, "for (rt_file *g = cx->dropped; g; g = g->next) if (g->dev == dev && g->ino == ino) return 1;", "for (rt_file *g = cx->dropped; g; g = g->next) if (g->dev == dev && g->ino != ino) return 1;"),
    # (Caught where the system gives a new file the number of the one
    # unlinked, as this machine's does; where it does not, by nothing.)
    ('a file unlinked is remembered still', DIR, "    if (st.st_nlink == 1) file_forgotten(cx, st.st_dev, st.st_ino);\n", ""),
    # (A file with another name left cannot be made by a program: `link` is
    # not in the language. The test of the one name is read, not run.)
    ('an unlink forgets every file', DIR, "    if (st.st_nlink == 1) file_forgotten(cx, st.st_dev, st.st_ino);\n", "    cx->dropped = NULL;\n"),
    ('a rename forgets the file renamed', DIR, "    if (had && !same) file_forgotten(cx, over.st_dev, over.st_ino);", "    if (stat(cx->read_buf + first, &from_st) == 0) file_forgotten(cx, from_st.st_dev, from_st.st_ino);"),
    ('the size\'s words for the open', FILE, 'rt_fault(cx, "open of a file whose handle was dropped without close: perl may not have written it yet");', 'rt_fault(cx, "the size of a file whose handle was dropped without close: perl may not have written it yet");'),
    # ---- step 21b's, which the tests of this step now hold (T700): a slot
    # nothing will read again is emptied before a collection
    ('a collection keeps the slots a frame says are dead (T700)', 'runtime/rt.c', "            memset(frame->slots + frame->live, 0, (frame->base - frame->live) * sizeof(rt_value));\n", ""),
]

argv = sys.argv[1:]
WORK = 'build/mut21d'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
# (Not t/7332, which has a module's directory, which this runner does not give.)
for src in sorted(p for p in glob.glob('t/73[0-9][0-9]-*.pl') + glob.glob('t/640[89]-*.pl') + glob.glob('t/66[0-9][0-9]-*.pl') + glob.glob('t/71[0-9][0-9]-*.pl') + glob.glob('t/820[0-3]-file-*.pl') if 'drop-module' not in p):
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

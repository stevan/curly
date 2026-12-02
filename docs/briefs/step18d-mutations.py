#!/usr/bin/env python3
"""Break step 18d on purpose, one way at a time, in the parser and the
resolver, and see that a test goes red each time (D350; T881 to T890).

    python3 docs/briefs/step18d-mutations.py            # all of them
    python3 docs/briefs/step18d-mutations.py "method"   # those named so
    python3 docs/briefs/step18d-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken compiler is a copy of bin/,
compiler/src/ and runtime/ under build/mut18d/tree/. Each breakage is run
over the step's tests, t/692* to t/695*, 18a's three of a `use` with a
list, and examples/test-module.pl, the refused ones first, until one
fails. The step did not touch the runtime, and one compiled runtime
serves every breakage.

A record of step 18d, and not part of make test: each breakage is a piece
of the text as it was then, and one that no longer matches stops the run."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

PARSE = 'compiler/src/parser.ts'
RESOLVE = 'compiler/src/resolver.ts'
MUTATIONS = [
    # ---- an import's meaning
    ('an import is not looked for: a bare name is its package\'s', PARSE, "        if (imported !== undefined) return imported.whole;\n", ""),
    ('in a class the bare name is left to the resolver before an import is looked for', PARSE, "        if (name.includes('::')) return name;\n        // An import", "        if (name.includes('::') || inClassNamed !== undefined) return name;\n        // An import"),
    ('an import is the using package\'s sub of the name', PARSE, "const whole_ = `${what.text}::${f.name}`;", "const whole_ = whole(f.name);"),
    ('only the first name of a list is imported', PARSE, "                for (const f of listed) {\n                    const was", "                for (const f of listed.slice(0, 1)) {\n                    const was"),
    ('a qw list gives its first word alone', PARSE, "if (t.kind === 'qw') { for (const w of t.words) found.push({ name: w, pos: t.pos }); return; }", "if (t.kind === 'qw') { for (const w of t.words.slice(0, 1)) found.push({ name: w, pos: t.pos }); return; }"),
    ('a list ends at its first comma', PARSE, "            one();\n            if (peek().kind !== ',') break;\n            next();\n", "            one();\n            if (peek().kind !== ',') break;\n            next();\n            break;\n"),
    # ---- the list's refusals
    ('one name from two modules is taken, the later one', PARSE, "if (was !== undefined && was.whole !== whole_) refuse(", "if (false) refuse("),
    ('a list that is not written out is no list', PARSE, "            refuse(`use ${mod} and ${show(t)}: the names of an import are written out, use ${mod} qw(a b); or", "            if (t.kind === 'array') return;\n            refuse(`use ${mod} and ${show(t)}: the names of an import are written out, use ${mod} qw(a b); or"),
    ('a version after the name is passed over', PARSE, "if (t.kind === 'version' || t.kind === 'num' || t.kind === 'int') refuse(`use ${mod} ${t.text}: a version", "if (t.kind === 'version' || t.kind === 'num' || t.kind === 'int') return;\n            if (false) refuse(`use ${mod} ${t.text}: a version"),
    ('a tag or a sigil in a list is taken', PARSE, "if (!/^[A-Za-z_][A-Za-z_0-9]*$/.test(f.name)) refuse(", "if (false) refuse("),
    ('a name not marked :export is imported', RESOLVE, "if (!named[found! - 1]!.exported) refuse(", "if (false) refuse("),
    ('a name its module has no sub for is passed over', RESOLVE, "            if (found === undefined) refuse(`use ${u.name} with ${f.name} in its list: package", "            if (found === undefined) continue;\n            if (false) refuse(`use ${u.name} with ${f.name} in its list: package"),
    # ---- a sub or a method with an import's name (T881)
    ('a sub of the file may have an import\'s name', PARSE, "            notImported('sub', named);\n", ""),
    ('a method or a class\'s sub may have an import\'s name', PARSE, "                notImported(how === 'classsub' ? 'sub' : 'method', word);\n", ""),
    # ---- :export
    (':export hard against a bracket is taken, the bracket the signature (T882)', PARSE, "if (peek().kind === '(' && touching(i - 1)) refuse(`:export hard against a bracket", "if (false) refuse(`:export hard against a bracket"),
    (':export in the main file is taken', PARSE, "if (module === undefined) refuse(`sub ${named.text} :export in the main file", "if (false) refuse(`sub ${named.text} :export in the main file"),
    (':export in a package block of a module is taken (T883)', PARSE, "if (pkg !== module || !filePkg) refuse(`sub ${named.text} :export in package", "if (false) refuse(`sub ${named.text} :export in package"),
    ('another attribute on a sub is taken for :export', PARSE, "if (attr.text !== 'export') refuse(", "if (false) refuse("),
    ('a blank after the colon is taken', PARSE, "if (attr.kind !== 'word' || !touching(i - 2)) return refuse(`an attribute is written hard against its colon, :export", "if (attr.kind !== 'word') return refuse(`an attribute is written hard against its colon, :export"),
    (':export marks nothing', PARSE, "...(exported ? { exported: true as const } : {}) };", "};"),
    (':export on a class\'s sub or a method is its own refusal no more', PARSE, "if (open.kind === ':' && tokens[i + 1]?.kind === 'word' && tokens[i + 1]!.text === 'export') refuse(`:export on a ${said}", "if (false) refuse(`:export on a ${said}"),
    (':export on a sub with no name is its own refusal no more', PARSE, "if (open.kind === ':' && tokens[i + 1]?.kind === 'word' && tokens[i + 1]!.text === 'export') refuse(':export on a sub with no name", "if (false) refuse(':export on a sub with no name"),
    # ---- what the review found
    ('a sub called _ in a package is taken (T888)', PARSE, "if (named.text === '_' && pkg !== 'main') refuse(", "if (false) refuse("),
    ('a module is looked for after its list is read', PARSE, "                locate?.(what.text, what.pos);\n                const listed = peek().kind === ';' ? [] : importList(what.text);\n                const after = next();\n", "                const listed = peek().kind === ';' ? [] : importList(what.text);\n                const after = next();\n                locate?.(what.text, what.pos);\n"),
]

argv = sys.argv[1:]
WORK = 'build/mut18d'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/69[2-5][0-9]-mod-*.pl') + glob.glob('t/673[0-2]-mod-*.pl') + ['examples/test-module.pl']):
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
            run = checks.run_capped([exe, *checks.words(hdr.get('args', ''))], checks.program_environment(hdr), checks.printf_b(hdr.get('stdin', '')), 60, cwd=d)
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


os.makedirs(WORK, exist_ok=True)
tree = f'{WORK}/tree'
driver = tree + '/bin/curlyc.ts'
rt = os.path.abspath(f'{WORK}/rt.o')
os.environ['CURLY_RT_OBJ'] = rt
if os.path.exists(rt):
    os.remove(rt)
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
    failed = golden(driver)
    if failed:
        print(f'{name}: caught ({", ".join(f[:4] if f[0].isdigit() else f for f in failed[:8])})', flush=True)
    else:
        print(f'{name}: 0   <-- NOT CAUGHT', flush=True)
        missed.append(name)
if os.path.exists(rt):
    os.remove(rt)
print(f'{len(missed)} not caught: {missed}')

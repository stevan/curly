#!/usr/bin/env python3
"""Break step 18a on purpose, one way at a time, in the loader, each pass of
the compiler and the runtime, and see that a test goes red each time
(D344, D345; T847 to T875).

    python3 docs/briefs/step18-mutations.py            # all of them
    python3 docs/briefs/step18-mutations.py "cycle"    # those named so
    python3 docs/briefs/step18-mutations.py --match    # only see that each piece of text is there

Nothing in the tree is written: a broken compiler or runtime is a copy of
bin/, compiler/src/ and runtime/ under build/mut18/tree/. Each breakage is
run over the loader's unit tests and every test of step 18a, t/67*-mod-*.pl
and t/68*-mod-*.pl, the refused ones too, each
with its `# inc:` directories and in a directory of its own (D282), until
one fails.

A record of step 18a, and not part of make test: each breakage is a piece
of the text as it was then, and one that no longer matches stops the run."""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 't')
import checks

LOAD = 'compiler/src/load.ts'
PARSE = 'compiler/src/parser.ts'
CHECK = 'compiler/src/checker.ts'
RESOLVE = 'compiler/src/resolver.ts'
GEN = 'compiler/src/codegen.ts'
DRIVER = 'bin/curlyc.ts'
UNWIND = 'runtime/unwind.c'
RTH = 'runtime/rt.h'
MUTATIONS = [
    # ---- the loader
    ('a module runs before what it uses', LOAD, "            visit(mod);\n            loading.pop();\n            chain.pop();\n            order.push(mod);", "            order.push(mod);\n            visit(mod);\n            loading.pop();\n            chain.pop();"),
    ('the last -I directory wins', LOAD, "    for (const dir of incs) {\n        // perl runs NAME.pmc", "    for (const dir of [...incs].reverse()) {\n        // perl runs NAME.pmc"),
    ('a .pmc is passed over', LOAD, "if (fs.kind(`${dir}/${rel}c`) !== undefined) refuse(", "if (false) refuse("),
    ('a cycle is taken', LOAD, "if (loading.includes(u.name)) refuse(", "if (false) refuse("),
    ('Warned is a module', LOAD, "if (name === 'Warned') refuse(", "if (false) refuse("),
    ('a package line of another name', LOAD, "if (s.kind === 'package' && !s.block && s.name !== mod.name) refuse(", "if (false) refuse("),
    ('a module\'s sub with no package', LOAD, "if (s.kind === 'sub' && !s.name.includes('::')) refuse(", "if (false) refuse("),
    ('use open in some files', LOAD, "            if (open === undefined) refuse(", "            if (false) refuse("),
    ('use open below a use', LOAD, "if (first !== undefined && f.body.indexOf(first) < f.body.indexOf(open!)) refuse(", "if (false) refuse("),
    ('a package twice', LOAD, "            if (packages.has(s.name)) refuse(", "            if (false) refuse("),
    ('the tail names the use, not its semicolon', LOAD, "chain: [...chain, u.semi] };", "chain: [...chain, u.named] };"),
    ('the tail is the innermost use alone', LOAD, "chain: [...chain, u.semi] };", "chain: [u.semi] };"),
    ('a module seen again is not one the file uses', LOAD, "                if (!file.uses.includes(seen.id)) file.uses.push(seen.id);\n", ""),
    ('a file is named by its module\'s name', LOAD, "        if (fs.kind(`${dir}/${rel}`) === 'file') return `${dir}/${rel}`;", "        if (fs.kind(`${dir}/${rel}`) === 'file') return rel;"),
    ('-I ./lib is taken', LOAD, "dir.startsWith('./') || ", ""),
    ('-I lib/ is taken', LOAD, " || dir.endsWith('/')", ""),
    ('-I of no directory is passed over', LOAD, "    if (fs.kind(dir) !== 'dir') return `-I ${dir}: not a directory`;", "    if (fs.kind(dir) !== 'dir') return undefined;"),
    ('a version\'s directory is not looked for', LOAD, "/^5\\.\\d+(\\.\\d+)?$/.test(e) || ", ""),
    ('a machine\'s directory is not looked for', LOAD, " || /^(x86_64|aarch64|arm64|amd64|i[3-6]86|darwin|MSWin32|cygwin)([-.].*)?$/.test(e))", ")"),
    ('a preamble file is found by its case', LOAD, "e.toLowerCase() === part.toLowerCase()", "e === part"),
    ('a preamble file under -I is taken', LOAD, "        if (found) return `-I ${dir}: it holds ${at}", "        if (false) return `-I ${dir}: it holds ${at}"),
    ('a preamble file\'s .pmc under -I is taken', LOAD, "    for (const path of PREAMBLE_FILES.flatMap(p => [p, p + 'c'])) {", "    for (const path of PREAMBLE_FILES) {"),
    ('a thousand uses deep', LOAD, "            if (chain.length >= 999) refuse(", "            if (false) refuse("),
    ('a package\'s sub named as a class', RESOLVE, "            if (!s.name.includes('::') || !(classOf.has(last) || roleOf.has(last))) continue;", "            if (true) continue;"),
    ('what the preamble tries and does not find', 'compiler/src/names.ts', "    'Encode/ConfigLocal.pm', 'Log/Agent.pm', 'Errno.pm', 'Config.pm', 'File/Glob.pm',\n", ""),
    # ---- the parser
    ('a sub has its plain name in a package', PARSE, "    const whole = (name: string): string => (pkg === 'main' ? name : `${pkg}::${name}`);", "    const whole = (name: string): string => name;"),
    ('main::f in a module', PARSE, "            if (module !== undefined) refuse(`${name}: a module does not name", "            if (false) refuse(`${name}: a module does not name"),
    ('main::f under a package line', PARSE, "            if (filePkg) refuse(`${name}: this file's subs are", "            if (false) refuse(`${name}: this file's subs are"),
    ('a bare call in a class is the package\'s', PARSE, "        if (name.includes('::') || inClassNamed !== undefined) return name;", "        if (name.includes('::')) return name;"),
    ('__PACKAGE__ in a class is the file\'s', PARSE, "                const value = inClassNamed ?? pkg;", "                const value = pkg;"),
    ('__PACKAGE__-> is read on', PARSE, "                if (peek().kind === 'op' && peek().text.startsWith('->')) refuse(`__PACKAGE__->...", "                if (false) refuse(`__PACKAGE__->..."),
    ('__PACKAGE__ in a module with no package line', PARSE, "                if (module !== undefined && !filePkg && pkg === 'main' && inClassNamed === undefined) refuse(", "                if (false) refuse("),
    ('use in a block', PARSE, "                if (depth > 0) refuse(`use ${what.text} in a block", "                if (false) refuse(`use ${what.text} in a block"),
    ('use with a list', PARSE, "                if (after.kind !== ';') refuse(`use ${what.text} and ${show(after)}", "                if (false) refuse(`use ${what.text} and ${show(after)}"),
    ('package main', PARSE, "            if (named.text === 'main') refuse(", "            if (false) refuse("),
    ('a package of any name', PARSE, "            if (parts.some(p => !/^[A-Z]/.test(p))) refuse(`package ${named.text}", "            if (false) refuse(`package ${named.text}"),
    ('a package perl holds', PARSE, "            if (HELD_PACKAGES.has(parts[0]!)) refuse(`package ${named.text}", "            if (false) refuse(`package ${named.text}"),
    ('a second package line', PARSE, "                if (filePkg || pkg !== 'main') refuse(`a second package line", "                if (false) refuse(`a second package line"),
    ('a package block ends the file\'s package', PARSE, "            next();\n            pkg = outer;\n", "            next();\n            pkg = 'main';\n"),
    ('a package block holds anything', PARSE, "                if (!(t.kind === 'word' && t.text === 'sub' && tokens[i + 1]!.kind === 'word')) refuse(", "                if (false) refuse("),
    ('a module\'s last 1; is a statement', PARSE, "if (module !== undefined && t.kind === 'int' && t.text === '1' && semi?.kind === ';' && end?.kind === 'eof') { i += 2; break; }", ""),
    ('any file\'s last 1; is skipped', PARSE, "if (module !== undefined && t.kind === 'int' && t.text === '1'", "if (t.kind === 'int' && t.text === '1'"),
    ('a module\'s last number is skipped', PARSE, "t.kind === 'int' && t.text === '1' && semi?.kind", "t.kind === 'int' && semi?.kind"),
    # ---- the checker
    ('use below a statement', CHECK, "    case 'usemod': return refuse(", "    case 'usemod': return; refuse("),
    ('a package line below a statement', CHECK, "        if (s.block) return;\n        return refuse(", "        if (s.block) return;\n        return; refuse("),
    ('the files are read as one', CHECK, "    const files = program.files ?? [{", "    const files = [{"),
    # ---- the resolver
    ('a file names anything', RESOLVE, "    const sees = (from: Pos, declared: Pos): boolean => fileAt(from) === fileAt(declared) || ", "    const sees = (from: Pos, declared: Pos): boolean => true || "),
    ('a file names what the main file uses', RESOLVE, "program.files[fileAt(from)]!.uses.includes(fileAt(declared));", "program.files[0]!.uses.includes(fileAt(declared));"),
    ('one scope for every file', RESOLVE, "        if (!fileScopes.has(file)) fileScopes.set(file, new Map());\n        return fileScopes.get(file)!;", "        if (!fileScopes.has(0)) fileScopes.set(0, new Map());\n        return fileScopes.get(0)!;"),
    ('a role\'s method reads the class\'s file', RESOLVE, "            // another file, T864.)\n            fileScope = scopeFor(fileAt(s.pos));\n", "            // another file, T864.)\n"),
    ('a role\'s default reads the class\'s file', RESOLVE, "            scopes[0] = scopeFor(fileAt(b.pos));\n", ""),
    ('an @ARGV for each file', RESOLVE, "        if (made !== undefined) { fileScope.set(k, made[0]); return; }\n", ""),
    ('a class and a package of one name', RESOLVE, "            if (packages.has(c.name)) refuse(", "            if (false) refuse("),
    ('no variable of a module is let go', RESOLVE, "[f, ids.filter(id => !heldBySub.has(id))]", "[f, []]"),
    ('every variable of a module is let go', RESOLVE, "[f, ids.filter(id => !heldBySub.has(id))]", "[f, ids]"),
    ('a call in a class is not looked at', RESOLVE, "            if (inClass >= 0 && bare === e.name && !bare.includes('::')) {", "            if (false) {"),
    ('a sub is not looked for in the file\'s uses', RESOLVE, "            if (!sees(e.pos, subs[found - 1]!.pos)) return unseen(`${e.name}(...)`", "            if (false) return unseen(`${e.name}(...)`"),
    ('a \\& is not looked for in the file\'s uses', RESOLVE, "            if (!sees(e.pos, subs[found - 1]!.pos)) return unseen(`\\\\&${e.name}`", "            if (false) return unseen(`\\\\&${e.name}`"),
    ('new is not looked for in the file\'s uses', RESOLVE, "            if (!sees(e.pos, classes[c]!.decl.pos)) return unseen(`${e.cls}->new`", "            if (false) return unseen(`${e.cls}->new`"),
    (':isa is not looked for in the file\'s uses', RESOLVE, "                if (!sees(c.isa.pos, classes[found!]!.decl.pos)) unseen(", "                if (false) unseen("),
    (':does is not looked for in the file\'s uses', RESOLVE, "                if (r !== undefined && !sees(a.pos, classes[r]!.decl.pos)) unseen(", "                if (false) unseen("),
    ('isa is not looked for in the file\'s uses', RESOLVE, "            if (!sees(e.pos, classes[c]!.decl.pos)) return unseen(`${op} ${e.cls}`", "            if (false) return unseen(`${op} ${e.cls}`"),
    ('a role\'s moved fields and its file\'s variable', RESOLVE, "        if (here === undefined || alone === undefined || here.index === alone.index) continue;", "        if (true) continue;"),
    ('a role\'s fields that did not move are refused', RESOLVE, "        if (here === undefined || alone === undefined || here.index === alone.index) continue;", "        if (here === undefined || alone === undefined) continue;"),
    # ---- the code generator
    ('a line has no file', GEN, "const lineAt = (p: Pos): number => (p.file ?? 0) * 4294967296 + p.line;", "const lineAt = (p: Pos): number => p.line;"),
    ('the files run in the order found', GEN, ".sort((x, y) => x.f.from - y.f.from)", ""),
    ('the main file runs under the last module\'s uses', GEN, "            if (k === 0) return ['rt_uses(cx, NULL, 0);', ...own];", "            if (k === 0) return own;"),
    ('a module runs under no use', GEN, "            return [`rt_uses(cx, uses_${k}, ${f.chain.length});`, ...own,", "            return [`rt_uses(cx, uses_${k}, 0);`, ...own,"),
    # ---- the runtime
    ('the tail is outermost first', UNWIND, "        for (int64_t k = cx->use_count - 1; k >= 0; k--) {", "        for (int64_t k = 0; k < cx->use_count; k++) {"),
    ('the tail does not name STDIN', UNWIND, "            if (cx->last_read == 1 && cx->stdin_lines != 0) snprintf(read, sizeof read", "            if (0) snprintf(read, sizeof read"),
    ('the tail is written with a file\'s handle alive', UNWIND, "        if (cx->use_count > 0 && cx->last_read >= 2 && file_lines(cx) != 0) {", "        if (0) {"),
    ('a line\'s file is the main file', RTH, "#define RT_FILE_OF(cx, at) ((cx)->paths != NULL ? (cx)->paths[(uint64_t)(at) >> 32] : (cx)->file)", "#define RT_FILE_OF(cx, at) ((cx)->file)"),
    ('a line keeps its file\'s number', RTH, "#define RT_LINE_OF(at) ((int64_t)((uint64_t)(at) & 0xffffffffu))", "#define RT_LINE_OF(at) ((int64_t)(at))"),
]

argv = sys.argv[1:]
WORK = 'build/mut18'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

tests = []
for src in sorted(glob.glob('t/6[78][0-9][0-9]-mod-*.pl')):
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


def unit(tree):
    """The loader's own tests, against the copy's loader."""
    test = f'{tree}/compiler/tests/load.test.ts'
    os.makedirs(os.path.dirname(test), exist_ok=True)
    shutil.copyfile('compiler/tests/load.test.ts', test)
    return [] if subprocess.run(['node', '--test', test], capture_output=True).returncode == 0 else ['unit']


def golden(driver, whole=False):
    """The tests that fail: the first few found, unless `whole`."""
    failed = unit(os.path.dirname(os.path.dirname(driver)))
    if failed and not whole:
        return failed
    with ThreadPoolExecutor(int(os.environ.get('JOBS', '4'))) as pool:
        for k in range(0, len(tests), 24):
            batch = tests[k:k + 24]
            failed += [os.path.basename(t[0])[:4] for t, ok in zip(batch, pool.map(lambda t: passes(t, driver), batch)) if not ok]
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
    if os.path.exists(rt):
        os.remove(rt)
    failed = golden(driver)
    if failed:
        print(f'{name}: caught ({", ".join(failed[:8])})', flush=True)
    else:
        print(f'{name}: 0   <-- NOT CAUGHT', flush=True)
        missed.append(name)
if os.path.exists(rt):
    os.remove(rt)
print(f'{len(missed)} not caught: {missed}')

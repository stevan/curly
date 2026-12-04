#!/usr/bin/env python3
"""Break step 25a on purpose, one way at a time, in the parser, the type
pass, the generator and the runtime, and see that a test goes red each
time (D365 to D372; T941 to T955).

    python3 docs/briefs/step25a-mutations.py            # all of them
    python3 docs/briefs/step25a-mutations.py "returns"  # those named so
    python3 docs/briefs/step25a-mutations.py --match    # only see that each piece of text is there
    python3 docs/briefs/step25a-mutations.py --oracle   # the oracle's own checks of the erasure, broken

Nothing in the tree is written: a broken compiler is a copy of bin/,
compiler/src/ and runtime/ under build/mut25a/tree/. Each breakage is run
over the step's tests, t/9200 to t/9349, the refused ones first, until one
fails, with the knobs every test has (t/knobs.sh): CURLY_TYPE_CHECK_ALL
among them, which is what catches a result's type that says more than the
runtime does, the test the checker called proven failing as the
compiler's.

`--oracle` breaks what t/checks.py holds an annotated test's erasure by
(D371): the erasure handed to it is doctored, and each of its checks must
say so.

A record of step 25a, and not part of make test: each breakage is a piece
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
TYPES = 'compiler/src/types.ts'
NAMES = 'compiler/src/names.ts'
GEN = 'compiler/src/codegen.ts'
RT = 'runtime/type.c'

MUTATIONS = [
    # ---- the parser: where a type stands
    ('a my forgets its type', PARSE, "            return { kind: 'my', name: own(v), pos: t.pos, ...(type ? { type } : {}) };", "            return { kind: 'my', name: own(v), pos: t.pos };"),
    ('a parameter forgets its type', PARSE, "{ my: { kind: 'my', name: own(v), pos: v.pos, ...(type ? { type } : {}) }, pos: v.pos };", "{ my: { kind: 'my', name: own(v), pos: v.pos }, pos: v.pos };"),
    ('a field forgets its type', PARSE, "{ kind: 'my' as const, name: v.name, pos: v.pos, ...(type ? { type } : {}) }", "{ kind: 'my' as const, name: v.name, pos: v.pos }"),
    ('a loop variable forgets its type', PARSE, "var: { kind: 'my', name: own(v), pos: open.pos, ...(type ? { type } : {}) }, items, body, pos: head.pos", "var: { kind: 'my', name: own(v), pos: open.pos }, items, body, pos: head.pos"),
    ('a named sub forgets its returns', PARSE, "...(exported ? { exported: true as const } : {}), ...(returns ? { returns } : {}) };", "...(exported ? { exported: true as const } : {}) };"),
    ('a method forgets its returns', PARSE, "method: bare && how !== 'classsub' ? { cls, how, bare } : { cls, how }, ...(returns ? { returns } : {}) };", "method: bare && how !== 'classsub' ? { cls, how, bare } : { cls, how } };"),
    ('a sub with no name forgets its returns', PARSE, "anon: true, ...(returns ? { returns } : {}) }, pos: t.pos };", "anon: true }, pos: t.pos };"),
    ('a class may be named for a type (T946)', PARSE, "        if (TYPE_NAMES.has(cls)) refuse(", "        if (false) refuse("),
    ('a package may be named for a type (T946)', PARSE, "            if (TYPE_NAMES.has(named.text)) refuse(", "            if (false) refuse("),
    ('a type may be over lines (T944)', PARSE, "if (open.pos.line !== name.pos.line || close.pos.line !== name.pos.line) refuse(", "if (false) refuse("),
    ("perl's list form is taken (T945)", PARSE, "        if (v.kind === '(') refuse(`${said} ${type.name} (...)", "        if (false) refuse(`${said} ${type.name} (...)"),
    ('a type before a slurpy array with no name', PARSE, "                if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);\n                params.push(v.name === '' ? { slurpy: true, pos: v.pos }", "                params.push(v.name === '' ? { slurpy: true, pos: v.pos }"),
    ('a type before a slurpy hash with no name', PARSE, "                if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);\n                params.push(v.name === '' ? { slurpy: true, hash: true, pos: v.pos }", "                params.push(v.name === '' ? { slurpy: true, hash: true, pos: v.pos }"),
    ('a type before a parameter with no name', PARSE, "            if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);\n            let param: Param", "            let param: Param"),
    # ---- the type pass: the names
    ('Maybe[Maybe[T]] is taken', TYPES, "            if (inner) return refuse('Maybe[Maybe[...]]", "            if (false) return refuse('Maybe[Maybe[...]]"),
    ('Maybe[Any] is taken', TYPES, "            if (a.arg.name === 'Any') return refuse(", "            if (false) return refuse("),
    # ---- the lattice (D366)
    ('a Str is an Int', TYPES, "return (s.k === 'int' && (t.k === 'num' || t.k === 'str')) || (s.k === 'num' && t.k === 'str');", "return (s.k === 'int' && (t.k === 'num' || t.k === 'str')) || (s.k === 'num' && t.k === 'str') || (s.k === 'str' && t.k === 'int');"),
    ('a Bool is under Str', TYPES, "        if (s.k === t.k) return true;", "        if (s.k === t.k || (s.k === 'bool' && t.k === 'str')) return true;"),
    ('a parent is its child', TYPES, "                for (let c = s.cls; c >= 0; c = names.classes[c]!.parent) if (c === t.cls) return true;\n                return false;", "                return true;"),
    ('every class does every role', TYPES, "                if (t.role) return doesRole(s.cls, t.cls);", "                if (t.role) return true;"),
    ('undef is in every type', TYPES, "        if (t.k === 'maybe') return s.k === 'undef' || sub(s.k === 'maybe' ? s.of : s, t.of);", "        if (s.k === 'undef') return true;\n        if (t.k === 'maybe') return sub(s.k === 'maybe' ? s.of : s, t.of);"),
    ('a Maybe[T] is a T', TYPES, "        if (s.k === 'maybe' || s.k === 'any') return false;", "        if (s.k === 'maybe') return sub(s.of, t);\n        if (s.k === 'any') return false;"),
    # ---- the three judgements (D368)
    ('an Any is trusted', TYPES, "        if (s.k === 'any') return false;\n        const into", "        if (s.k === 'any') return true;\n        const into"),
    ('a Num into an Int is refused', TYPES, "        if (s.k === 'num' && into.k === 'int') return false;", ""),
    ('a Num into an Int is trusted (T947)', TYPES, "        if (s.k === 'num' && into.k === 'int') return false;", "        if (s.k === 'num' && into.k === 'int') return true;"),
    # ---- where the my has run (T942)
    ('a typed variable of the file is trusted in a named sub (T942)', TYPES, "        if (names.fieldOf.has(id) || ctx.root === undefined) return true;", "        return true;"),
    # ---- every way a variable is written
    ('a my with nothing assigned', TYPES, "            if (t !== undefined && !sub(atom('undef'), t.type)) {\n                refuse(`my ${show(t.type)}", "            if (false) {\n                refuse(`my ${show(t.type)}"),
    ('OP= is checked as = (T950)', TYPES, "            const made = op === undefined ? given : row(RESULTS.get(`infix ${op}`), [t.type, given]);", "            const made = given;"),
    ('an assignment is not tested', TYPES, "            mark(e, target, testOf(t.type, what, op === undefined ? reaches(e.value, made, t.type, what, e.pos) : judge(made, t.type, what, e.pos)));\n            return t.type;", "            if (op === undefined) reaches(e.value, made, t.type, what, e.pos); else judge(made, t.type, what, e.pos);\n            return t.type;"),
    ('++ is not checked (T949)', TYPES, "            mark(e, e.target, testOf(t.type, what, judge(made, t.type, what, e.pos)));\n            return ANY;", "            return ANY;"),
    ('a list assignment is not tested (T943)', TYPES, "                mark(e, target, testOf(t.type, what, item === undefined ? false : judge(item, t.type, what, (items![k] ?? e).pos)));", "                if (item !== undefined) judge(item, t.type, what, (items![k] ?? e).pos);"),
    ('a list assignment is trusted (T943)', TYPES, "testOf(t.type, what, item === undefined ? false : judge(", "testOf(t.type, what, item === undefined ? true : judge("),
    ('a loop variable is not tested (T943)', TYPES, "            if (t !== undefined) decls.set(s.var, testOf(t.type, sigil(t.id), false));", ""),
    ('a parameter is not tested (T952)', TYPES, "            decls.set(p.my!, testOf(t.type, `the parameter ${sigil(t.id)} of ${said}`, false));", ""),
    ("a parameter's default is not held", TYPES, "            if (given !== undefined) judge(given, t.type, `the parameter ${sigil(t.id)} of ${said}`, p.default!.pos);", ""),
    ('a field is not tested (T952)', TYPES, "                decls.set(m.var, testOf(t.type, what, false));", ""),
    ('a field with no default and no :param', TYPES, "                else if (m.param === undefined && !sub(atom('undef'), t.type)) refuse(", "                else if (false) refuse("),
    ("a field's default is not held", TYPES, "                if (given !== undefined) judge(given, t.type, what, m.default!.pos);\n                else if", "                if (given !== undefined) { }\n                else if"),
    ('s/// of an Int (T955)', TYPES, "        if (!sub(atom('str'), t.type)) refuse(`${said} of ${what}", "        if (false) refuse(`${said} of ${what}"),
    ('a reference to a typed variable (D370)', TYPES, "            if (t !== undefined) refuse(`\\\\${sigil(t.id)}, which is", "            if (false) refuse(`\\\\${sigil(t.id)}, which is"),
    # ---- returns (T943, T951)
    ('return; in a sub with returns (T951)', TYPES, "                if (ctx.returns !== undefined) refuse(`return; in ${said}", "                if (false) refuse(`return; in ${said}"),
    ('a list returned (T951)', TYPES, "        if (b.kind === 'list' || b.kind === 'array' || b.kind === 'slice' || (b.kind === 'deref' && !b.last)) {", "        if (false) {"),
    ('a return is not held to the type', TYPES, "        reaches(e, s, ctx.returns!, `what ${said} returns`, e.pos);", ""),
    ('a last expression is no return (T951)', TYPES, "        if (last?.kind === 'do' && last.novalue !== true) returned(last.expr, typeOfDone.get(last.expr)!, ctx, said);", ""),
    ('what a sub returns is not tested', TYPES, "        returns.set(s, testOf(ret, said, false));", ""),
    ("a call's type is not its sub's returns", TYPES, "            return called.returns === undefined ? ANY : resolveType(called.returns);", "            return ANY;"),
    ("a call's arguments are not held where it is written (D373)", TYPES, "                if (t !== undefined) reaches(e.args[k]!, args[k]!, t.type, `the parameter ${sigil(t.id)} of ${called.name}`, e.args[k]!.pos);", ""),
    ('an argument after a list is held by its place (T952)', TYPES, "k < called.params.length && oneValue(e.args[k]!); k++) {", "k < called.params.length; k++) {"),
    # ---- the rows (T947, T948, T953): each says more than the runtime does
    ('int gives an Int (T947)', NAMES, "['int', 'Num'], ['abs', 'Num']", "['int', 'Int'], ['abs', 'Num']"),
    ('/ gives an Int', NAMES, "['infix /', 'Num'], ['infix **', 'Num']", "['infix /', 'Int'], ['infix **', 'Num']"),
    ('** gives an Int (T953)', NAMES, "['infix /', 'Num'], ['infix **', 'Num']", "['infix /', 'Num'], ['infix **', 'Int']"),
    ('+ gives an Int always', TYPES, "        case 'arith': return args.every(numeric) ? atom('int') : atom('num');", "        case 'arith': return atom('int');"),
    ('length gives an Int always (T948)', TYPES, "        case 'length': return args[0] !== undefined && args[0].k !== 'any' && args[0].k !== 'maybe' && args[0].k !== 'undef' ? atom('int') : maybe(atom('int'));", "        case 'length': return atom('int');"),
    ('&& gives its left side (T953)', NAMES, "['infix &&', 'either']", "['infix &&', 'same']"),
    ('// gives its left side less undef (T953)', TYPES, "        case 'orelse': return join(defined(args[0]!), args[1]!);", "        case 'orelse': return defined(args[0]!);"),
    ('a line read is a Str (T953)', TYPES, "        case 'readline': if (e.handle !== undefined) typeOf(e.handle, ctx); return maybe(atom('str'));", "        case 'readline': if (e.handle !== undefined) typeOf(e.handle, ctx); return atom('str');"),
    ('s/// gives an Int (T955)', TYPES, "            return e.copy ? join(atom('str'), subject) : ANY;", "            return e.copy ? join(atom('str'), subject) : atom('int');"),
    ('chop leaves what it was given (T949)', NAMES, "['chomp', 'same'], ['chop', 'Str']", "['chomp', 'same'], ['chop', 'same']"),
    # ---- the generator
    ('the tests after an expression are not made', GEN, "    for (const { node, test } of after) b.lines.push(typeTest(b.names, b.fn, variable(b, node), test));\n    tested.add(e);", "    tested.add(e);"),
    ("a parameter's test is not made", GEN, "            lines.push('cx->line = line_in;', typeTest(names, fn, declValue(names, p.my!), test));", ""),
    ("a parameter's fault names a default's line", GEN, "            lines.push('cx->line = line_in;', typeTest(names, fn, declValue(names, p.my!), test));", "            lines.push(typeTest(names, fn, declValue(names, p.my!), test));"),
    ("a loop variable's test is not made", GEN, "            loop.push(`    cx->line = ${lineAt(s.pos)};`, `    ${typeTest(out.names, out.fn, inCell(out.names, out.names.of.get(s.var)!) ? `RT_CELL(${x})` : x, test)}`);", ""),
    ("a field's test is not made", GEN, "                lines.push('{', `    cx->line = ${line};`, `    ${typeTest(names, fn, place, test)}`, '}');", ""),
    ('what a sub returns is not tested, in the C', GEN, "    return [`    rt_type_returned(cx, want, r, ${typeArgs(names, fn, t)}, ${cString(t.shown)}, ${cString(t.what)});`];", "    return [];"),
    ('a store through an undef typed variable is not tested (T956)', GEN, "            if (typed !== undefined) b.lines.push(typeTest(b.names, b.fn, variable(b, base), typed));", ""),
    ('a role is asked as a class is', GEN, "    return `${mask}, ${cls}, ${t.cls === undefined ? 0 : t.role ? 2 : 1}${ref}`;", "    return `${mask}, ${cls}, ${t.cls === undefined ? 0 : 1}${ref}`;"),
    ('every test is called proven', GEN, "${cString(t.shown)}, ${cString(t.what)}, ${t.proven ? 1 : 0});`;", "${cString(t.shown)}, ${cString(t.what)}, 1);`;"),
    # ---- the runtime
    ('every tag is in every type', RT, "    if (v.tag < 32 && ((mask >> v.tag) & 1)) return 1;", "    return 1;"),
    ('a class is never asked', RT, "    if (how == 0 || (v.tag != RT_TAG_OBJ && !repr_instance(v))) return 0;", "    return 0;"),
    ('does is asked as isa', RT, "    rt_value is = how == 1 ? rt_isa(cx, v, cls) : rt_does(cx, v, cls);", "    rt_value is = rt_isa(cx, v, cls);"),
    ('a sub with returns may give two (T943)', RT, "    if (r.tag == RT_TAG_ABSENT || (r.tag == RT_TAG_ARRAY && rt_list_length(cx, r) != 1)) {", "    if (r.tag == RT_TAG_ABSENT || (r.tag == RT_TAG_ARRAY && rt_list_length(cx, r) == 0)) {"),
    ('a sub with returns may give none (T951)', RT, "    if (r.tag == RT_TAG_ABSENT || (r.tag == RT_TAG_ARRAY && rt_list_length(cx, r) != 1)) {", "    if (r.tag == RT_TAG_ARRAY && rt_list_length(cx, r) > 1) {"),
    ('what a sub gives back is not looked at', RT, "    rt_value v = r.tag == RT_TAG_ARRAY ? rt_list_item(cx, r, 0) : r;\n    if (type_holds(cx, v, mask, cls, how)) return;", "    rt_value v = r.tag == RT_TAG_ARRAY ? rt_list_item(cx, r, 0) : r;\n    if (1) return;"),
    ('a failed test says nothing', RT, "    snprintf(both, sizeof both, \"type: %.200s is %.200s, and was given %s\", what, shown, given);\n    rt_fault(cx, both);", "    return;"),
]

argv = sys.argv[1:]
WORK = 'build/mut25a'
only = argv
if only == ['--match']:
    for name, path, old, new in MUTATIONS:
        n = open(path).read().count(old)
        if n != 1:
            print(n, name)
    print(len(MUTATIONS), 'pieces of text looked for')
    sys.exit(0)

if only == ['--oracle']:
    # The oracle's own checks of an erasure (D371), each handed one that is
    # wrong in the way it is there to catch.
    os.chdir(checks.ROOT)
    os.makedirs('build/oracle', exist_ok=True)
    os.environ['CURLY_RT_OBJ'] = os.path.abspath('build/oracle/rt-mut25a.o')
    src = 't/9203-types-signature.pl'
    hdr = checks.headers(src)
    good = checks.erased(src)
    assert good is not None and checks.erasure_problem(src) is None and checks.erasure_agrees(src, hdr, 10) is None
    key = os.path.abspath(src)
    text = good.decode()
    cases = [
        ('a letter of the program blanked with a type', text.replace('sub add(', 'sub ad (', 1), 'erasure', 'which is no type'),
        ('a newline blanked', text.replace('\n', ' ', 3), 'erasure', 'not blanks'),
        ('a type left in', open(src).read().replace('returns Int', '           ', 1), 'erasure', None),
        ('a character more', text.replace('say add(1, 2);', 'say add(1, 2); ', 1), 'erasure', 'characters long'),
        ('a blank changed for a letter', text.replace('sub add(    $aa', 'sub add(x   $aa', 1), 'erasure', 'not blanks'),
        ('the erasure prints something else', text.replace('return $aa + $bb;', 'return $aa - $bb;', 1), 'agrees', 'differ'),
    ]
    missed = []
    for name, doctored, which, said in cases:
        assert doctored != text, name
        checks.ERASED[key] = doctored.encode()
        got = checks.erasure_problem(src) if which == 'erasure' else checks.erasure_agrees(src, hdr, 10)
        # (A type left in is the file itself where the rest is erased: the
        # file check passes it, and perl does not compile it.)
        if name == 'a type left in' and got is None:
            got = checks.perl_compiles(src, hdr, 10, silent=True)
        caught = got is not None and (said is None or said in got)
        print(f'{name}: {"caught" if caught else "0   <-- NOT CAUGHT"} ({(got or "")[:110]})')
        if not caught:
            missed.append(name)
    checks.ERASED[key] = good
    # And the tree's check (the fourth): a file the parser calls annotated
    # that this reading does not.
    kept = checks.TYPED
    checks.TYPED = checks.re.compile(r'\breturns\s+[A-Z]')
    got = checks.check_erasure()
    checks.TYPED = kept
    print(f'the parser and t/checks.py disagree: {"caught" if got else "0   <-- NOT CAUGHT"} ({len(got)} files)')
    if not got:
        missed.append('disagree')
    if os.path.exists(os.environ['CURLY_RT_OBJ']):
        os.remove(os.environ['CURLY_RT_OBJ'])
    print(f'{len(missed)} not caught: {missed}')
    sys.exit(1 if missed else 0)

tests = []
for src in sorted(glob.glob('t/9[23][0-9][0-9]-types-*.pl')):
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

#!/usr/bin/env python3
"""The fuzzer broken on purpose (README.md here): fourteen breakages of the
compiler and the runtime, each applied in turn, the fuzzer run from one
seed until it finds a WRONG (or a CRASH), and the file put back.

    python3 docs/briefs/fuzz/breakages.py [FIRST [LIMIT [N,N,...]]]

For each breakage it prints how many programs the fuzzer took to see it.
A breakage it does not see in LIMIT programs is a hole in the generator.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))

BREAKAGES = [
    ('operand order: the right operand of an arithmetic operator worked out before the left',
     'compiler/src/codegen.ts', [
         ("""        const left = genExpr(e.left, b);
        // `&&`, `||`, `//`: the value is the left operand, unless the test""",
          """        const right0 = op?.when === undefined ? genExpr(e.right, b) : undefined;
        const left = genExpr(e.left, b);
        // `&&`, `||`, `//`: the value is the left operand, unless the test"""),
         ("""        const right = genExpr(e.right, b);
        if (op?.rt === undefined)""", """        const right = right0!;
        if (op?.rt === undefined)""")]),
    ('a slice off by one: the last index of a slice of an array dropped',
     'runtime/rt.c', [
         ("""    for (uint64_t n = 0; n < ix->count; n++) {
        int64_t at = place(a->count, whole_of(cx, ix->items[n]));""",
          """    for (uint64_t n = 0; n + 1 < ix->count; n++) {
        int64_t at = place(a->count, whole_of(cx, ix->items[n]));""")]),
    ('a late read made early: a variable copied where it is written, not read when its operator runs (D14)',
     'compiler/src/codegen.ts', [
         ("""    case 'var': return { c: variable(b, e), place: true };""",
          """    case 'var': return temp(b, variable(b, e));""")]),
    # the breakages of what came after the first fuzzer (step 17a on)
    ('a method call\'s invocant read when it is worked out, not when the call is made (T405, T429)',
     'compiler/src/codegen.ts', [
         ("""        b.lines.push(`${kept} = ${where};`);
        const n = genArguments(e.args, Math.max(1, e.args.length), b);""",
          """        const early = temp(b, `*${where}`);
        b.lines.push(`${kept} = &${early.c};`);
        const n = genArguments(e.args, Math.max(1, e.args.length), b);""")]),
    ('the fields of a class made in the other order (genInit)',
     'compiler/src/codegen.ts', [
         ("""    for (const { field, index } of info.fields) {
        const place = `RT_FIELD(""", """    for (const { field, index } of [...info.fields].reverse()) {
        const place = `RT_FIELD(""")]),
    ('the ADJUST blocks of a chain run leaf first (genNew, T400)',
     'compiler/src/codegen.ts', [
         ("""        ...chain.flatMap(k => k.adjusts).map(a =>""", """        ...[...chain].reverse().flatMap(k => k.adjusts).map(a =>""")]),
    ('the watermark of a call one slot short: a collection in a call empties the last variable in scope (T700)',
     'compiler/src/codegen.ts', [
         ("""    b.lines.push(`frame.live = ${(b.fn === 0 ? b.names.file : 0) + k}; frame.top""",
          """    b.lines.push(`frame.live = ${(b.fn === 0 ? b.names.file : 0) + k - (k > 0 ? 1 : 0)}; frame.top""")]),
    ('a writer gives back the value it stored, not the object',
     'compiler/src/parser.ts', [
         ("""body: [store, { kind: 'do', expr: { kind: 'var', name: 'self', pos: w.pos }, pos: w.pos }]""",
          """body: [store, { kind: 'do', expr: { kind: 'var', name: ' value', pos: w.pos }, pos: w.pos }]""")]),
    ('a match under /g where a list is wanted drops its last match',
     'runtime/regex.c', [
         ("""    // (The machine's own memory goes before anything is made, but for
    // the matches' bounds, which stay counted until the list is whole.)""",
          """    if (re->global && m.nfound >= (uint64_t)width) m.nfound -= (uint64_t)width;
    // (The machine's own memory goes before anything is made, but for
    // the matches' bounds, which stay counted until the list is whole.)""")]),
    ('say to a file handle writes no newline',
     'runtime/file.c', [
         ("""void rt_say_fh_list(rt_ctx *cx, rt_value list) {
    emit_list_file(cx, list, 1);""", """void rt_say_fh_list(rt_ctx *cx, rt_value list) {
    emit_list_file(cx, list, 0);""")]),
    ('$#a = N shortens the array by one more',
     'runtime/more16d.c', [
         ("""    if (count <= a->count) {
        a->count = count;""", """    if (count <= a->count) {
        a->count = count > 0 ? count - 1 : 0;""")]),
    ('every line of a file read where a list is wanted but the last',
     'runtime/file.c', [
         ("""        rt_value line = rt_readline_fh(cx, handle);
        if (line.tag == RT_TAG_UNDEF) return;
        rt_list_add(cx, list, line);""", """        rt_value line = rt_readline_fh(cx, handle);
        if (line.tag == RT_TAG_UNDEF) return;
        rt_file *f = file_to_read(cx, handle, "eof");
        if (at_end(f->f, &f->ended)) return;
        rt_list_add(cx, list, line);""")]),
    # step 17b's (D332, D333)
    ('the ADJUST blocks of a class\'s roles run a role after its sub-roles (compose.ts, T799)',
     'compiler/src/compose.ts', [
         ("const adjusts: Sub[] = [...ownItems.filter(isAdjust), ...pre.flatMap(",
          "const adjusts: Sub[] = [...ownItems.filter(isAdjust), ...post.flatMap(")]),
    ('does is true of every object (rt_does)',
     'runtime/obj.c', [
         ("""    rt_array *want = instance_of(cx, role);
    for (rt_value c = instance_of(cx, v)->items[CLASS_OF];""", """    return rt_bool(1);
    rt_array *want = instance_of(cx, role);
    for (rt_value c = instance_of(cx, v)->items[CLASS_OF];""")]),
]


def main(argv):
    first = int(argv[0]) if argv else 900000
    limit = int(argv[1]) if len(argv) > 1 else 2000
    only = [int(x) for x in argv[2].split(',')] if len(argv) > 2 else None
    os.chdir(ROOT)
    for n, (what, path, edits) in enumerate(BREAKAGES):
        if only is not None and n not in only:
            continue
        src = open(path).read()
        new_src = src
        for old, new in edits:
            assert new_src.count(old) == 1, f'{path}: the text to break is not there once: {old[:60]}'
            new_src = new_src.replace(old, new)
        out = f'build/fuzz-broken-{n}'
        subprocess.run(['rm', '-rf', out])
        try:
            open(path, 'w').write(new_src)
            subprocess.run([sys.executable, os.path.join(HERE, 'run.py'), str(first), str(limit), '--stop', '--out', out], capture_output=True, text=True)
        finally:
            open(path, 'w').write(src)
        finds = sorted(os.listdir(os.path.join(out, 'finds'))) if os.path.isdir(os.path.join(out, 'finds')) else []
        seeds = sorted(int(re.search(r'-(\d+)\.pl$', f).group(1)) for f in finds if f.startswith(('WRONG', 'CRASH')))
        kinds = sorted({f.split('-')[0] for f in finds if f.startswith(('WRONG', 'CRASH'))})
        if seeds:
            print(f'{n}: SEEN after {seeds[0] - first + 1} programs (seed {seeds[0]}, {"/".join(kinds)}): {what}')
        else:
            print(f'{n}: NOT SEEN in {limit} programs: {what}')
        sys.stdout.flush()


if __name__ == '__main__':
    main(sys.argv[1:])

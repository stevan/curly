#!/usr/bin/env python3
"""Q1 and Q2 of step 26 as the proposal words them, built into a copy of the
compiler under build/r26/tree (never the tree itself). Each edit is asserted
to match once.

  R26_Q1=1   each proven rt_type_test written behind `if (cx->type_all)`
  R26_Q2=1   a `returns` test proven when the sub's last statement is a
             `return` or an expression (a `do` with a value) and every way
             out the type pass reads (`returned`) has a type that is not
             Any and is under the returned one; then written behind the
             knob. The runtime is not changed: under the knob a failing
             proven `returns` test is today's fault, not `internal:`.
  R26_LOOSE=1  the other reading of "its last statement is ... an
             expression": a `say`/`print` statement (the AST's `call`)
             counts, and a sub with no way out the type pass read is
             vacuously proven.
  R26_SHOW=1 says, for each `returns` sub, proven or tested."""
import os, shutil, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
dst = os.path.join(root, 'build/r26/tree')
shutil.rmtree(dst, ignore_errors=True)
os.makedirs(dst)
for d in ('bin', 'compiler', 'runtime'):
    shutil.copytree(os.path.join(root, d), os.path.join(dst, d))
shutil.copy(os.path.join(root, 'package.json'), dst)

def edit(path, pairs):
    p = os.path.join(dst, path)
    s = open(p).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a)
        s = s.replace(a, b)
    open(p, 'w').write(s)

edit('compiler/src/types.ts', [
    ("    const returns = new Map<Sub, Test>();\n",
     "    const returns = new Map<Sub, Test>();\n    const outsOk = new Map<Sub, boolean>();\n"),
    ("        reaches(e, s, ctx.returns!, `what ${said} returns`, e.pos);\n    };",
     "        reaches(e, s, ctx.returns!, `what ${said} returns`, e.pos);\n"
     "        if (ctx.sub !== undefined) outsOk.set(ctx.sub, (outsOk.get(ctx.sub) ?? true) && s.k !== 'any' && sub(s, ctx.returns!));\n    };"),
    ("        returns.set(s, testOf(ret, said, false));",
     "        const ends = last !== undefined && (last.kind === 'return' || (last.kind === 'do' && last.novalue !== true));\n"
     "        const loose = process.env.R26_LOOSE === '1' && last !== undefined && last.kind === 'call' && (outsOk.get(s) ?? true);\n"
     "        const q2 = process.env.R26_Q2 === '1' && ((ends && (outsOk.get(s) ?? false)) || loose);\n"
     "        if (process.env.R26_SHOW) process.stderr.write(`Q2 ${said}: ${q2 ? 'proven' : 'tested'}\\n`);\n"
     "        returns.set(s, testOf(ret, said, q2));"),
])
edit('compiler/src/codegen.ts', [
    ("const typeTest = (names: Resolution, fn: number, value: string, t: Test): string =>\n    `rt_type_test(",
     "const typeTest = (names: Resolution, fn: number, value: string, t: Test): string =>\n"
     "    `${t.proven && process.env.R26_Q1 === '1' ? 'if (__builtin_expect(cx->type_all, 0)) ' : ''}rt_type_test("),
    ("    return [`    rt_type_returned(cx, want, r,",
     "    return [`    ${t.proven ? 'if (__builtin_expect(cx->type_all, 0)) ' : ''}rt_type_returned(cx, want, r,"),
])
print('built', dst)

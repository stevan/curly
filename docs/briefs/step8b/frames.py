#!/usr/bin/env python3
"""Step 8b's evidence: how much of the C stack each generated function
takes, against what D68's count says it takes, under gcc and clang at
-O0, over every program of the tree that compiles.

    python3 docs/briefs/step8b/frames.py [JOBS]

D68 counts an open frame as 16 bytes a slot and RT_CALL_BYTES (1,024)
besides, and is sound only while every C frame fits that: the count must
run out before the stack does. For each golden test, example and
benchmark, the compiler writes the C once; each C compiler builds it at
-O0 (the driver's flag) into an object; and each generated function's
frame is read from its prologue (the pushes and `sub $N,%rsp`, plus the
return address), its count from its `rt_enter` in the C. A function whose
frame is more than its count is a place the limit is not sound. The
runtime calls no generated code (D83), so at any moment the stack is
generated frames end to end, and the deepest one's call into the runtime.

x86-64 only: the prologue is read as gcc and clang write it there.
Prints, for each C compiler, how many functions, how many take more than
they are counted for, the most by which one does, and the ten worst; and
for each, the bytes a frame takes beyond its slots, by lines of C in the
function, so that what grows with a function's length can be seen.
Nothing in the tree is written; the work is under build/m8b/."""
import concurrent.futures
import glob
import json
import os
import re
import subprocess
import sys

WORK = os.path.abspath('build/m8b')
CALL_BYTES = 1024
SLOT = 16
COMPILERS = ('cc', 'clang')
FUNC = re.compile(r'^(?:static\s+)?(?:RT_UNUSED\s+)?(?:rt_value|void)\s+(\w+)\(rt_ctx \*cx[^;]*\)\s*\{\s*$')
ENTER = re.compile(r'rt_enter\(cx, &frame, f, (\d+)\);')


def corpus():
    files = sorted(glob.glob('t/*.pl')) + sorted(glob.glob('examples/*.pl')) + sorted(glob.glob('bench/*.pl'))
    return files


def counts(c_text):
    """Each generated function's count, and its lines of C."""
    out, name, lines = {}, None, 0
    for line in c_text.splitlines():
        m = FUNC.match(line)
        if m:
            name, lines = m.group(1), 0
            continue
        if name is None:
            continue
        lines += 1
        e = ENTER.search(line)
        if e and name not in out:
            out[name] = [int(e.group(1)), 0]
        if line == '}':
            if name in out:
                out[name][1] = lines
            name = None
    return out


def frames(obj):
    """Each function's frame in an object, from its prologue."""
    dump = subprocess.run(['objdump', '-d', '--no-show-raw-insn', obj], capture_output=True, text=True).stdout
    out, name, pushes, done = {}, None, 0, True
    for line in dump.splitlines():
        m = re.match(r'^[0-9a-f]+ <(\w+)>:$', line)
        if m:
            name, pushes, done = m.group(1), 0, False
            out[name] = 8
            continue
        if name is None or done:
            continue
        ins = line.split('\t')[-1].strip() if '\t' in line else ''
        if ins.startswith('push'):
            pushes += 1
            out[name] = 8 + 8 * pushes
        elif re.match(r'sub\s+\$0x[0-9a-f]+,%rsp', ins):
            out[name] = 8 + 8 * pushes + int(re.search(r'\$0x([0-9a-f]+)', ins).group(1), 16)
            done = True
        elif ins.startswith(('call', 'ret', 'j')):
            done = True
    return out


def one(src):
    base = os.path.join(WORK, os.path.basename(src)[:-3])
    args = ['node', 'bin/curlyc.ts']
    lib = src[:-3] + '.lib'
    if os.path.isdir(lib):
        args += ['-I', lib]
    r = subprocess.run(args + ['-o', base, src], capture_output=True, text=True,
                       env={**os.environ, 'CURLY_RT_OBJ': os.path.join(WORK, 'rt.o')})
    if r.returncode != 0 or not os.path.exists(base + '.c'):
        return src, None
    c_text = open(base + '.c').read()
    have = counts(c_text)
    rows = []
    for cc in COMPILERS:
        obj = f'{base}.{cc}.o'
        r = subprocess.run([cc, '-O0', '-w', '-Iruntime', '-c', '-o', obj, base + '.c'], capture_output=True, text=True)
        if r.returncode != 0:
            continue
        got = frames(obj)
        for fn, (count, lines) in have.items():
            if fn in got:
                rows.append((cc, src, fn, got[fn], count, lines))
        os.remove(obj)
    for ext in ('', '.c'):
        if os.path.exists(base + ext):
            os.remove(base + ext)
    return src, rows


def main():
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else os.cpu_count() or 4
    os.makedirs(WORK, exist_ok=True)
    rows, skipped = [], 0
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for src, got in pool.map(one, corpus()):
            if got is None:
                skipped += 1
            else:
                rows += got
    print(f'{len(corpus())} programs; {skipped} refused or not compiled; the rest read under {", ".join(COMPILERS)}')
    with open(os.path.join(WORK, 'frames.json'), 'w') as out:
        json.dump(rows, out)
    # A sub's frame is open once for every call of it that is open, so one
    # that takes more than it is counted for falls short of the stack many
    # times over in a recursion. The file's own function, curly_main, is open
    # once, at the bottom: what it takes beyond its count is taken once.
    for cc in COMPILERS:
        mine = [r for r in rows if r[0] == cc and r[2] != 'curly_main']
        files = [r for r in rows if r[0] == cc and r[2] == 'curly_main']
        if files:
            top = max(files, key=lambda r: r[3] - SLOT * r[4])
            print(f'\n{cc}, the file\'s own function: {len(files)}; the most one takes beyond its slots, {top[3] - SLOT * top[4]} bytes ({top[1]}, {top[5]} lines), once')
        print(f'{cc}, the subs:', end='')
        over = [r for r in mine if r[3] > SLOT * r[4] + CALL_BYTES]
        beyond = sorted(mine, key=lambda r: r[3] - SLOT * r[4], reverse=True)
        print(f' {len(mine)} functions; {len(over)} take more than D68 counts for them, in {len({r[1] for r in over})} programs')
        if mine:
            worst = beyond[0]
            print(f'  the most a frame takes beyond its slots: {worst[3] - SLOT * worst[4]} bytes (D68 allows {CALL_BYTES})')
        print('  the ten worst: frame, count, lines of C, beyond its slots')
        for r in beyond[:10]:
            print(f'    {r[1]} {r[2]}: {r[3]} bytes, {r[4]} slots, {r[5]} lines, {r[3] - SLOT * r[4]} beyond')
        print('  beyond its slots, by lines of C in the function: the most, and per line at that most')
        for lo, hi in ((0, 50), (50, 100), (100, 200), (200, 400), (400, 800), (800, 10 ** 9)):
            band = [r for r in mine if lo <= r[5] < hi]
            if band:
                top = max(band, key=lambda r: r[3] - SLOT * r[4])
                print(f'    {lo:>4} to {hi if hi < 10 ** 9 else "more":>5} lines: {len(band):>6} functions, the most {top[3] - SLOT * top[4]:>6} bytes beyond'
                      f' ({(top[3] - SLOT * top[4]) / max(top[5], 1):.1f} a line)')


if __name__ == '__main__':
    main()

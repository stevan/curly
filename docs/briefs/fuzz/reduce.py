#!/usr/bin/env python3
"""A reducer for what the fuzzer finds: lines taken out of a program, and
whole blocks, while its verdict stays what it was (run.py's judge).

    python3 docs/briefs/fuzz/reduce.py FILE [OUT]

FILE is a program kept by run.py (its first line, `# VERDICT: ...`, says
what to keep); OUT, by default FILE with `.min.pl`, is written as it
shrinks. A line is taken out with the block it opens, if it opens one.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run  # noqa: E402 (sets the working directory to the repository)

BUILD = 'build/fuzz-reduce'


def verdict(text, rt, knobs, io):
    os.makedirs(BUILD, exist_ok=True)
    path = os.path.abspath(f'{BUILD}/r{os.getpid()}.pl')
    open(path, 'w').write(text)
    built = subprocess.run(['node', 'bin/curlyc.ts', '-o', path[:-3], path], capture_output=True, text=True,
                           env=dict(os.environ, CURLY_RT_OBJ=rt))
    if built.returncode != 0:
        return 'REFUSED' if built.returncode == 1 else 'CRASH'
    return run.trial(path, path[:-3], io, knobs, os.path.abspath(BUILD), text)[0]


def chunks(lines, i):
    """The lines from i to the end of the block line i opens, if it does."""
    depth = 0
    for j in range(i, len(lines)):
        depth += lines[j].count('{') - lines[j].count('}')
        if depth <= 0:
            return j + 1
    return i + 1


def main(argv):
    src = open(argv[0]).read().split('\n')
    want = src[0].split(':')[0].lstrip('# ').strip()
    out = argv[1] if len(argv) > 1 else argv[0][:-3] + '.min.pl'
    lines = src[1:]
    io = run.read_io(lines[0])
    if io is not None:
        lines = lines[1:]
    rt = os.path.abspath(f'{BUILD}/rt.o')
    knobs = run.checks.knobs()
    assert verdict('\n'.join(lines), rt, knobs, io) == want, 'the program is not ' + want
    changed = True
    while changed:
        changed = False
        i = 1  # `use v5.42;` stays
        while i < len(lines):
            for end in sorted({chunks(lines, i), i + 1}, reverse=True):
                trial = lines[:i] + lines[end:]
                if verdict('\n'.join(trial), rt, knobs, io) == want:
                    lines = trial
                    changed = True
                    open(out, 'w').write('\n'.join(lines))
                    break
            else:
                i += 1
    open(out, 'w').write((run.io_line(io) if io else '') + '\n'.join(lines))
    print(f'{out}: {len(lines)} lines, still {want}')


if __name__ == '__main__':
    main(sys.argv[1:])

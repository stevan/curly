#!/usr/bin/env python3
"""The ergonomics review's claims, one small program each (probes/*.pl), run through curlyc and, erased, through perl.
usage: probes.py            writes probes/*.pl and prints, per probe, what the compiler and perl did
The claims are the README's part B; the probes are the evidence for each, rerun against the tree as it is.
Nothing here is a test: a probe is meant to be refused or to fault, and perl is shown beside it, not obeyed."""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CC = os.path.join(ROOT, 'bin', 'curlyc.ts')
PERL = os.environ.get('CURLY_PERL', 'perl')
PROBES = os.path.join(HERE, 'probes')

TOT = 'sub total(Str $s, ArrayRef[Int] $xs) returns Int { my Int $t = 0; $t += $_ for $xs->@*; return $t }\n'
CLS = "use v5.42;\nuse experimental 'class';\n"
P = [  # (id, claim, source)
 ('B1', 'e1a', '`**` is a Num: into an Int it faults, though 2 ** 10 is whole', 'use v5.42;\nmy Int $size = 2 ** 10;\nsay $size;\n'),
 ('B1', 'e1b', 'the same in a map', 'use v5.42;\nmy Int @sq = map { $_ ** 2 } 1..5;\nsay "@sq";\n'),
 ('B1', 'e1c', '`/` is a Num: half(10) faults in a sub that returns Int', 'use v5.42;\nsub half(Int $n) returns Int { return $n / 2 }\nsay half(10);\n'),
 ('B1', 'e1d', 'int(...) is the Int, and is the workaround', 'use v5.42;\nmy Int $k = int(10 / 4);\nsay $k;\n'),
 ('B1', 'e1e', 'a non-whole quotient into an Int: the case the rule is for', 'use v5.42;\nmy Int $p = 10 / 4;\nsay $p;\n'),
 ('B2', 'e2a', 'returns is one scalar: a comma list is refused', 'use v5.42;\nsub two() returns Int { return (1, 2) }\nsay two();\n'),
 ('B2', 'e2b', 'an array returned from a returns Int sub', 'use v5.42;\nsub lst() returns Int { my @l = (1, 2); return @l }\nsay lst();\n'),
 ('B2', 'e2c', 'the trap: a failed match is an empty list in list context', 'use v5.42;\nsub is_num(Str $s) returns Bool { return $s =~ /^\\d+$/ }\nsay is_num("12") ? "yes" : "no";\nsay "[", is_num("ab"), "]";\n'),
 ('B2', 'e2d', 'its fix, !!(...)', 'use v5.42;\nsub is_num(Str $s) returns Bool { return !!($s =~ /^\\d+$/) }\nsay "[", is_num("ab"), "]";\n'),
 ('B2', 'e2e', 'scalar(...) as the fix', 'use v5.42;\nsub is_num(Str $s) returns Bool { return scalar($s =~ /^\\d+$/) }\nsay "[", is_num("ab"), "]";\n'),
 ('B3', 'e3a', 'declare, then assign in both arms of an if', 'use v5.42;\nmy Int $n;\nif (@ARGV) { $n = 1 } else { $n = 2 }\nsay $n;\n'),
 ('B3', 'e3b', 'assignment does not narrow a Maybe', 'use v5.42;\nmy Maybe[Int] $n;\n$n = 5;\nmy Int $m = $n;\nsay $m;\n'),
 ('B3', 'e3c', 'a field is not narrowed by a test of it (D392)', CLS + 'class Label {\n    field Maybe[Str] $label :param = undef;\n    method show returns Str {\n        if (defined $label) { my Str $s = $label; return $s }\n        return "none";\n    }\n}\nsay Label->new(label => "x")->show;\n'),
 ('B3', 'e3d', 'its fix: copy the field into a my, and test that', CLS + 'class Label {\n    field Maybe[Str] $label :param = undef;\n    method show returns Str {\n        my Maybe[Str] $l = $label;\n        if (defined $l) { return $l }\n        return "none";\n    }\n}\nsay Label->new(label => "x")->show;\n'),
 ('B3', 'e3e', 'a file-level Maybe a sub writes, read into an Int inside a sub', 'use v5.42;\nmy Maybe[Int] $cache = 3;\nsub bump { $cache = 5 }\nsub show { my Int $v = $cache; say $v }\nbump();\nshow();\n'),
 ('B3', 'e3f', 'the same read at the top level', 'use v5.42;\nmy Maybe[Int] $cache = 3;\nsub bump { $cache = 5 }\nbump();\nmy Int $v = $cache;\nsay $v;\n'),
 ('B4', 'e4a', 'an ArrayRef[Num] parameter does not take a reference to an Int array', 'use v5.42;\nsub total(ArrayRef[Num] $xs) returns Num { my Num $t = 0; $t += $_ for $xs->@*; return $t }\nmy Int @counts = (1, 2, 3);\nsay total(\\@counts);\n'),
 ('B4', 'e4b', 'a literal [ ... ] at a typed place is made with the stamp', 'use v5.42;\n' + TOT + 'say total("a", [1, 2]);\n'),
 ('B4', 'e4c', 'the same, with an earlier argument that is a call', 'use v5.42;\n' + TOT + 'say total(uc("a"), [1, 2]);\n'),
 ('B4', 'e4d', 'the same, with the literal in a ?:', 'use v5.42;\n' + TOT + 'my Int $go = 1;\nsay total("a", $go ? [1, 2] : [3, 4]);\n'),
 ('B5', 'e5a', 'keys are Strs', 'use v5.42;\nmy %h = (1 => "a");\nfor my Int $id (keys %h) { say $id }\n'),
 ('B5', 'e5b', 'split gives Strs', 'use v5.42;\nmy Int @n = split /,/, "1,2,3";\nsay "@n";\n'),
 ('B5', 'e5c', 'a capture is a Str', 'use v5.42;\nmy (Int $n) = "x 42" =~ /(\\d+)/;\nsay $n;\n'),
 ('B5', 'e5d', 'with no keys the loop never stores, so a test with an empty hash passes', 'use v5.42;\nmy %e;\nfor my Int $id (keys %e) { say $id }\nsay "no keys, no fault";\n'),
 ('B5', 'e5e', 'int("abc") is a checked parse, where perl gives 0', 'use v5.42;\nsay int("abc");\n'),
 ('B6', 'e6a', 'no union', 'use v5.42;\nsub f(Int|Str $x) { return 1 }\nsay f(1);\n'),
 ('B6', 'e6b', 'no ? for Maybe', 'use v5.42;\nmy Int? $x = 1;\nsay $x;\n'),
 ('B6', 'e6c', 'a hash of arrays: the natural attempt', 'use v5.42;\nmy ArrayRef[Int] %groups;\nsay "x";\n'),
 ('B6', 'e6d', 'the same with @, which has its own message (D379)', 'use v5.42;\nmy ArrayRef[Int] @groups;\nsay "x";\n'),
 ('B6', 'e6e', 'a TypeScript array type', 'use v5.42;\nmy Int[] $x;\nsay "x";\n'),
 ('B6', 'e6f', 'a lower-case type name', 'use v5.42;\nsub f(number $x) { return 1 }\nsay f(1);\n'),
 ('B6', 'e6g', 'a TypeScript return type', 'use v5.42;\nsub f($n): Int { return 1 }\nsay f(1);\n'),
 ('B6', 'e6h', 'a function type', 'use v5.42;\nsub f(CodeRef[Int => Str] $cb) { return 1 }\nsay f(sub { 1 });\n'),
 ('B6', 'e6j', 'what e6h suggested: CodeRef[Int]', 'use v5.42;\nsub f(CodeRef[Int] $cb) { return 1 }\nsay f(sub { 1 });\n'),
 ('B6', 'e6k', 'what e6e suggested: Int[Int]', 'use v5.42;\nmy Int[Int] $x;\nsay "x";\n'),
 ('B6', 'e6i', 'parameters named $a and $b', 'use v5.42;\nsub add(Int $a, Int $b) returns Int { return $a + $b }\nsay add(1, 2);\n'),
 ('B7', 'e7a', 'Bool is strict: a remainder is not a Bool', 'use v5.42;\nsub odd(Int $n) returns Bool { return $n % 2 }\nsay odd(3) ? "odd" : "even";\n'),
 ('B7', 'e7b', 'a typed sub that falls off its end faults only when that path runs', 'use v5.42;\nsub g(Int $n) returns Int { if ($n > 0) { return 1 } }\nsay g(1);\nsay g(0);\n'),
]

SCRATCH = ''
def clip(s, n=230):
    s = s.replace(SCRATCH, '$TMP') if SCRATCH else s
    s = s.strip().splitlines()
    return (s[0][:n] + (' ...' if len(s[0]) > n else '')) if s else ''

def main():
    os.makedirs(PROBES, exist_ok=True)
    global SCRATCH
    scratch = SCRATCH = tempfile.mkdtemp(prefix='step26-probes-')
    env = dict(os.environ, CURLY_RT_OBJ=os.path.join(scratch, 'rt.o'))
    cwd = os.path.relpath(PROBES, HERE)
    last = None
    for grp, pid, claim, src in P:
        path = os.path.join(PROBES, pid + '.pl'); open(path, 'w').write(src)
        if grp != last: print(f'\n==== {grp}'); last = grp
        print(f'-- {pid}: {claim}')
        r = subprocess.run(['node', CC, '-o', os.path.join(scratch, pid), os.path.join('probes', pid + '.pl')], capture_output=True, text=True, cwd=HERE, env=env)
        if r.returncode:
            print(f'   curly: REFUSED (exit {r.returncode}): {clip(r.stderr)}')
        else:
            b = subprocess.run([os.path.join(scratch, pid)], capture_output=True, text=True, cwd=HERE, env=env, timeout=30)
            out = ' | '.join(b.stdout.splitlines())
            print(f'   curly: ran, exit {b.returncode}, stdout: {out!r}' + (f'\n          stderr: {clip(b.stderr)}' if b.stderr.strip() else ''))
        # perl runs the erased file; a file, not a pipe: curlyc --erase cuts a pipe at 64 KiB (README, "the bug on the way")
        ep = os.path.join(scratch, pid + '.erased.pl')
        with open(ep, 'w') as f:
            e = subprocess.run(['node', CC, '--erase', os.path.join('probes', pid + '.pl')], stdout=f, stderr=subprocess.PIPE, text=True, cwd=HERE)
        if e.returncode:
            print(f'   perl:  (not run: --erase refuses it: {clip(e.stderr)})')
            continue
        p = subprocess.run([PERL, ep], capture_output=True, text=True, timeout=30)
        out = ' | '.join(p.stdout.splitlines())
        print(f'   perl:  exit {p.returncode}, stdout: {out!r}' + (f'\n          stderr: {clip(p.stderr)}' if p.stderr.strip() else ''))

if __name__ == '__main__':
    main()

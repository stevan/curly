# guards.py: D394's guards, every one. A test (four that say `$m` is defined,
# two that only look it) by a way out (return, die, next, last, exit) by a
# shape (the six of D394, and nineteen that look like one and may stay: the
# leave under a modifier, in a nested block, a loop, a try, a closure, not
# last, in an arm of a chain, the test loosened by `||`) by what follows (a
# read; a write and a read; a read in a nested block; a read, then a write,
# the loop coming round). All in the body of a loop, so that next and last
# have somewhere to go. Run as writes.py's are.
import sys
import writes
from harness import table

TESTS = ['defined $m', 'defined $m && $c', '!(!defined $m || $c)', 'defined($m = $k)', 'defined $m || $c', '!defined $m']
LEAVES = ['return 0', 'die "d\\n"', 'next', 'last', 'exit 3']
SHAPES = [
    '{L} unless {T};', '{L} if {N};', '{T} or {L};', '{N} and {L};', 'if ({N}) {{ say "g"; {L}; }}', 'unless ({T}) {{ {L}; }}',
    # not one of them
    'if ({N}) {{ {L} if $c; }}', 'if ({N}) {{ if ($c) {{ {L}; }} }}', 'if ({N}) {{ {L}; }} else {{ }}', 'if ({N}) {{ {L}; }} elsif ($c) {{ }}',
    'if ($c) {{ {L}; }} elsif ({N}) {{ say "n"; }}', 'if ($c) {{ say "c"; }} elsif ({N}) {{ {L}; }}', 'if ($c) {{ {L} unless {T}; }}',
    'for my $j (1) {{ {L} unless {T}; }}', 'try {{ {L} unless {T}; }} catch ($e) {{ }}', 'my $g = sub {{ return 0 unless {T}; return 1; }}; $g->();',
    '{L} unless {T} || $c;', '{L} if {N} && $c;', 'if ({N}) {{ say "g"; }} {L} unless $c;', 'if ({N}) {{ try {{ {L}; }} catch ($e) {{ }} }}',
    'if ({N}) {{ for my $j (1) {{ {L}; }} }}', 'if ({N}) {{ while ($t++ < 1) {{ {L}; }} }}', 'if ({N}) {{ {L} for (1); }}', 'while ({N}) {{ {L}; }}',
    'if ({N} && $c) {{ {L}; }} elsif ({N}) {{ {L} if $t; }}',
]
AFTER = [
    'my Int $n = $m; say "r ", $n;', '$m = und(); my Int $n = $m; say "r ", $n;', 'if ($c) {{ my Int $n = $m; say "r ", $n; }} else {{ say "t ", take($m); }}',
    'my Int $n = $m; say "r ", $n; $m = und();',
]

def programs():
    for T in TESTS:
        for L in LEAVES:
            for S in SHAPES:
                for A in AFTER:
                    g = S.format(T=T, N=f'!({T})', L=L)
                    yield f'guards|{T}|{L}|{S}|{A}', writes.HEAD % f'    for my $o (1, 2) {{ {g} {A.format()} }}'

if __name__ == '__main__':
    sys.exit(1 if table(programs(), writes.ARGS) else 0)

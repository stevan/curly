#!/usr/bin/env python3
# Writes step 21d's golden tests (D413: a file whose handle for writing
# was dropped without `close` is not opened again, or measured, by the
# program that dropped it) from a table written by hand. A `fault` test's
# .expected is worked out here: what the program prints before the fault,
# written beside it, and the line of the statement the fault names, which
# is counted from the text. A `same` test's is perl's (`make oracle`).
# Nothing here asks the compiler.
#
#     python3 docs/briefs/step21d-tests.py 7300
#
# What perl does with each fault test's program is in TRAPS.md (T700,
# T990, T993 to T1000): where it says `perl: 5` or the like, perl ran the
# program right and the language stops it; where `perl: 0`, perl gives an
# answer that is not what the file holds.
#
# The first part is step 21b's T700 tests (t/6633 to t/6645, t/6900,
# t/6901), which were `same` tests that read the file back: each way of
# dropping a handle, one to a test. What they guard is unchanged, and seen
# in the fault's own words: a handle that a dead slot still held would not
# be collected, and the fault would be D276's, `open of a file the program
# has open, one of the two for writing`.
import sys

OPEN = 'open of a file whose handle was dropped without close: perl may not have written it yet'
SIZE = 'the size of a file whose handle was dropped without close: perl may not have written it yet'

T = []
def f(name, why, body, at, message=OPEN, out='', env=None, nth=1, head=''):
    T.append((name, 'fault', why, body, at, message, out, env, nth, head))
def s(name, why, body, env=None):
    T.append((name, 'same', why, body, None, None, None, env, 1, ''))

V = 'use v5.42;\n'
MK = 'sub mk($n) {\n    open(my $fh, ">", $n) or die "no $n\\n";\n    print $fh "hello";\n    return $fh;\n}\n'
READ = 'open(my $r, "<", "f.txt") or die "no\\n";\n'
DROP = 'open(my $o, ">", "f.txt") or die "no\\n";\n'

# ---- each way of dropping a handle (T700): the next open of its file
f('drop-loop-append', 'T700: a my of a loop\'s block, dropped as each turn ends; the second turn\'s open. perl: 1 2 3 in the file.',
  V + 'for my $i (1 .. 3) {\n    open(my $fh, ">>", "log.txt") or die "no\\n";\n    print $fh "$i\\n";\n}\n', 'open(my $fh')
f('drop-loop-write', 'T700: the same, for writing.',
  V + 'for my $i (1 .. 3) {\n    open(my $fh, ">", "out.txt") or die "no\\n";\n    print $fh "$i\\n";\n    say $fh "s";\n    printf $fh "%d\\n", $i;\n}\n', 'open(my $fh')
f('drop-sub-in-loop', 'T700: a sub that opens a log, prints and returns, called again. The idiom this step costs: perl runs it right.',
  V + 'sub logit($i) {\n    open(my $fh, ">>", "log.txt") or die "no\\n";\n    print $fh "$i\\n";\n    return;\n}\nfor my $i (1 .. 3) {\n    logit($i);\n}\n', 'open(my $fh')
f('drop-read-then-write', 'T700: a handle for reading dropped is nothing (the first turn reads); one for writing is.',
  V + 'open(my $w0, ">", "f.txt") or die "no\\n";\nprint $w0 "0\\n";\nclose($w0) or die "no\\n";\nfor my $i (1 .. 3) {\n    {\n        open(my $r, "<", "f.txt") or die "no\\n";\n        my $l = <$r>;\n        chomp $l;\n        say "read $l";\n        say eof($r) ? "end" : "more";\n    }\n    open(my $w, ">", "f.txt") or die "no\\n";\n    print $w "$i\\n";\n}\n',
  'open(my $r', out='read 0\nend\n')
f('drop-if-block', 'T700: a my of an if\'s block.',
  V + 'my $n = 2;\nif ($n > 1) {\n    ' + DROP + '    print $o "in if\\n";\n}\n' + READ, 'open(my $r')
f('drop-else-block', 'T700: of an else\'s.',
  V + 'my $n = 2;\nif ($n > 5) {\n    say "x";\n} else {\n    ' + DROP + '    print $o "in else\\n";\n}\n' + READ, 'open(my $r')
f('drop-bare-block', 'T700: of a bare block.',
  V + '{\n    ' + DROP + '    print $o "in block\\n";\n}\n' + READ, 'open(my $r')
f('drop-try-thrown', 'T700: of a try a die left.',
  V + 'try {\n    ' + DROP + '    print $o "in try\\n";\n    die "thrown\\n";\n} catch ($e) {\n    print "caught $e";\n}\n' + READ, 'open(my $r', out='caught thrown\n')
f('drop-try', 'T700: of a try that ended.',
  V + 'try {\n    ' + DROP + '    print $o "in try\\n";\n} catch ($e) {\n    print "caught $e";\n}\n' + READ, 'open(my $r')
f('drop-try-sub-thrown', 'T700: a handle a sub was given, which died.',
  V + 'sub thrower($h) {\n    print $h "from sub\\n";\n    die "deep\\n";\n}\ntry {\n    ' + DROP + '    thrower($o);\n} catch ($e) {\n    print "caught $e";\n}\n' + READ, 'open(my $r', out='caught deep\n')
f('drop-passed-to-sub', 'T700: a handle a sub was given, turn after turn.',
  V + 'sub put($h, $s) {\n    print $h $s;\n    return;\n}\nfor my $i (1 .. 3) {\n    open(my $o, ">>", "f.txt") or die "no\\n";\n    put($o, "line $i\\n");\n}\n', 'open(my $o')
f('drop-closure-in-loop', 'T700: a handle a closure held, the closure a my of the loop\'s block.',
  V + 'for my $i (1 .. 3) {\n    open(my $o, ">>", "f.txt") or die "no\\n";\n    my $w = sub ($s) { print $o $s; return; };\n    $w->("closure $i\\n");\n}\n', 'open(my $o')
f('drop-closure-undef', 'T700: a closure set to undef, and its block ended.',
  V + '{\n    ' + DROP + '    my $w = sub () { print $o "dropped\\n"; return; };\n    $w->();\n    $w = undef;\n}\n' + READ, 'open(my $r')
f('drop-array-emptied', 'T700: a handle an array held, the array emptied.',
  V + 'my @fhs;\n{\n    ' + DROP + '    push @fhs, $o;\n}\nprint { $fhs[0] } "in array\\n";\n@fhs = ();\n' + READ, 'open(my $r')
f('drop-array-popped', 'T700: popped.',
  V + 'my @more;\n{\n    ' + DROP + '    push @more, $o;\n}\nprint { $more[0] } "popped\\n";\npop @more;\n' + READ, 'open(my $r')
f('drop-hash-deleted', 'T700: a handle a hash held, its key deleted.',
  V + 'my %h;\n{\n    ' + DROP + '    $h{out} = $o;\n}\nprint { $h{out} } "in hash\\n";\ndelete $h{out};\n' + READ, 'open(my $r')
f('drop-foreach-variable', 'T700: a handle a loop\'s variable was.',
  V + '{\n    ' + DROP + '    for my $h ($o) {\n        print $h "foreach\\n";\n    }\n}\n' + READ, 'open(my $r')
f('drop-map-topic', 'T700: a map\'s $_.',
  V + '{\n    ' + DROP + '    my @n = map { print {$_} "map\\n"; 1 } ($o);\n    say scalar(@n);\n}\n' + READ, 'open(my $r', out='1\n')
f('drop-for-topic', 'T700: a for\'s $_.',
  V + '{\n    ' + DROP + '    for ($o) {\n        print {$_} "for it\\n";\n    }\n}\n' + READ, 'open(my $r')
f('drop-map-grep-sort', 'T700: what a map, a grep and a sort held, in the block that is still running: the variable set to undef.',
  V + '{\n    ' + DROP + '    my @n = map { print {$_} "map\\n"; 1 } ($o);\n    my @m = grep { print {$_} "grep\\n"; 1 } ($o);\n    my @s = sort { 0 } ($o, $o);\n    @s = ();\n    @m = ();\n    $o = undef;\n    ' + READ + '    say scalar(@n), scalar(@m);\n}\n', 'open(my $r')
f('drop-undef-in-loop', 'T700: a variable set to undef, in a loop.',
  V + 'for my $i (1 .. 2) {\n    my $o;\n    open($o, ">>", "f.txt") or die "no\\n";\n    for my $h ($o) {\n        print $h "$i\\n";\n    }\n    $o = undef;\n    ' + READ + '}\n', 'open(my $r')
f('drop-caller-block', 'T700: a block of the caller\'s that ended, and the sub it calls next opens the file.',
  V + 'sub reopen() {\n    open(my $fh, ">>", "log.txt") or die "no\\n";\n    print $fh "sub\\n";\n    return;\n}\nfor my $i (1 .. 2) {\n    {\n        open(my $g, ">>", "log.txt") or die "no\\n";\n        print $g "$i\\n";\n    }\n    reopen();\n}\n', 'open(my $fh')
f('drop-caller-block-code-ref', 'T700: the same, the sub called through a reference.',
  V + 'sub reopen() {\n    open(my $fh, ">>", "log.txt") or die "no\\n";\n    print $fh "sub\\n";\n    return;\n}\nmy $again = \\&reopen;\nfor my $i (3 .. 4) {\n    {\n        open(my $g, ">>", "log.txt") or die "no\\n";\n        print $g "$i\\n";\n    }\n    $again->();\n}\n', 'open(my $fh')
f('drop-method-watermark', 'T700 with 17a: a method call is a call for the watermark too.',
  V + 'use experimental \'class\';\nclass Journal {\n    field $name :param;\n    field $n = 0;\n    method add($line) {\n        open(my $fh, ">>", $name) or die "no $name\\n";\n        print $fh "$line\\n";\n        $n++;\n        return $n;\n    }\n}\nmy $log = Journal->new(name => "log.txt");\nfor my $i (1 .. 3) {\n    {\n        open(my $g, ">>", "log.txt") or die "no\\n";\n        print $g "loop $i\\n";\n    }\n    $log->add("method $i");\n}\n', 'open(my $fh')
f('drop-new-watermark', 'T700 with 17a: a field\'s default, run by new, that opens the file a block wrote a statement before.',
  V + 'use experimental \'class\';\nsub put($s) {\n    open(my $fh, ">>", "log.txt") or die "no\\n";\n    print $fh "$s\\n";\n    return length($s);\n}\nclass Entry {\n    field $text :param;\n    field $len = main::put("default $text");\n    method len { $len }\n}\nmy $total = 0;\nfor my $w ("a", "bb", "ccc") {\n    {\n        open(my $g, ">>", "log.txt") or die "no\\n";\n        print $g "block $w\\n";\n    }\n    $total += Entry->new(text => $w)->len;\n}\n', 'open(my $fh')
f('drop-returned-temporary', 'T697: a handle a call gave to a print\'s block, and nothing else.',
  V + 'sub maker() {\n    open(my $t, ">>", "f.txt") or die "no\\n";\n    return $t;\n}\nprint { maker() } "one\\n";\n' + READ, 'open(my $r')

# ---- measured, and opened to write (D413)
f('drop-size', 'D413, D402: -s of a file a sub wrote and did not close. perl: 5.',
  V + MK + 'sub w() {\n    my $fh = mk("f");\n    return 1;\n}\nw();\nsay "written";\nmy $n = -s "f";\nsay "size $n";\n', 'my $n = -s', SIZE, out='written\n')
f('drop-empty', 'D413, D402: and -z. perl: not empty.',
  V + MK + 'sub w() {\n    my $fh = mk("f");\n    return 1;\n}\nw();\nsay -z "f" ? "empty" : "not empty";\n', 'say -z', SIZE)
f('drop-size-no-stress', 'D413, D402: with no collection at every allocation, the one the test asks for is the one that finds the handle dropped (and not D402\'s fault, of a file still open).',
  V + 'sub w($n) {\n    open(my $f, ">", $n) or die "no $n\\n";\n    print $f "hello";\n    return 1;\n}\nw("a");\nsay -s "a";\n', 'say -s', SIZE, env='CURLY_GC_STRESS=0')
f('drop-open-no-stress', 'D413, D276: and the one an open asks for.',
  V + 'sub save($text) {\n    open(my $out, ">", "saved.txt") or die "no\\n";\n    print $out $text;\n    return 1;\n}\nsave("kept\\n");\nopen(my $back, "<", "saved.txt") or die "no\\n";\nprint <$back>;\n', 'open(my $back', env='CURLY_GC_STRESS=0')
f('drop-then-write', 'D413 Q3, T995: opened to write again. perl may yet write what it held back over what the second handle wrote.',
  V + MK + 'sub w() {\n    my $fh = mk("f");\n    return 1;\n}\nw();\nopen(my $g, ">", "f") or die "no\\n";\nprint $g "AB";\nclose($g);\n', 'open(my $g')
f('drop-renamed', 'D413: the file is the file, by any name: renamed, and opened by the new one.',
  V + 'sub drop() {\n    open(my $g, ">", "d") or die "no\\n";\n    print $g "dropped\\n";\n    return 1;\n}\ndrop();\nsay rename("d", "e");\nopen(my $h, "<", "e") or die "no\\n";\n', 'open(my $h', out='1\n')
f('drop-module', 'T872: a module\'s my that no sub names ends with its statements; the handle it held was not closed.',
  V + 'use Setup;\nopen(my $fh, "<", "made.txt") or die "no\\n";\nmy $l = <$fh>;\nprint $l;\n', 'open(my $fh', head='# inc: t/6724-mod-handles-let-go.lib\n# file: in.txt=one\\ntwo\\n\n')

# ---- where perl still holds the handle (T990, T993 to T1000): perl's answer is not the file's
f('held-cycle-size', 'T990: a hash that holds itself and the handle. perl: size 0.',
  V + MK + 'sub w() {\n    my $h = { fh => mk("f") };\n    $h->{self} = $h;\n    return 1;\n}\nw();\nmy $n = -s "f";\nsay "size $n";\n', 'my $n = -s', SIZE)
f('held-cycle-read', 'T990: and read. perl: nothing.',
  V + MK + 'sub w() {\n    my $h = { fh => mk("f") };\n    $h->{self} = $h;\n    return 1;\n}\nw();\nopen(my $in, "<", "f") or die "no\\n";\nmy $l = <$in>;\nsay defined($l) ? "read [$l]" : "read nothing";\n', 'open(my $in')
f('held-cycle-write', 'T995: and written again. perl: the file is hello as it exits.',
  V + MK + 'sub w() {\n    my $h = { fh => mk("f") };\n    $h->{self} = $h;\n    return 1;\n}\nw();\nopen(my $g, ">", "f") or die "no\\n";\nprint $g "AB";\nclose($g);\ndie "stop\\n";\n', 'open(my $g')
f('held-closure-self', 'T993: a closure in a variable it mentions. perl: size 0.',
  V + MK + 'sub w() {\n    my $fh = mk("f");\n    my $c;\n    $c = sub () { my $g = $c; return $fh; };\n    return 1;\n}\nw();\nmy $n = -s "f";\nsay "size $n";\n', 'my $n = -s', SIZE)
f('held-object-parent', 'T993: a child that holds its parent. perl: size 0.',
  V + 'use experimental \'class\';\n' + MK + 'class Kid {\n    field $fh :param;\n    field $up :param;\n}\nclass Top {\n    field @kids;\n    method add($h) { push @kids, Kid->new(fh => $h, up => $self); return 1; }\n}\nsub w() {\n    my $o = Top->new;\n    $o->add(mk("f"));\n    return 1;\n}\nw();\nmy $n = -s "f";\nsay "size $n";\n', 'my $n = -s', SIZE)
A = MK + 'sub tie_to($leaf) {\n    my $c = { leaf => $leaf };\n    $c->{self} = $c;\n    return 1;\n}\nmy $leaf = { fh => mk("f") };\ntie_to($leaf);\nfor my $i (1 .. 4) {\n    my $big = "x" x 1000000;\n}\n$leaf = undef;\nmy $n = -s "f";\nsay "size $n";\n'
f('held-cycle-swept', 'T997: a dead cycle an earlier collection swept still holds its leaf, to perl. perl: size 0.', V + A, 'my $n = -s', SIZE)
f('held-cycle-swept-no-stress', 'T997: and with a collection only when one is needed, which is where the exact mend said 5.', V + A, 'my $n = -s', SIZE, env='CURLY_GC_STRESS=0')
f('held-if-test-my', 'T998: a my in an if\'s test lives until the block round the if ends, to perl. No cycle. perl: size 0.',
  V + 'if (open(my $fh, ">", "f")) {\n    print $fh "hello";\n}\nmy $n = -s "f";\nsay "size $n";\n', 'my $n = -s', SIZE)
f('held-if-test-my-read', 'T998: and read. perl: nothing.',
  V + 'if (open(my $fh, ">", "f")) {\n    print $fh "hello";\n}\nopen(my $in, "<", "f") or die "no\\n";\nmy $l = <$in>;\nsay defined($l) ? "read [$l]" : "read nothing";\n', 'open(my $in')
f('held-test-temporary', 'T999: what a test made is perl\'s while the body runs. No cycle. perl: size 0.',
  V + MK + 'sub ig($x) {\n    return 1;\n}\nif (ig(mk("f"))) {\n    my $n = -s "f";\n    say "size $n";\n}\n', 'my $n = -s', SIZE)
f('held-die-value', 'T1000: a die\'s value is perl\'s for the whole catch. No cycle. perl: size 0.',
  V + MK + 'sub w() {\n    try {\n        die mk("f");\n    } catch ($e) {\n        $e = undef;\n        my $n = -s "f";\n        say "size $n";\n    }\n    return 1;\n}\nw();\n', 'my $n = -s', SIZE)

# ---- what is not barred: held to perl
s('closed-is-closed', 'D413: a handle closed with close is closed to perl too: its file is read, measured, appended to and written again.',
  V + 'sub logit($i) {\n    open(my $fh, ">>", "log.txt") or die "no\\n";\n    print $fh "$i\\n";\n    close($fh);\n    return;\n}\nfor my $i (1 .. 3) {\n    logit($i);\n}\nsay -s "log.txt";\nsay -z "log.txt" ? "empty" : "not empty";\nopen(my $r, "<", "log.txt") or die "no\\n";\nprint <$r>;\nclose($r);\nopen(my $w, ">", "log.txt") or die "no\\n";\nprint $w "again\\n";\nclose($w);\nsay -s "log.txt";\n')
s('dropped-still-there', 'D413: -e, -f and -d do not turn on what is written, and a file whose handle was dropped is unlinked and renamed as any is.',
  V + MK + 'sub w($n) {\n    my $fh = mk($n);\n    return 1;\n}\nw("f");\nw("g");\nsay -e "f" ? "e" : "none";\nsay -f "f" ? "f" : "none";\nsay -d "f" ? "d" : "no d";\nsay unlink("f");\nsay -e "f" ? "e" : "gone";\nsay rename("g", "h");\nsay -e "h" ? "e" : "gone";\n')
s('unlinked-is-forgotten', 'D413: a file unlinked is no more, and a new file of its name is a new file, whatever number the system gives it.',
  V + MK + 'sub w() {\n    my $fh = mk("f");\n    return 1;\n}\nw();\nsay unlink("f");\nopen(my $o, ">", "f") or die "no\\n";\nprint $o "new\\n";\nclose($o);\nsay -s "f";\nopen(my $r, "<", "f") or die "no\\n";\nprint <$r>;\nclose($r);\n')
s('renamed-over-is-forgotten', 'D413: and one another file was renamed over.',
  V + MK + 'sub w() {\n    my $fh = mk("f");\n    return 1;\n}\nw();\nopen(my $o, ">", "g") or die "no\\n";\nprint $o "from g\\n";\nclose($o);\nsay rename("g", "f");\nsay -s "f";\nopen(my $r, "<", "f") or die "no\\n";\nprint <$r>;\nclose($r);\n')
s('read-handle-dropped', 'D413 Q2: a handle for reading that was dropped bars nothing: its file is written, and read again.',
  V + 'open(my $o, ">", "f") or die "no\\n";\nprint $o "one\\n";\nclose($o);\nsub first($n) {\n    open(my $in, "<", $n) or die "no\\n";\n    my $l = <$in>;\n    return $l;\n}\nprint first("f");\nopen($o, ">>", "f") or die "no\\n";\nprint $o "two\\n";\nclose($o);\nprint first("f");\nsay -s "f";\n')

# ---- what the breakages asked for (step21d-mutations.py), after every other test so that no number moves
f('unlinked-one-of-two', 'D413: a file unlinked is forgotten, and no other.',
  V + MK + 'sub w($n) {\n    my $fh = mk($n);\n    return 1;\n}\nw("f");\nw("g");\nsay unlink("f");\nopen(my $r, "<", "g") or die "no\\n";\n', 'open(my $r', out='1\n')


def write(first):
    n = first
    for name, kind, why, body, at, message, out, env, nth, head in T:
        header = head + ('# kind: fault\n' if kind == 'fault' else '') + (f'# env: {env}\n' if env else '')
        program = f'{header}# {why}\n' + body
        path = f't/{n}-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        if kind == 'fault':
            k = program.index('use v5.42;')
            for _ in range(nth):
                k = program.index(at, k + 1)
            line = program.count('\n', 0, k) + 1
            open(path + '.expected', 'w', encoding='utf-8').write(f'{out}fault: {message} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)

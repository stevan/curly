#!/usr/bin/env python3
# Writes step 21c's golden tests (file tests, unlink, rename, mkdir, rmdir,
# directories; D399 to D405) from tables written by hand. A `same` or a
# `dies` test's .expected is perl's (`make oracle`); a `fault` test's is
# worked out here, from what the program prints before the fault and the
# line the fault names; a `refused` test's from the text the message
# points at, whose column is counted here. Nothing here asks the compiler.
# What perl does with each is from the probes of 2026-12-04 (TRAPS T976 to
# T990).
#
#     python3 docs/briefs/step21c-tests.py 7100
#
# Every run of a test is in a directory of its own (D282), empty but for
# what the test makes: each program here makes its files.
import sys

T = []
def t(name, kind, why, body, out='', fault=None, at=None):
    T.append((name, kind, why, body, out, fault, at))

R = []
def r(name, why, body, at, message, nth=1):
    R.append((name, why, body, at, message, nth))

V = 'use v5.42;\n'
U = 'use v5.42;\nuse utf8;\n'
MK = 'sub mk($n, $text) {\n    open(my $f, ">", $n) or die "no $n\\n";\n    print $f $text;\n    close($f);\n    return 1;\n}\n'
SHOW = 'sub show($w, $r) {\n    say "$w: [", defined($r) ? $r : "undef", "]";\n    return 1;\n}\n'
# (perl's directory has the test's own source in it, at t/NAME.pl, and
# the program's has not, D282: no test lists the directory it runs in but
# through this, which leaves `t` out, and none makes a `t`.)
NAMES = 'sub names($d) {\n    opendir(my $dh, $d) or die "no $d\\n";\n    my @n = sort grep { $_ ne "." && $_ ne ".." && $_ ne "t" } readdir($dh);\n    closedir($dh);\n    return join(",", @n);\n}\n'

# ---- file tests: what each gives (D401)
t('filetest-values', 'same', 'D401: each test of a file, an empty file, a directory and nothing: 1, the empty string, undef; -s the size, 0 for none (T978).',
  V + MK + SHOW + 'mk("a.txt", "hello\\n");\nmk("empty", "");\nmkdir("d");\n'
  + ''.join(f'show("{c} {n}", -{c} "{n}");\n' for c in 'efdszrwx' for n in ('a.txt', 'empty', 'd', 'nope')))
t('filetest-truth', 'same', 'D401: a test where a truth is wanted: if, unless, !, ? :, and, or, //; and where a number or a string is.',
  V + MK + 'mk("a.txt", "hello\\n");\nsay "there" if -e "a.txt";\nsay "gone" unless -e "nope";\nsay "not" if !-e "nope";\nsay -e "a.txt" ? "y" : "n";\nsay -d "a.txt" ? "y" : "n";\n'
  'say "both" if -e "a.txt" && -f "a.txt";\nsay "either" if -e "nope" || -e "a.txt";\nsay -e "nope" // "undef";\nsay -d "a.txt" // "undef";\nsay "[", -d "a.txt", "]";\n'
  'say -e "a.txt" == 1 ? "one" : "other";\nsay -e "a.txt" eq "1" ? "1" : "other";\nsay((-e "a.txt") + 1);\nsay length(-d "a.txt");\nsay defined(-e "nope") ? "defined" : "undef";\nsay defined(-d "a.txt") ? "defined" : "undef";\n'
  'my @r = (-e "a.txt", -f "a.txt", -s "a.txt");\nsay "@r";\nmy %h = (there => -e "a.txt");\nsay $h{there};\nif (-e "a.txt") {\n    say "block";\n}\nelsif (-e "nope") {\n    say "never";\n}\n')
t('filetest-operand', 'same', 'D400: a named unary operator: its operand is all that binds tighter; brackets round the test end it; a comparison follows it.',
  V + MK + 'mk("a.txt", "hello\\n");\nmk("b", "");\nmy $n = "a.txt";\nmy %h = (f => "a.txt");\nmy @a = ("a.txt", "b");\nmy $r = { f => "b" };\n'
  'say -e "a" . ".txt" ? "y" : "n";\nsay -s $n > 3 ? "big" : "small";\nsay -s $n == 6 ? "six" : "other";\nsay((-s $n) + 1);\nsay -e($n) ? "y" : "n";\nsay -e ($n) ? "y" : "n";\nsay -e $h{f} ? "y" : "n";\nsay -e $a[1] ? "y" : "n";\nsay -z $r->{f} ? "y" : "n";\nsay -e lc("A.TXT") ? "y" : "n";\nsay -e join(".", "a", "txt") ? "y" : "n";\n'
  'say -s $n < -s "b" ? "less" : "more";\nsay -s $n <=> -s $a[1];\nsay "ok" if -e $n and -z "b";\nsay 0 + -s $n;\nmy $size = -s $n;\nsay $size * 2;\nsay((-e "a.txt") x 3);\nsay "-e" . "x";\n')
t('filetest-topic', 'same', 'D400, D330: with nothing after it, a test is of $_, where a for, a map or a grep gives it.',
  V + MK + 'mk("a.txt", "hello\\n");\nmk("b", "");\nmkdir("d");\nfor ("a.txt", "nope", "d") {\n    say "$_: ", (-e) ? "there" : "gone";\n    say "dir" if -d;\n}\nmy @there = grep { -e } ("a.txt", "x", "b", "d");\nsay "@there";\nmy @files = grep { -f } ("a.txt", "x", "b", "d");\nsay "@files";\nmy @sizes = map { -s } ("a.txt", "b");\nsay "@sizes";\nmy @big = grep { -s $_ } ("a.txt", "b");\nsay "@big";\nsay join(",", map { (-d) ? "d" : "f" } ("a.txt", "d"));\n')
t('filetest-names', 'same', 'D401: a name is a string as open\'s is: a number, a path, a trailing slash, the empty name, . and ..',
  V + MK + SHOW + 'mk("5", "x");\nmkdir("d");\nmk("d/in", "abc");\nshow("number", -e 5);\nshow("number s", -s 5);\nshow("path", -s "d/in");\nshow("dot path", -e "./d/./in");\nshow("up", -e "d/../5");\nshow("slash dir", -d "d/");\nshow("slash file", -e "5/");\nshow("under file", -e "5/x");\nshow("empty", -e "");\nshow("dot", -d ".");\nshow("dotdot", -d "..");\nshow("root", -d "/");\nshow("spaces", -e "no such file");\nmk("with space", "y");\nshow("space", -f "with space");\n')
t('filetest-after-writing', 'same', 'D402, D276: a size is asked once the file is closed, or its handle dropped, or while it is open for reading; -e -f -d of a file open for writing are the system\'s.',
  V + 'open(my $f, ">", "a") or die "no\\n";\nprint $f "hello";\nsay -e "a" ? "e" : "n";\nsay -f "a" ? "f" : "n";\nsay -d "a" ? "d" : "n";\nsay -r "a" ? "r" : "n";\nclose($f);\nsay -s "a";\n'
  'open($f, ">>", "a") or die "no\\n";\nprint $f " more";\nclose($f);\nsay -s "a";\nopen($f, "<", "a") or die "no\\n";\nsay -s "a";\nmy $l = <$f>;\nsay -s "a";\nsay -z "a" ? "z" : "nz";\nclose($f);\n'
  'sub drop() {\n    open(my $g, ">", "b") or die "no\\n";\n    print $g "dropped\\n";\n    return 1;\n}\ndrop();\nsay -s "b";\ndrop();\nsay -z "b" ? "z" : "nz";\nopen($f, ">", "a") or die "no\\n";\nclose($f);\nsay -s "a";\nsay -z "a" ? "z" : "nz";\n')

# ---- unlink, rename, mkdir, rmdir (D403)
t('unlink-rename', 'same', 'D403: 1 or 0; a directory is never unlinked (T979); rename over a file, of a directory, of nothing.',
  V + MK + SHOW + NAMES + 'mk("a", "1");\nmk("b", "22");\nmkdir("d");\nshow("unlink", unlink("a"));\nshow("unlink again", unlink("a"));\nshow("unlink dir", unlink("d"));\nshow("unlink empty name", unlink(""));\nshow("dir still", -d "d");\n'
  'show("rename", rename("b", "c"));\nshow("rename gone", rename("b", "c"));\nmk("e", "333");\nshow("rename over", rename("e", "c"));\nshow("size", -s "c");\nshow("rename dir", rename("d", "dd"));\nshow("rename into", rename("c", "dd/c"));\nshow("rename same", rename("dd/c", "dd/c"));\nshow("rename onto dir", rename("dd/c", "dd"));\nsay names(".");\nsay names("dd");\n'
  'my $n = unlink("dd/c") + unlink("dd/c") + unlink("nope");\nsay $n;\nunlink("zzz");\nsay "statement";\nfor my $f ("p", "q") {\n    mk($f, "x");\n}\nmy $gone = 0;\nfor my $f ("p", "q", "r") {\n    $gone += unlink($f);\n}\nsay $gone;\n')
t('unlink-open-files', 'same', 'D402: unlink and rename of a file that is open are the system\'s, as in perl: what is written goes where the handle is.',
  V + NAMES + 'open(my $f, ">", "a") or die "no\\n";\nprint $f "hello";\nunlink("a");\nsay -e "a" ? "e" : "gone";\nprint $f " more";\nclose($f);\nsay -e "a" ? "e" : "gone";\n'
  'open($f, ">", "b") or die "no\\n";\nprint $f "hello";\nrename("b", "c");\nprint $f " more";\nclose($f);\nsay -s "c";\nopen($f, "<", "c") or die "no\\n";\nunlink("c");\nmy $l = <$f>;\nsay $l;\nclose($f);\nsay names(".");\n'
  'sub drop() {\n    open(my $g, ">", "d") or die "no\\n";\n    print $g "dropped\\n";\n    return 1;\n}\ndrop();\nrename("d", "e");\nopen(my $h, "<", "e") or die "no\\n";\nmy $got = <$h>;\nprint $got;\nclose($h);\n')
t('mkdir-rmdir', 'same', 'D403: 1 or 0; a directory in one that is not there, over one that is, over a file; a mode; rmdir of one that holds something.',
  V + MK + SHOW + NAMES + 'show("mkdir", mkdir("d"));\nshow("again", mkdir("d"));\nshow("deep", mkdir("q/r"));\nshow("inside", mkdir("d/e"));\nshow("mode", mkdir("m", 0o700));\nshow("mode 0", mkdir("z", 0));\nshow("slash", mkdir("s/"));\nmk("f", "x");\nshow("over file", mkdir("f"));\nshow("under file", mkdir("f/g"));\nshow("is dir", -d "d/e");\n'
  'show("rmdir full", rmdir("d"));\nshow("rmdir file", rmdir("f"));\nshow("rmdir gone", rmdir("nope"));\nshow("rmdir inner", rmdir("d/e"));\nshow("rmdir", rmdir("d"));\nshow("rmdir z", rmdir("z"));\nsay names(".");\nmkdir("u");\nmk("u/x", "1");\nsay rmdir("u") ? "went" : "stays";\nunlink("u/x");\nsay rmdir("u") ? "went" : "stays";\nmy $made = mkdir("k") && mkdir("k/l") && mkdir("k/l/m");\nsay $made;\nsay -d "k/l/m" ? "deep" : "no";\n')

# ---- directories (D404)
t('readdir-values', 'same', 'D404: readdir gives the next name, undef at the end; every name left where a list is wanted; . and .. among them.',
  V + MK + 'mkdir("d");\nmk("d/b", "");\nmk("d/a", "");\nmk("d/c c", "");\nopendir(my $dh, "d") or die "no d\\n";\nmy @all = readdir($dh);\nsay scalar(@all);\nsay join("|", sort @all);\nmy $end = readdir($dh);\nsay defined($end) ? "more" : "end";\nmy @none = readdir($dh);\nsay scalar(@none);\nsay closedir($dh);\n'
  'opendir($dh, "d") or die "no d\\n";\nmy @seen;\nmy $first = readdir($dh);\npush @seen, $first;\nmy ($second, $third) = readdir($dh);\npush @seen, $second, $third;\nmy @rest = readdir($dh);\npush @seen, @rest;\nsay join("|", sort @seen);\nclosedir $dh;\n'
  'opendir($dh, "d") or die "no d\\n";\nsay join("|", sort(readdir($dh)));\nclosedir($dh);\nopendir($dh, "d") or die "no d\\n";\nsay join("|", sort grep { !-d "d/$_" } readdir($dh));\nclosedir($dh);\nopendir($dh, "d") or die "no d\\n";\nmy %is = map { ($_ => 1) } readdir($dh);\nsay join("|", sort keys %is);\nclosedir($dh);\nopendir($dh, "d") or die "no d\\n";\nmy $one = scalar(readdir($dh));\nsay length($one) > 0 ? "one" : "none";\nfor my $name (sort(readdir($dh))) {\n    print "<$name>";\n}\nprint "\\n";\nclosedir($dh);\n')
t('readdir-loop', 'same', 'D404, D212, T982: a while\'s test that is a readdir assigned is tested with defined: a file may be called 0.',
  V + MK + 'mkdir("z");\nmk("z/0", "");\nmk("z/1", "");\nopendir(my $dh, "z") or die "no z\\n";\nmy @got;\nwhile (my $n = readdir($dh)) {\n    push @got, $n;\n}\nsay join("|", sort @got);\nclosedir($dh);\nopendir($dh, "z") or die "no z\\n";\nmy $name;\nmy $count = 0;\nwhile ($name = readdir($dh)) {\n    $count++;\n}\nsay $count;\nclosedir($dh);\n'
  'opendir($dh, "z") or die "no z\\n";\n$count = 0;\nwhile (defined(my $n = readdir($dh))) {\n    $count++;\n}\nsay $count;\nclosedir($dh);\nopendir($dh, "z") or die "no z\\n";\n$count = 0;\ndo {\n    $count++;\n} while ($name = readdir($dh));\nsay $count;\nclosedir($dh);\nopendir($dh, "z") or die "no z\\n";\nmy @plain;\nwhile (my $n = readdir($dh)) {\n    next if $n eq "." || $n eq "..";\n    push @plain, $n;\n}\nsay join("|", sort @plain);\nclosedir($dh);\n')
t('opendir-values', 'same', 'D404: opendir gives 1 or undef; of nothing, of a file; again on a handle whose directory is open; the handle is a handle.',
  V + MK + NAMES + 'mkdir("d");\nmk("d/a", "");\nmk("f", "");\nmy $no;\nsay defined(opendir($no, "nope")) ? "opened" : "undef";\nsay defined($no) ? "a handle" : "no handle";\nsay ref($no);\nmy $file;\nsay opendir($file, "f") ? "opened" : "not";\nopendir(my $dh, "d") or die "no d\\n";\nsay ref($dh);\nsay $dh ? "true" : "false";\nmy $same = $dh;\nsay $same == $dh ? "same" : "other";\nmy $first = readdir($dh);\n'
  'say opendir($dh, "d");\nmy @again = readdir($dh);\nsay scalar(@again);\nmkdir("d/sub");\nsay opendir($dh, "d/sub") ? "moved" : "not";\nmy @here = sort(readdir($dh));\nsay scalar(@here);\nclosedir($dh);\nif (opendir(my $t, "d")) {\n    say "in the test";\n    closedir($t);\n}\nunless (opendir(my $t, "nope")) {\n    say "not in the test";\n}\nsay names("d");\nmy %h = (dir => $dh);\nopendir($dh, "d") or die "no d\\n";\nmy @through = readdir($h{dir});\nsay scalar(@through);\nclosedir($h{dir});\n')
t('opendir-dropped', 'same', 'D404, D282: a directory\'s handle nothing holds is closed by a collection: more than the 256 that may be open at once.',
  V + 'my $n = 0;\nfor my $i (1 .. 600) {\n    opendir(my $dh, ".") or die "no more at $i\\n";\n    my $first = readdir($dh);\n    $n++ if defined($first);\n}\nsay $n;\nsub first_name($d) {\n    opendir(my $dh, $d) or die "no $d\\n";\n    return scalar(readdir($dh));\n}\nmy $k = 0;\nfor my $i (1 .. 300) {\n    $k++ if length(first_name(".")) > 0;\n}\nsay $k;\n')
t('opendir-changes', 'same', 'D404: a handle is the system\'s own: a directory opened and read to its end, emptied, and removed.',
  V + MK + NAMES + 'mkdir("d");\nmk("d/a", "");\nmk("d/b", "");\nopendir(my $dh, "d") or die "no d\\n";\nmy @all = readdir($dh);\nsay scalar(@all);\nunlink("d/a");\nunlink("d/b");\nsay rmdir("d");\nmy @more = readdir($dh);\nsay scalar(@more);\nsay closedir($dh);\nsay -d "d" ? "there" : "gone";\nsay defined(opendir($dh, "d")) ? "opened" : "undef";\n')

# ---- errno and $! (D405)
t('errno-readable', 'same', 'D405, D273: $! may be read while the last call to set errno failed, and a call that works leaves it.',
  V + MK + 'sub why() {\n    my $w = $!;\n    return length($w) > 0 ? "why" : "none";\n}\nmkdir("d");\nmk("d/f", "x");\nsay "rmdir: ", why() unless rmdir("d");\nsay "mkdir: ", why() unless mkdir("d");\nsay "unlink: ", why() unless unlink("nope");\nsay "rename: ", why() unless rename("nope", "x");\nmy $dh;\nsay "opendir: ", why() unless opendir($dh, "nope");\nsay "test: ", why() unless -e "nope";\nsay "size: ", why() unless defined(-s "nope");\n'
  'my $first = "";\nmy $second = "";\nunless (rmdir("nope")) {\n    $first = "$!";\n}\nmkdir("e");\nsay -d "e" ? "made" : "not";\nunlink("d/f");\nrename("e", "g");\nopendir($dh, ".") or die "no\\n";\nmy @n = readdir($dh);\nclosedir($dh);\n$second = "$!";\nsay $first eq $second ? "unmoved" : "moved";\nunless (-e "d/nope/x") {\n    my $third = "$!";\n    say $third eq $first ? "the same reason" : "another reason";\n}\nunless (-e "d/f/x") {\n    my $fourth = "$!";\n    say $fourth eq $first ? "the same reason" : "another reason";\n}\n')
t('errno-die-test', 'dies', 'D405, D272: an uncaught die exits with perl\'s errno, which a file test that could not ask left: 2.',
  V + 'say "before";\nsay "gone" unless -e "nope";\ndie "stopped\\n";\n')
t('errno-die-mkdir', 'dies', 'D405, D272: and which a mkdir over a directory left: 17.',
  V + 'mkdir("d") or die "first\\n";\nmkdir("d");\ndie "stopped\\n";\n')
t('errno-die-kept', 'dies', 'D405, T977: calls that work leave errno as it was: the unlink\'s 2, after a mkdir, a rename, a test, a readdir to the end and a closedir.',
  V + 'unlink("nope");\nmkdir("d") or die "mkdir\\n";\nrename("d", "e") or die "rename\\n";\nsay -d "e" ? "e" : "none";\nopendir(my $dh, "e") or die "opendir\\n";\nmy @n = readdir($dh);\nmy $end = readdir($dh);\nclosedir($dh) or die "closedir\\n";\nrmdir("e") or die "rmdir\\n";\ndie "stopped\\n";\n')
t('errno-die-open-then-test', 'dies', 'D405, D272: an open that works leaves ENOTTY, and a test that works after it leaves that: 25.',
  V + 'open(my $f, ">", "a") or die "open\\n";\nclose($f);\nsay -s "a";\nsay unlink("a");\ndie "stopped\\n";\n')
t('errno-die-rmdir', 'dies', 'D405: the die of rmdir(...) or die, with its reason\'s number: 2.',
  V + 'rmdir("nope") or die "cannot rmdir\\n";\n')

# ---- programs
t('files-program-tree', 'same', 'Step 21c: a tree made, walked by a sub that calls itself, measured and removed.',
  V + MK + 'sub walk($dir, $depth) {\n    opendir(my $dh, $dir) or die "cannot open $dir\\n";\n    my @names = sort grep { $_ ne "." && $_ ne ".." } readdir($dh);\n    closedir($dh);\n    my $total = 0;\n    for my $n (@names) {\n        my $path = "$dir/$n";\n        if (-d $path) {\n            say "  " x $depth, "$n/";\n            $total += walk($path, $depth + 1);\n        }\n        else {\n            my $size = -s $path;\n            say "  " x $depth, "$n ($size)";\n            $total += $size;\n        }\n    }\n    return $total;\n}\n'
  'sub remove($dir) {\n    opendir(my $dh, $dir) or die "cannot open $dir\\n";\n    my @names = grep { $_ ne "." && $_ ne ".." } readdir($dh);\n    closedir($dh);\n    my $n = 0;\n    for my $name (@names) {\n        my $path = "$dir/$name";\n        if (-d $path) {\n            $n += remove($path);\n        }\n        else {\n            $n += unlink($path);\n        }\n    }\n    rmdir($dir) or die "cannot remove $dir\\n";\n    return $n + 1;\n}\n'
  'mkdir("top") or die "no top\\n";\nmkdir("top/src");\nmkdir("top/src/deep");\nmkdir("top/empty");\nmk("top/README", "read me\\n");\nmk("top/src/main.pl", "say 42;\\n" x 3);\nmk("top/src/deep/data", "x" x 100);\nmk("top/src/deep/none", "");\nsay "total ", walk("top", 0);\nsay "removed ", remove("top");\nsay -e "top" ? "still there" : "gone";\n')
t('files-program-rotate', 'same', 'Step 21c: a log rotated: the old ones renamed up by one, the oldest removed, a new one written.',
  V + MK + NAMES + 'sub rotate($name, $keep) {\n    unlink("$name.$keep");\n    my $n = $keep - 1;\n    while ($n >= 1) {\n        rename("$name.$n", "$name." . ($n + 1)) if -e "$name.$n";\n        $n--;\n    }\n    rename($name, "$name.1") if -e $name;\n    return 1;\n}\nfor my $day (1 .. 5) {\n    rotate("log", 3);\n    mk("log", "day $day\\n");\n    say "day $day: ", names(".");\n}\nfor my $f ("log", "log.1", "log.2", "log.3") {\n    open(my $in, "<", $f) or die "no $f\\n";\n    my $line = <$in>;\n    close($in);\n    print "$f: $line";\n}\nsay -e "log.4" ? "kept too many" : "kept three";\n')

# ---- faults
t('filetest-fault-undef', 'fault', 'D401, D48: undef for a name; perl warns and gives undef.',
  V + 'say "before";\nmy $u;\nsay -e $u ? "y" : "n";\n', out='before\n', fault='undef where a string is wanted', at='say -e')
t('filetest-fault-nul', 'fault', 'D401, D275: a NUL in a name; perl warns, Invalid \\0 character in pathname for ftis, and gives undef.',
  V + 'my $n = "a\\0b";\nsay -e $n ? "y" : "n";\n', fault="a NUL in a file's name", at='say -e')
t('filetest-fault-past-ascii', 'fault', 'D401, D275: a character past ASCII in a name; perl\'s bytes for it are by the string\'s past.',
  U + 'my $n = "caf\\x{e9}";\nsay -f $n ? "y" : "n";\n', fault="a character past ASCII in a file's name", at='say -f')
t('filetest-fault-handle', 'fault', 'D401, D112: a handle for a name; perl asks of the handle\'s file, and says 1.',
  V + 'open(my $f, ">", "a") or die "no\\n";\nsay -e $f ? "y" : "n";\n', fault='a reference where a string is wanted', at='say -e')
t('filetest-fault-reference', 'fault', 'D401, D112: a reference for a name; perl asks of a file named for its address.',
  V + 'my $r = [1];\nsay -d $r ? "y" : "n";\n', fault='a reference where a string is wanted', at='say -d')
t('filetest-fault-size-open', 'fault', 'D402, T980: -s of a file open for writing; perl says 0, what it has written being in its buffer.',
  V + 'open(my $f, ">", "a") or die "no\\n";\nprint $f "hello";\nsay "written";\nsay -s "a";\n', out='written\n', fault='the size of a file the program has open for writing', at='say -s')
t('filetest-fault-empty-open', 'fault', 'D402, T980: -z of a file open for appending; perl says 1.',
  V + 'open(my $f, ">>", "a") or die "no\\n";\nprint $f "hello";\nsay -z "a" ? "empty" : "not";\n', fault='the size of a file the program has open for writing', at='say -z')
t('filetest-fault-size-by-another-name', 'fault', 'D402: the file is known by what it is, not by its name: -s through another path to it.',
  V + 'mkdir("d");\nopen(my $f, ">", "d/a") or die "no\\n";\nprint $f "hello";\nsay -s "./d/../d/a";\n', fault='the size of a file the program has open for writing', at='say -s')
t('filetest-fault-newline', 'fault', 'D401, T987: a test that cannot ask, of a name that ends in a newline; perl warns, Unsuccessful stat on filename containing newline.',
  V + 'open(my $f, ">", "a\\n") or die "no\\n";\nclose($f);\nsay -e "a\\n" ? "there" : "gone";\nsay -e "b\\n" ? "there" : "gone";\n', out='there\n', fault='a file test of a name that ends in a newline, of nothing that is there', at='say -e "b')
t('unlink-fault-undef', 'fault', 'D403, D48: undef for a name; perl warns and gives 0.',
  V + 'my $u;\nsay unlink($u);\n', fault='undef where a string is wanted', at='say unlink')
t('rename-fault-second-undef', 'fault', 'D403, D48: both names are looked at before either is used: nothing is renamed.',
  V + 'open(my $f, ">", "a") or die "no\\n";\nclose($f);\nmy $u;\nsay rename("a", $u);\n', fault='undef where a string is wanted', at='say rename')
t('mkdir-fault-mode-string', 'fault', 'D403: a mode that is a string; perl takes "0755" for 755, which is 01363.',
  V + 'say mkdir("d", "0755");\n', fault="mkdir's mode is not a whole number from 0 to 07777", at='say mkdir')
t('mkdir-fault-mode-num', 'fault', 'D403: a mode that is not whole; perl cuts it.',
  V + 'say mkdir("d", 448.5);\n', fault="mkdir's mode is not a whole number from 0 to 07777", at='say mkdir')
t('mkdir-fault-mode-negative', 'fault', 'D403: a mode below zero; perl sets every bit.',
  V + 'say mkdir("d", -1);\n', fault="mkdir's mode is not a whole number from 0 to 07777", at='say mkdir')
t('opendir-fault-file-open', 'fault', 'D404, T984: opendir of a handle whose file is open; perl dies, Cannot open $f as a dirhandle: it is already open as a filehandle.',
  V + 'open(my $f, ">", "a") or die "no\\n";\nsay "open";\nopendir($f, ".") or die "no dir\\n";\n', out='open\n', fault='opendir of a file handle whose file is open', at='opendir($f')
t('open-fault-directory-open', 'fault', 'D404, T984: open of a handle whose directory is open; perl dies, Cannot open $d as a filehandle: it is already open as a dirhandle.',
  V + 'opendir(my $d, ".") or die "no dir\\n";\nopen($d, ">", "a") or die "no\\n";\n', fault='open of a file handle whose directory is open', at='open($d')
t('opendir-fault-not-a-handle', 'fault', 'D404, D271: the variable holds a string; perl makes a handle named for it, or dies under strict refs.',
  V + 'my $d = "x";\nopendir($d, ".") or die "no dir\\n";\n', fault="open's variable holds what is not a file handle", at='opendir($d')
t('readdir-fault-file-handle', 'fault', 'D404, T984: readdir of a file\'s handle; perl warns, readdir() attempted on handle $f opened with open(), and gives undef.',
  V + 'open(my $f, ">", "a") or die "no\\n";\nmy $n = readdir($f);\nsay defined($n) ? "name" : "undef";\n', fault='readdir of a file handle with no directory open', at='my $n')
t('readdir-fault-closed', 'fault', 'D404: readdir after closedir; perl warns, readdir() attempted on invalid dirhandle $d, and gives nothing.',
  V + 'opendir(my $d, ".") or die "no dir\\n";\nclosedir($d);\nsay "closed";\nmy @n = readdir($d);\nsay scalar(@n);\n', out='closed\n', fault='readdir of a file handle with no directory open', at='my @n')
t('readdir-fault-failed-open', 'fault', 'D404: readdir of a handle whose opendir failed, the program not having looked; perl warns and gives nothing.',
  V + 'my $d;\nopendir($d, "nope");\nmy @n = readdir($d);\nsay scalar(@n);\n', fault='readdir of a file handle with no directory open', at='my @n')
t('readdir-fault-undef', 'fault', 'D404: readdir of undef; perl dies, Can\'t use an undefined value as a symbol reference.',
  V + 'my $d;\nmy $n = readdir($d);\n', fault='undef where a file handle is wanted', at='my $n')
t('readdir-fault-string', 'fault', 'D404: readdir of a string; perl dies under strict refs.',
  V + 'my $d = "x";\nmy $n = readdir($d);\n', fault='not a file handle', at='my $n')
t('closedir-fault-twice', 'fault', 'D404: closedir of a handle with no directory open; perl warns and gives undef, errno 9.',
  V + 'opendir(my $d, ".") or die "no dir\\n";\nsay closedir($d);\nmy $again = closedir($d);\n', out='1\n', fault='closedir of a file handle with no directory open', at='my $again')
t('dir-fault-readline', 'fault', 'D404, D277: a line read from a directory\'s handle; perl warns, readline() on unopened filehandle, and gives undef.',
  V + 'opendir(my $d, ".") or die "no dir\\n";\nmy $l = <$d>;\nsay defined($l) ? "line" : "undef";\n', fault='read of a file handle that is not open', at='my $l')
t('dir-fault-close', 'fault', 'D404, D277: close of a directory\'s handle; perl gives false, in silence, and the directory stays open.',
  V + 'opendir(my $d, ".") or die "no dir\\n";\nclose($d);\nsay "closed";\n', fault='close of a file handle that is not open', at='close($d)')
t('dir-fault-print', 'fault', 'D404, D277: a print to a directory\'s handle; perl warns, print() on unopened filehandle.',
  V + 'opendir(my $d, ".") or die "no dir\\n";\nprint $d "x";\n', fault='write to a file handle that is not open', at='print $d')
t('readdir-fault-returned-for-one', 'fault', 'D404, D18: a sub gives a readdir back to a caller that wants one value; perl reads one name there.',
  V + 'sub names($d) {\n    opendir(my $dh, $d) or die "no $d\\n";\n    return readdir($dh);\n}\nmy @all = names(".");\nsay scalar(@all) >= 2 ? "list" : "short";\nmy $one = names(".");\nsay $one;\n', out='list\n', fault='names returned a list where one value is wanted', at='return readdir')
t('errno-fault-nothing-failed', 'fault', 'D405, D273: $! where no call has failed; perl gives whatever was left there.',
  V + 'mkdir("d") or die "no\\n";\nsay "made";\nmy $why = "$!";\nsay $why;\n', out='made\n', fault='$! where no open has just failed', at='my $why')
t('errno-fault-after-open', 'fault', 'D405, D273: $! after an open that worked, whatever failed before it; perl gives Inappropriate ioctl for device.',
  V + 'rmdir("nope");\nopen(my $f, ">", "a") or die "no\\n";\nmy $why = "$!";\nsay $why;\n', fault='$! where no open has just failed', at='my $why')

# ---- refusals: a file test's grammar (D400)
BRACKETS = "{0}(...) and more: a file test's brackets do not end its operand, to perl, which reads on (D400); put the brackets round the test, ({0} ...)"
STACK = '{0} {1}: a file test of a file test is two tests of one file, to perl (D400); write {1} $f && {0} $f'
READS_ON = '{0} before {1}: perl may read on for its operand; write {0} $_'
CUT = '-{0}: a file test that is not in the language (D399); the file tests are -e -f -d -s -z -r -w -x'
OPERATOR = '{0} where an operator is wanted: a minus hard against its letter is a file test, to perl, wherever it stands (D400); put a blank after the minus'
r('filetest-brackets-plus', 'perl asks the size of a file called 1: -s(($n) + 1) (T976).', 'my $n = "a";\nsay -s($n) + 1;', '-s', BRACKETS.format('-s'))
r('filetest-brackets-dot', 'perl asks of a file called a.txt, which may be what was meant, or not.', 'my $n = "a";\nsay -e($n) . ".txt";', '-e', BRACKETS.format('-e'))
r('filetest-brackets-times', 'perl asks the size of a file called 0.', 'my $n = "a";\nmy $kb = -s ($n) * 2;', '-s', BRACKETS.format('-s'))
r('filetest-comma', 'perl takes the last: its comma operator (the review, A3).', 'say -e("a", "b");', '("a"', '-e of a list: a file test takes one name; perl takes the last of them')
r('filetest-stacked', 'perl tests one file twice, and says 1 for a file that is there (T976).', 'my $n = "a";\nsay -f -e $n;', '-e', STACK.format('-f', '-e'))
r('filetest-stacked-three', 'perl tests one file three times.', 'say -r -w -f "a";', '-w', STACK.format('-r', '-w'))
r('filetest-underscore', 'perl asks of the file it asked of last.', 'say -e "a";\nsay -f _;', '_', '-f _: the file perl asked of last, which is not in the language (D400); name the file')
r('filetest-topic-ternary', 'perl tests $_.', 'for ("a") {\n    say -e ? "y" : "n";\n}', '-e', READS_ON.format('-e', "'?'"))
r('filetest-topic-and', 'perl tests $_.', 'for ("a") {\n    say "both" if -e && -f;\n}', '-e', READS_ON.format('-e', "'&&'"))
r('filetest-pattern', 'perl warns that it is ambiguous, and tests a file named for whether the pattern matched.', 'for ("a") {\n    say -e /a/;\n}', '-e', '-e /.../: perl warns that this is ambiguous; write -e(/.../)')
r('filetest-as-operator', 'perl reads a file test, and dies: Can\'t use string ("5") as a symbol ref (T135).', 'my $x = 5;\nmy $e = 2;\nmy $y = $x -e $e;', '-e', OPERATOR.format('-e'))
r('filetest-as-operator-hard', 'perl reads a file test, and does not compile it.', 'my $x = 5;\nmy $s = 2;\nmy $y = $x-s;', '-s', OPERATOR.format('-s'))
r('filetest-fat-comma', 'perl makes the string -e.', 'my %h = (-e => 1);', '-', "'-' before the word e, which is a string here: perl makes one string of the two; write it in quotes")
r('filetest-statement', 'perl warns: Useless use of -e in void context.', '-e "a";', '-e', 'this statement only has a value, and nothing is done with it: perl warns that it is useless')
for letter in 'lpSbctoORWXugkTBMAC':
    r(f'filetest-cut-{letter if letter.islower() else "upper-" + letter.lower()}', 'perl tests the file.', f'say -{letter} "a";', f'-{letter}', CUT.format(letter))

# ---- refusals: unlink, mkdir, rmdir (D403)
LIST = "unlink of a list: perl removes each of its values and gives how many went (D403); here unlink takes one file's name, so write a loop"
r('unlink-two', 'perl removes both, and gives 2.', 'say unlink("a", "b");', '"b"', "unlink of more than one name: perl removes each and gives how many went (D403); here unlink takes one file's name, so write a loop")
r('unlink-array', 'perl removes each.', 'my @f = ("a", "b");\nsay unlink(@f);', '@f)', LIST)
r('unlink-list-in-brackets', 'perl removes each.', 'say unlink(("a", "b"));', '("a"', LIST)
r('unlink-readdir', 'perl removes every name the directory has left.', 'opendir(my $d, ".") or die "no\\n";\nsay unlink(readdir($d));', 'readdir', LIST)
r('unlink-nothing', 'perl removes the file $_ names.', 'for ("a") {\n    unlink();\n}', 'unlink', 'unlink() with no name: to perl it is of $_ (D403); write unlink($_)')
r('unlink-no-brackets', 'perl removes the file.', 'unlink "a";', 'unlink', 'unlink needs brackets round its arguments: unlink(...)')
r('mkdir-nothing', 'perl makes the directory $_ names.', 'for ("a") {\n    mkdir();\n}', 'mkdir', 'mkdir() with no name: to perl it is of $_ (D403); write mkdir($_)')
r('mkdir-three', 'perl does not compile it: Too many arguments for mkdir.', 'mkdir("a", 0o700, 1);', 'mkdir', 'mkdir takes 1 to 2 arguments, and here are 3')
r('rmdir-no-brackets', 'perl removes the directory.', 'rmdir "a";', 'rmdir', 'rmdir needs brackets round its arguments: rmdir(...)')
r('rename-one', 'perl does not compile it: Not enough arguments for rename.', 'rename("a");', 'rename', 'rename takes 2 to 2 arguments, and here are 1')
r('rename-or-say', 'perl renames, and says so when it cannot.', 'rename("a", "b") or say "no";', 'or', "'or' after a statement joins it to what follows, to perl, which binds 'or' more loosely than '=': write it as an if")

# ---- refusals: directories (D404)
SHAPE = 'opendir is written opendir(my $dh, PATH), or with a scalar variable for my $dh: two arguments, in brackets (D404)'
r('opendir-no-brackets', 'perl opens the directory.', 'opendir my $d, ".";', 'opendir', f'opendir without brackets: {SHAPE}')
r('opendir-bareword', "perl does not compile it under use v5.42: Bareword filehandle \"DIR\" not allowed.", 'opendir(DIR, ".");', 'DIR', f'opendir(DIR, ...): a bareword directory handle, which is not in the language (D404); {SHAPE}')
r('opendir-element', 'perl puts the handle in the element.', 'my %h;\nopendir($h{d}, ".");', '{', f"'{{' after opendir's first argument: it is my $dh or a scalar variable alone, not an element or anything worked out (D404); {SHAPE}")
r('opendir-three', 'perl does not compile it: Too many arguments for opendir.', 'opendir(my $d, ".", 1);', ', 1', f'opendir with more than two arguments: {SHAPE}')
r('opendir-string-first', 'perl opens a handle named x.', 'opendir("x", ".");', '"x"', "opendir's first argument is my $dh or a scalar variable, and here is \"x\": take the handle into a my, and store it after (D404)")
r('opendir-list-name', 'perl takes the count of the array for the name.', 'my @n = (".");\nopendir(my $d, @n);', '@n)', "opendir's second argument is one value, the directory's name; take the name into a my first")
r('opendir-or-print', 'perl opens the directory, and prints nothing.', 'opendir(my $d, ".") or print "no\\n";', 'or', "'or' after open(...): what may follow it as a statement is 'or die ...', 'or return', 'or last' or 'or next' (D274, D260); for anything else, test it with an if or an unless")
r('closedir-bare-and-more', 'perl closes the directory, and adds 1 to what closedir gave.', 'opendir(my $d, ".") or die "no\\n";\nmy $x = closedir $d + 1;', '+', "'+' after closedir $d: without brackets closedir takes one scalar variable, and then the statement ends, or a modifier or 'or' follows (D283); write closedir(...)")
r('readdir-no-brackets', 'perl reads a name.', 'opendir(my $d, ".") or die "no\\n";\nmy $n = readdir $d;', 'readdir', 'readdir needs brackets round its arguments: readdir(...)')
r('readdir-bare-while', 'perl stores each name in its global $_, tested with defined.', 'opendir(my $d, ".") or die "no\\n";\nwhile (readdir($d)) {\n    say "one";\n}', 'readdir', "a readdir($dh) alone in a loop's test: perl stores each line in its global $_, which is not in the language (D212, T511); write while (my $line = readdir($dh)) { ... }")
r('readdir-for-test', 'perl tests it with defined.', 'opendir(my $d, ".") or die "no\\n";\nfor (my $k = 0; my $n = readdir($d); $k++) {\n    say $n;\n}', '= readdir', 'a line read in the test of a for (;;): perl tests it with defined there (D212, T501); write while (my $line = readdir($dh)) { ... }')
r('readdir-while-modifier', 'perl tests it with defined.', 'opendir(my $d, ".") or die "no\\n";\nmy $n;\nmy $k = 0;\n$k++ while $n = readdir($d);', '= readdir', 'a line read in the test of a while modifier: perl tests it with defined in some of these shapes and not others (D212, T501); write while (my $line = readdir($dh)) { ... }')

# ---- refusals: what is not in (D399)
for word in ('stat', 'lstat', 'chmod', 'chown', 'utime', 'chdir', 'link', 'symlink', 'readlink', 'glob', 'rewinddir', 'telldir', 'seekdir'):
    r(f'cut-{word}', 'perl has it.', f'my @r = {word}("a");', word, f"'{word}' is not in the language (D399)")


# ---- what the breakages asked for (step21c-22d-mutations.py): written
# after every other test, so that no number moves. One of 22d's is here
# for the same reason.
L = []
def late(name, why, body, env=None):
    L.append((name, why, body, env))

late('filetest-root-directory', 'D401: who runs it may run a directory, or may not: root does, of any mode; the owner of one with no x does not. The same line whoever runs the test.',
     V + MK + 'mk("f", "x");\nmkdir("d", 0o600);\nmkdir("e", 0o700);\nmy $root = -w "/" ? 1 : 0;\nmy $runs = -x "d" ? 1 : 0;\nsay $runs == $root ? "as perl" : "differs";\nsay -x "e" ? "runs" : "no";\nsay -x "f" ? "runs" : "no";\n')
late('filetest-dropped-collected', 'D402: a handle nothing holds is closed by a collection made for the test, where none has run: the knob is off.',
     V + 'sub w($n) {\n    open(my $f, ">", $n) or die "no $n\\n";\n    print $f "hello";\n    return 1;\n}\nw("a");\nsay -s "a";\nw("b");\nsay -z "b" ? "empty" : "written";\n', env='CURLY_GC_STRESS=0')
late('opendir-dropped-collected', 'D404, D282: and a directory\'s, when the system says too many are open.',
     V + 'my $n = 0;\nfor my $i (1 .. 600) {\n    opendir(my $dh, ".") or die "no more at $i\\n";\n    $n++;\n}\nsay $n;\n', env='CURLY_GC_STRESS=0')
late('readdir-scalar-loop', 'T983: scalar(readdir) assigned in a while is tested for truth, by perl: the loop ends at the file called 0, wherever the system puts it.',
     V + MK + 'mkdir("z");\nmk("z/0", "");\nopendir(my $dh, "z") or die "no z\\n";\nmy $name;\nwhile ($name = scalar(readdir($dh))) {\n}\nsay defined($name) ? "stopped at $name" : "the end";\nclosedir($dh);\n')
late('floor-int-places', 'D410: a whole result below 10^15 is an Int, where an Int is wanted.',
     V + 'my Int $n = floor(2.5);\nmy Int $m = ceil(2.5);\nsay $n + $m;\nmy @a = (10, 20, 30, 40);\nsay 1 << floor(2.5);\nsay $a[ceil(1.2)];\nsay "x" x floor(3.9);\nsay join(",", 1 .. ceil(2.1));\nsay floor(7.5) % 4;\nsay substr("abcdef", floor(1.5), ceil(1.5));\nsay floor(2.5) | 1;\nmy Int $neg = floor(-2.5);\nsay $neg;\n')

def write(first):
    n = first
    for name, kind, why, body, out, fault, at in T:
        head = {'fault': '# kind: fault\n', 'dies': '# kind: warns\n', 'same': ''}[kind]
        program = f'{head}# {why}\n' + body
        path = f't/{n}-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        if kind == 'fault':
            line = program.count('\n', 0, program.index(at)) + 1
            open(path + '.expected', 'w', encoding='utf-8').write(f'{out}fault: {fault} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    for name, why, body, at, message, nth in R:
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-refused-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
        n += 1
    for name, why, body, env in L:
        head = f'# env: {env}\n' if env else ''
        open(f't/{n}-{name}.pl', 'w', encoding='utf-8').write(f'{head}# {why}\n' + body)
        n += 1
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)

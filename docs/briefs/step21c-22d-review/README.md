# Review of the proposals for 21c and 22d

A reader who did not write them (Fable 5.2, 2026-12-04), given the two
proposals in `docs/PLAN.md` and perl 5.42.0 (`/opt/perl-5.42/bin/perl`,
x86_64-linux, glibc, run as root and, for `-r -w -x`, under `setpriv`).
Every output below is pasted from a run. The probes are in `probes/`.

The proposal's text was read at the start of the session. While the
review ran, the working tree held a build in progress (`runtime/dir.c`,
`runtime/date.c`, the compiler's passes); where it could run a probe I
ran it, and say so as "the build as it stood". One line of the text
changed meanwhile (finding 6).

Counts: 6 WRONG (1 to 5 stand; 6 was mended in the text during the
review), 1 WRONG of the build only (7), 7 ambiguities, and what held.

## WRONG

### 1. `floor` and `ceil` of 10^15 and up: perl prints a float, an Int prints digits (D410)

    use v5.42;
    say floor(1e15);
    say floor(1000000000000000);
    say ceil(4503599627370495.5);
    say floor(9007199254740991);
    say "n=" . floor(2e15);

perl (`probes/floor-big.pl`), exit 0, no warning:

    1e+15
    1e+15
    4.5035996273705e+15
    9.00719925474099e+15
    n=2e+15

The proposal: "A whole result below 2^53 is an Int, as `abs`'s is
(D201)". The build as it stood prints `1000000000000000`,
`1000000000000000`, `4503599627370496`, `9007199254740991`,
`n=2000000000000000`, exit 0. WRONG.

Why: perl's `floor` and `ceil` give a float always
(`probes/floor-kinds.pl`: NOK and never IOK, for every argument, an
integer's too), where `abs` and `int` give an integer. A whole float
prints as digits below 10^15 and in `%.15g` from there. And it is the
float that "prints two ways" (`my $f = floor(1e15); say $f; my $g = $f
+ 1; say $f;` prints `1e+15` then `1000000000000000`), which the
runtime already faults for a Num of that size.

Rule: a whole result **below 10^15** in magnitude is an Int (nothing
perl prints or computes tells it from the float: `+ - * / % ** x << |
~ ++ sprintf` were run on both, `held` below); from 10^15 on it is the
Num, with the fault a whole Num of that size already has when printed.
An Int argument is no exception: `floor(1000000000000000)` is `1e+15`.

### 2. The first `localtime` of a run can set perl's errno (D405, D408)

    use v5.42;
    my @t = localtime(0);
    say "hour $t[2]";
    die "stop\n";

perl (`probes/localtime-errno.pl`):

    TZ=UTC                         hour 0    stop   exit 255
    TZ='EST5EDT,M3.2.0,M11.1.0'    hour 19   stop   exit 2
    TZ='EST5'                      hour 19   stop   exit 2
    TZ=''                          hour 0    stop   exit 2

The build as it stood, `TZ='EST5EDT,M3.2.0,M11.1.0'`: `hour 19`,
`stop`, exit 255. WRONG, and with the proposal's own form of a test of
another zone.

Why: glibc's `tzset` tries to open `/usr/share/zoneinfo/EST5EDT,M3...`
before it reads the value as a POSIX rule (`strace`: `openat(...,
"/usr/share/zoneinfo/EST5", ...) = -1 ENOENT`), and leaves ENOENT in
errno. The first `localtime` only; `gmtime` never. With `$! = 77`
before each call (`probes/errno-after-success.pl`), `localtime` left 2
for `TZ` a POSIX rule, empty, or a zone with no file, and 77 for `UTC`,
`America/New_York` and `TZ` unset. So it also turns on whether the
machine has the zone's file: a machine with no `/usr/share/zoneinfo`
would have it for `TZ=UTC` too.

It reaches `$!` as well (`probes/localtime-errno2.pl`): after `open`
of a directory for writing has failed, `localtime(0)`, then `"$!"`:
perl says `Is a directory` under `TZ=UTC` and `No such file or
directory` under the POSIX rule. D405 lets `$!` be read there ("the
last call to set errno failed").

Rule (agreeing with perl): the runtime's `localtime` sets C's errno to
perl's before `tzset(); localtime_r(...)` and takes it back after, as
`open` already keeps what `isatty` leaves (D272); the same C library
then gives the same number. And `$!` after a `localtime` that moved
errno is D273's fault (no call of the program's failed). Or, simpler
and loud: do the `tzset` as the program starts, where perl has not,
and fault an uncaught `die` and a `$!` after the first `localtime`
unless errno is found unchanged. D405's sentence "one that works
leaves it as it was" is false for `localtime` and should say so.

### 3. A handle held only by a cycle is never closed by perl; `-s` and `-z` after a collection see what perl has not written (D402; and D276 as built)

    use v5.42;
    sub w {
        open(my $fh, '>', "cyc.txt") or die "open\n";
        my $h = { fh => $fh };
        $h->{self} = $h;
        print {$fh} "hello";
        return;
    }
    w();
    my $n = -s "cyc.txt";
    say "size $n";
    say -z "cyc.txt" ? "empty" : "not empty";

perl (`probes/cycle-size.pl`), exit 0:

    size 0
    empty

The build as it stood: `size 5`, `not empty`, exit 0. WRONG.

Why: D402 faults `-s` "after a collection has closed every handle
nothing holds", on D276's ground that perl "frees a handle the moment
its last reference goes". perl counts references; a cycle is never
freed, so its handle stays open and its 5 bytes stay in perl's buffer
until the program ends. The collector frees the cycle and closes the
file.

**This is in 21b as built, without 21c** (`probes/cycle-read.pl`: the
same `w()`, then `open(my $in, '<', ...)` and a line read): perl
`read nothing`, the compiler at this commit `read [hello]`, exit 0
both. 21c gives it two more doors.

Rule: the collection may close such a handle, but it cannot say perl
closed it. So: `-s`, `-z` (and D276's `open`) of a file that a handle
**dropped without `close`** had open for writing is a fault (`close`
it first), whether or not a collection has since closed it; the
runtime remembers the file (device and number) of each write handle
it closed by collecting. Too strict for a handle perl did free at the
drop, and loud. Or: keep today's rule and fault only when the
collected handle was reached through a cycle, if the collector can
tell; I doubt it can.

### 4. `-s` and `-z` of the file stdout is writing to (D402)

    use v5.42;
    print "x" x 5000, "\n";
    my $n = -s "/dev/stdout";
    say "size ", $n;
    say "empty" if -z "out";

Run as `prog > out` (`probes/buf-stdout.pl`). perl: the file ends

    size 0
    empty

The build as it stood: `size 4096` and no `empty`. WRONG.

Why: D402 looks only at the files the program opened. Stdout sent to
a file is a file the program has open for writing too; perl holds
8192 bytes back, C's stdio 4096 here. (Under the tests stdout is a
pipe, whose size is 0 to both, so no golden test would see it.)
21b has the same hole: `print "x" x 5000, "\n"; open(my $i, '<',
"/dev/stdout")` and a line read gives undef to perl and 4096
characters to the compiler at this commit.

Rule: D402's and D276's "a file the program has open for writing"
counts descriptors 1 and 2 when they are plain files (their device
and number, taken as the program starts): `-s`, `-z` and `open` of
that file are the same fault.

### 5. A file test that fails on a name ending in a newline warns (D401)

    use v5.42;
    my $name = "nope\n";
    if (-e $name) { say "yes" } else { say "no" }
    say defined(-d "\n") ? "d" : "undef";
    say defined(-s "a\nb") ? "d" : "undef";

perl (`probes/stat-newline.pl`), exit 0:

    Unsuccessful stat on filename containing newline at stat-newline.pl line 4.
    Unsuccessful stat on filename containing newline at stat-newline.pl line 5.
    no
    undef
    undef

The proposal gives undef in silence (the build as it stood: `no`,
`undef`, `undef`, nothing on stderr). Stderr differs, and this is the
line read and not chomped, the mistake the warning is for. All eight
tests warn; `unlink`, `rename`, `rmdir`, `mkdir`, `opendir` and a
three-argument `open` of such a name do not (run). A newline that is
not last does not.

Rule (D277's: what perl warns of is a fault): a file test whose `stat`
fails on a name that ends in a newline is the fault `a file test of a
name that ends in a newline`. When the file is there (`open(my $o,
'>', "nl\n")` first) perl is silent and gives 1.

### 6. `-s` of an empty file is 0, not the empty string (D401) — mended in the text during the review

The text as first read: "`-s` gives the size in bytes, an Int, the
empty string for a file of none."

    $ perl -e 'my $v = -s "empty"; print "[$v]\n"; print((-s "empty") ? "T" : "F", "\n");'
    [0]
    F

An integer 0 (IOK only), also for a FIFO and `/dev/null`; `-z` is the
one that gives `1` and `""`. The text now says "0 for a file of none
(T978)" and the build as it stood prints `[0]`. Nothing to do; kept
here so that the test is not lost: `say "[" . -s "empty" . "]"`.

### 7. (the build only) `-r -w -x` for a user in more than 256 groups

`runtime/dir.c`'s `file_may` asks `getgroups(256, ...)`, which fails
(-1, EINVAL) when the process has more, and then no group matches.
`probes/perm.pl` under `setpriv --reuid=65534 --regid=1
--groups=20000,...,20299,12345`, a file of group 12345 and mode 070:
perl `sgfile r=[1] w=[1] x=[1]`, the build `sgfile r=[] w=[] x=[]`.
The proposal's words ("the program's user and groups") are right;
ask `getgroups(0, NULL)` for the count first, or fault when it fails.

## Ambiguous: an implementer could go WRONG

### A1. Which loop tests of a `readdir` are tested with `defined` (D404)

The proposal names `while (... = readdir)` and `for (;;)` and cites
D212 alone. perl rewrites more, and warns of others
(`probes/readdir-zero.pl`, a directory holding one file called `0`;
`perl -MO=Deparse` shows `defined(...)` in each of the first seven):

    modifier while: 3          $n++ while $f = readdir($d);
    do-while: 4                do { $n++ } while ($f = readdir($d));
    constant &&: 3             while (1 && ($f = readdir($d))) { }
    element: 3                 while ($h{x} = readdir($d)) { }
    for(;;): 3
    trailing comma: 3          while ($f = readdir($d), ) { }
    bare (sets $_): 3          while (readdir($d)) { }
    scalar(): stopped early    while ($f = scalar(readdir($d))) { }   truth
    && 1: stopped early        while (($f = readdir($d)) && 1) { }    truth, and warns

and `if ($f = readdir($d)) { ... }` with no `else`, `unless`, `... if
$f = readdir($d);`, `($f = readdir($d)) && ...`, `|| ...` warn `Value
of readdir() operator can be "0"; test with defined()` exactly where
T518 found `<STDIN>` to (with an `else`, under `!`, in `? :`, before
`//`: silent; all run). `until ($f = readdir($d))` is not rewritten.

Rule: say that **D212, D213 and D222 (T518, T519) hold of `readdir`
word for word, as D281 says of `<$fh>`**, and that `scalar(readdir
(...))` is not a `readdir` for this. The build as it stood refuses the
modifier, the constant and the `if`; it takes the do-while (4) and the
element (3) and agrees. Tests for each line above, with the file `0`.

### A2. Where a file test with no operand is of `$_` (D400)

"With nothing where its operand would be, and the expression ending
there" does not say what ends it. perl, `$_ = "f"`, 5 bytes
(`probes/default-operand.pl`, each line run alone):

    of $_, then the operator:  -s . "x" (5x)   -s >> 1 (2)   -s == 5   -s // 2 (5)
                               -s ? 1 : 2   -s =~ /5/   -s lt 1   -s || 1   -s && 1
                               -s , 1   -s .. 6   -s | 1   -s ^ 1   -s > 1   -s >= 1
                               -s != 1   -s and 1   -s if ...   -s for ...   ) ] } ;
    the operator begins the operand:
        -s + 1 and -s - 1   undef, of the files "1" and "-1", and warns "ambiguous"
        -s .5               undef, of ".5"
        -s * 2              undef, "-s on unopened filehandle 2"
        -s % 2   -s [0]   -s !1   -s not 1   -s \ 5   -s ~ 5      undef
        -s & 1              dies: Undefined subroutine &main::1
    does not compile:  -s < 9   -s <=> 3   -s / 2   -s x 2   -s ** 2   -s << 1   -s ++

Two traps for a parser that puts `$_` in and reads on: `-s . "x"` is
`(-s $_) . "x"`, where `-s $f . "x"` is `-s($f . "x")`; and `-s // 2`
is defined-or though `-s / 2` starts a pattern. Rule: D207's for
`rand` (T485, T488) with this list, `$_` only where an expression ends
or before an operator of the first group, refused before every other.
The build as it stood refuses `-s . "x"` ("perl may read on"), which
is safe.

The same for `gmtime` and `localtime` with no argument (D407 says
only "with no argument, of `time`"): `gmtime + 1` is `gmtime(+1)`
(`Thu Jan  1 00:00:01 1970`, and warns), `gmtime - 1` likewise,
`gmtime % 2` and `gmtime * 2` are of 0 (`Thu Jan  1 00:00:00 1970`),
`gmtime [0]` is of an address (`Mon Feb 29 13:38:16 3008732`),
`gmtime & 2` dies, `gmtime // 5`, `< 5`, `/ 2`, `x 2`, `** 2`, `<=> 2`
do not compile (so `//` differs from the file test's); `gmtime . "x"`,
`? :`, `==`, `=~`, `||`, `&&`, `lt`, `eq`, `|`, `,` are of now. The
build refuses `+`, `-`, `.` by name.

### A3. What may follow a file test's closing bracket (D400)

"Anything that binds tighter than a named unary operator" must be
read to include what is no operator: `-s($f)[0]` is `-s (($f)[0])`
(5), `-e($f)->[0]` dies (`Can't use string ("f") as an ARRAY ref`),
and `=~`, `!~`, `**`, `x`, `<<`, `>>`, `.` all join the operand
(`-s($f) =~ /5/ ? "y" : "n"` is `n`; `-s($f) x 2` is the size of
`ff`). A list in the brackets is perl's comma: `-s("f", "ff")` is of
`ff` (2, and warns `Useless use of a constant`), `-s(@r)` is of the
count. Rule: after the bracket only what binds looser (`< > <= >= lt
gt le ge == != <=> eq ne cmp & | ^ && || // .. ? : = , and or not
xor`), a closing bracket or the statement's end; one value in the
brackets. The build refuses `-s($f)[0]`.

### A4. `localtime` is bounded by its argument, not by the year it gives (D408)

"From the year 0 through the year 9999 ... the same" for `localtime`.
perl, within the argument's bounds:

    TZ='EST5EDT,M3.2.0,M11.1.0'  localtime(-62167219200)  Fri Dec 31 19:00:00 -1      0,0,19,31,11,-1901,5,364,0
    TZ='XXX-14'                  localtime(253402300799)  Sat Jan  1 13:59:59 10000   59,59,13,1,0,8100,6,0,0
    TZ=America/New_York          localtime(-62167219200)  Fri Dec 31 19:03:58 -1

So a year of -1 and of 10000 are printed, the year with no padding
(`Sat Jan  1 00:00:00 0`). The claim "by the C library's
`localtime_r`, as perl's is within those years" holds exactly for the
*argument's* bounds: `time64.c` uses the system's `localtime` for
`LOCALTIME_MIN <= t` (`perl -V:sLOCALTIME_min` is `-62167219200`,
`sLOCALTIME_max` `67768036191676799`) and maps to a "safe year" only
below. Say that the bound is the argument's (the year in UTC), and
that the ninth number is `tm_isdst` for `localtime` (1 at
`localtime(1741503600)` under the EST rule), where "the same" as
`gmtime` reads as 0. The build as it stood agrees on all four.

### A5. `readdir` must read as the C library does, not at `opendir` (D404)

    mkdir("live"); opendir(my $h, "live"); open(my $o, '>', "live/new"); close($o);
    my @n = sort(readdir($h)); say "@n";

perl (`probes/readdir-live.pl`): `. .. new`. And a file removed
between `opendir` and the first `readdir` is not listed; one removed
after the first `readdir` still is (the library's buffer); `rmdir` of
the open directory and then `readdir` gives nothing, not even `.`. A
runtime that lists the directory at `opendir` would differ. Say "each
`readdir` is the C library's `readdir`". The build does.

### A6. D402's "a file the program has open" is the file, not the name

    open(my $o, '>', "a") or die; print {$o} "hello";
    rename("a", "b") or die;
    say "b: ", -s "b";      # perl: 0
    print {$o} "x" x 9000;
    say "b: ", -s "b";      # perl: 8192

(`probes/buf-rename.pl`; `-s "./a"` and `-s "../dir/a"` in
`probes/buf-link.pl` are 0 to perl while 5 bytes wait.) D402 must
test the device and number, as D276 does; it does not say. The build
does (`file_written`).

### A7. What a file test's "empty string" is, and `mkdir`'s mode

- The no of a file test is perl's false (`!1`): `(-d "f") + 1` is 1
  with no warning. The plain string `""` there would be D40's fault.
  The build gives the false value.
- perl's `mkdir("m", -1)` and `mkdir("m", 493.9)` both give 1 in
  silence; the proposal faults "otherwise" than an Int, and should
  say a negative Int is a fault too (the build: 0 to 07777).
- `unlink` of a directory is EISDIR to perl because perl asks
  `lstat` first; a name that is not there is `lstat`'s ENOENT. On a
  Mac the system's `unlink` would say EPERM. The build asks first.

## Held

- **`-e` in a hash's braces and before `=>`**: `$h{-e}`, `$h{ -e }`,
  `(-e => 1)` are the string `-e` to perl; the compiler refuses the
  first two today by name and the proposal keeps `=>`.
- **`-x $y` and `x`, `-s` and `s///`, `-y`**: `-x $y ? 1 : 0` is a
  test; `- s $x` and `-\ns $x` are a substitution to perl (`Substitution
  pattern not terminated`) and refused by the compiler; `-s/X/Y/` does
  not compile in perl; `-y "f"` is a `y///` (`Transliteration
  replacement not terminated`); `-sf` and `-s_` are strings (`-sf`),
  and the proposal's "no letter, digit or underscore after" covers them.
- **`$x -e $y`, `5 -e`, `$a[$i -e "f"]`, `say $x -s "f"`**: syntax
  errors or `$x` taken for a handle in perl; refused.
- **Operands**: `-e "a" x 2`, `-s $f . "f"`, `-s $x - 1`, `-s $x -1`,
  `-s lc "F" . "F"`, `-s f() . "f"`, `-s -$x`, `-s !$x`, `-s $x++`,
  `-s $f > 3`, `-s $f < 3`, `-s $f == 5`, `-s\n$x`, `2*-s $x`,
  `"a" . -s $x`, `-e -1` (of the file `-1`): each is "everything
  that binds tighter", run.
- **Values**: `1` / false / undef over 29 names (`f`, an empty file, a
  directory, `d/`, `f/` (ENOTDIR), `""` (ENOENT), `.`, `/`, a dangling
  link, a FIFO, `/dev/null`, a mode of 000, 300 and 5000 `x`s
  (ENAMETOOLONG), numbers for names), as root and as `nobody`.
- **`-r -w -x` ported**: `probes/perm.pl`, 23 files, perl against the
  build under six users (root; nobody; nobody with other groups; a
  uid owning nothing; real nobody and effective root; the reverse):
  the same, but for finding 7.
- **errno after a call that works**: `probes/errno-after-success.pl`,
  `$! = 77` before each of 78 calls. Every file test, `mkdir`,
  `rmdir`, `rename`, `unlink`, `opendir`, `readdir` (at the end too,
  twice, and in a list), `closedir`, `sleep`, `gmtime`, `floor`,
  `ceil` left 77; each failure set the system's number. Only
  `localtime` moved it (finding 2). `die "no file\n" unless -e
  "nope";` exits 2 in perl and in the build.
- **Buffering** (`probes/buf-*.pl`): `-e` and `-f` of a file being
  written; a handle dropped in a sub and then `-s` (5, 9000, 9002: a
  collection must close it, and D402 says so); `unlink` then a new
  file of the same name; `rmdir` after `unlink` of a file still open;
  `readdir` of files whose handles were dropped; a file open for
  reading, or for appending before any write. All covered by D402 as
  written, given A6, but for findings 3 and 4.
- **One handle, a file's or a directory's**: perl dies of both
  (`Cannot open $h as a dirhandle: it is already open as a
  filehandle`); after `close` or `closedir` the other opens. `<$h>`,
  `eof`, `print`, `close` of a directory's handle and `readdir`,
  `closedir` of a file's warn or answer in silence in perl: faults.
  A failed `opendir` on an open one leaves it shut.
- **`readdir`'s context**: `my ($a, $b) = readdir` takes all; `my $n
  = () = readdir`; `say sort(readdir($d))`; `(k => readdir($d))`;
  `[readdir($d)]`; `for (readdir($d))`; `(cond ? readdir($d) : ())`;
  `readdir($d) || "x"` one name; `sub f { return readdir($d) } my $x
  = f();` is one name to perl and the fault `f returned a list where
  one value is wanted` in the language, always (run with `<STDIN>` on
  the compiler at this commit: it faults whatever the list holds).
- **Names past ASCII from `readdir`**: bytes as characters (`café` is
  5: 99.97.102.195.169), and under `use open` they print encoded
  again, as characters would.
- **`gmtime`**: `-1.9`, `-0.5`, `1.9`, `"1e3"`, `" 12 "`,
  `253402300799.9`, `-62167219200.5` (perl floors: year -1), the two
  edges and one past each, 29 Feb 2000 and 2004; the string, the list
  and every place a context arises (some forty shapes, perl against
  the build: the same, or a refusal, or a fault).
- **The year is perl's only float of the nine** (`mPUSHn(tm_year)`;
  NOK where the other eight are IOK): some twenty operations on it against the
  integer 70 and 8099 (`+ - * ** % / ~ << | x ++ sprintf`, at 2^63's
  edge) print the same. An Int is safe.
- **`localtime` and DST** under `EST5EDT,M3.2.0,M11.1.0`: the second
  before and at both switches of 2025, `-1.5`, a fraction; perl's is
  the system's `localtime` there.
- **`sleep`**: `0`, `0.9` (0), `1.9` (1), `"1"`, `-0.0`; `-1` and
  `"inf"` warn `sleep() with negative argument` and give 0 (a fault);
  `4294967297` sleeps one second and gives 1 (a fault from 2^31);
  `sleep 1 > 5`, `sleep 0 . "x"`, `sleep(0) + 5`; an integer always.
- **`floor` and `ceil` below 10^15**, the minus zero (`say ceil(-0.5)`
  is `0`; `sprintf("%g")` `-0`; `atan2(0, ceil(-0.5))` pi, which the
  runtime faults for a Num of minus zero already), `"inf"`, `"nan"`,
  `1e300`, an Int past 2^53 (`9.00719925474099e+15`); `floor`, `floor()`
  and `floor(1, 2)` do not compile; `sub floor` is refused today
  (perl warns `Subroutine floor redefined`).
- **`sub` named for a new word** (`sleep`, `gmtime`, `unlink`,
  `readdir`): refused today, "perl has a meaning of its own".

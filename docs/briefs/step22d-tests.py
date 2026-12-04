#!/usr/bin/env python3
# Writes step 22d's golden tests (gmtime, localtime, sleep, floor, ceil;
# D407 to D412) from tables written by hand. A `same` test's .expected is
# perl's (`make oracle`); a `fault` test's is worked out here; a `refused`
# test's from the text the message points at. Nothing here asks the
# compiler. What perl does with each is from the probes of 2026-12-04
# (TRAPS T976 to T990).
#
#     python3 docs/briefs/step22d-tests.py 7250
#
# perl's clock is the machine's and the program's is the virtual one
# (D206): no `same` test prints a date of `time`, only its shape.
import sys

T = []
def t(name, kind, why, body, out='', fault=None, at=None, env=None):
    T.append((name, kind, why, body, out, fault, at, env))

R = []
def r(name, why, body, at, message, nth=1):
    R.append((name, why, body, at, message, nth))

V = 'use v5.42;\n'
EASTERN = 'TZ=EST5EDT,M3.2.0,M11.1.0'
INDIA = 'TZ=IST-5:30'
TIMES = [0, 1, -1, 59, 60, 3599, 3600, 86399, 86400, -86400, 951782400, 951868799, 951868800, 1078099199, 4107542400, -2203891200, 1800000000,
         1772953199, 1772953200, 1793512799, 1793512800, 253402300799, -62167219200, 32503680000, -30610224000, 1e9, 2e9, 4e9]
SHOW = 'sub show($t) {\n    my @p = gmtime($t);\n    say "$t: @p | ", scalar(gmtime($t));\n    return 1;\n}\n'
LOCAL = 'sub show($t) {\n    my @p = localtime($t);\n    say "$t: @p | ", scalar(localtime($t));\n    return 1;\n}\n'
EACH = ''.join(f'show({x:.0f});\n' if isinstance(x, float) else f'show({x});\n' for x in TIMES)

t('gmtime-values', 'same', 'D407: the nine numbers and the string, of the epoch, a leap day, the turn of a century that is no leap year, the first and the last second there is.',
  V + SHOW + EACH)
t('gmtime-arguments', 'same', 'D407, T981: a Num is cut down to the whole number below it; a string that is a number; an expression.',
  V + 'say scalar(gmtime(1.9));\nsay scalar(gmtime(-1.9));\nsay scalar(gmtime(-0.5));\nsay scalar(gmtime(0.999));\nsay scalar(gmtime("86400"));\nsay scalar(gmtime("1e3"));\nsay scalar(gmtime(86400 * 365.25));\nsay scalar(gmtime(2 ** 31));\nsay scalar(gmtime(-(2 ** 31)));\nsay scalar(gmtime(1e10));\nmy $day = 86400;\nsay scalar(gmtime($day * 31 + 3600 * 5 + 61));\nsay scalar gmtime $day;\nsay scalar gmtime 0;\nmy @p = gmtime 1.5 + 1.5;\nsay "@p";\n')
t('gmtime-context', 'same', 'D407: its string where one value is wanted, its numbers where a list is.',
  V + 'my $s = gmtime(0);\nsay $s;\nmy @l = gmtime(0);\nsay scalar(@l);\nmy ($sec, $min, $hour, $mday, $mon, $year, $wday, $yday, $isdst) = gmtime(951827696);\nsay "$year $mon $mday $hour $min $sec $wday $yday $isdst";\nmy ($only) = gmtime(59);\nsay $only;\nsay((gmtime(0))[5]);\nsay join("-", (gmtime(951827696))[5, 4, 3]);\nsay "at " . gmtime(0);\nsay gmtime(0) . " exactly";\n'
  'my %h = (when => scalar(gmtime(0)), n => 1);\nsay $h{when};\nmy @two = (scalar(gmtime(0)), scalar gmtime(60));\nsay scalar(@two);\nsay for gmtime(3661);\nsay join(",", gmtime(3661));\nsay join(",", map { $_ * 2 } gmtime(3661));\nmy $r = [gmtime(0)];\nsay scalar(@$r);\nsay length(gmtime(0));\nsay gmtime(0) eq "Thu Jan  1 00:00:00 1970" ? "eq" : "ne";\nsay gmtime(0) ? "true" : "false";\nmy $t = 0 ? gmtime(0) : gmtime(86400);\nsay $t;\n'
  'sub parts($t) {\n    return gmtime($t);\n}\nmy @p = parts(86400);\nsay "@p";\nsub text($t) {\n    return scalar(gmtime($t));\n}\nmy $text = text(86400);\nsay $text;\n')
t('gmtime-of-now', 'same', 'D407, D206: with no argument, of time: its shape, which is all a test can say of it.',
  V + 'my @now = gmtime;\nsay scalar(@now);\nmy @too = gmtime();\nsay scalar(@too);\nmy $s = gmtime;\nsay length($s) >= 24 ? "a date" : "short";\nmy $u = gmtime();\nsay $u eq gmtime(time) ? "of time" : "of another time";\nsay $now[5] >= 126 ? "this century" : "long ago";\nmy @l = localtime;\nsay scalar(@l);\nmy $ls = localtime;\nsay length($ls) >= 24 ? "a date" : "short";\nsay scalar(localtime) eq localtime(time) ? "of time" : "of another time";\nsay scalar(gmtime) eq scalar(gmtime(time)) ? "of time" : "of another time";\n')
t('localtime-utc', 'same', 'D408: with the tests\' TZ=UTC, localtime is gmtime.',
  V + LOCAL + EACH + 'say scalar(localtime(0)) eq scalar(gmtime(0)) ? "utc" : "elsewhere";\n')
t('localtime-eastern', 'same', 'D408: a zone west of UTC that changes its clocks, by a POSIX rule: each side of both changes of 2026, and the first and last second.',
  V + LOCAL + EACH + 'my @summer = localtime(1783000000);\nmy @winter = localtime(1800000000);\nsay "$summer[8] $winter[8]";\nsay scalar localtime 1783000000;\n', env=EASTERN)
t('localtime-india', 'same', 'D408: a zone east of UTC by hours and a half, with no change of clocks.',
  V + LOCAL + EACH, env=INDIA)
t('localtime-context', 'same', 'D408: localtime\'s string and its numbers, by where it stands, as gmtime\'s.',
  V + 'my $s = localtime(0);\nsay $s;\nmy ($sec, $min, $hour) = localtime(3661);\nsay "$hour:$min:$sec";\nsay((localtime(0))[2]);\nsay "at " . localtime(86400);\nmy @l = (scalar(localtime(0)), scalar localtime(60));\nsay scalar(@l);\nsay join(",", localtime(1783000000));\nsub parts($t) {\n    return localtime($t);\n}\nmy @p = parts(0);\nsay "@p";\n', env=EASTERN)
t('date-program', 'same', 'Step 22d: dates a program writes: ISO 8601 from the numbers, the day of the week, days between two times, the days of a month.',
  V + 'my @DAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday");\nsub iso($t) {\n    my ($sec, $min, $hour, $mday, $mon, $year) = gmtime($t);\n    return sprintf("%04d-%02d-%02dT%02d:%02d:%02dZ", $year + 1900, $mon + 1, $mday, $hour, $min, $sec);\n}\nsub weekday($t) {\n    return $DAYS[(gmtime($t))[6]];\n}\nsub days_between($from, $to) {\n    return floor(($to - $from) / 86400);\n}\n'
  'for my $t (0, 951827696, 1800000000, 4102444799) {\n    say iso($t), " ", weekday($t);\n}\nsay days_between(0, 1800000000);\nsay days_between(1800000000, 0);\nsay ceil((1800000000 - 951827696) / 86400 / 7), " weeks";\nmy $t = 1798761600;\nmy @month;\nwhile ((gmtime($t))[4] == 0) {\n    push @month, (gmtime($t))[3];\n    $t += 86400;\n}\nsay scalar(@month), " days: $month[0] to $month[-1]";\nmy ($y, $yday) = (gmtime(1800000000))[5, 7];\nsay "day ", $yday + 1, " of ", $y + 1900;\n')

t('localtime-errno', 'warns', 'D408, T988: the C library looks for a file of the zone the first time, and what that leaves in errno an uncaught die exits with: 2.',
  V + 'my @p = localtime(0);\nsay scalar(@p);\ndie "stopped\\n";\n', env=EASTERN)
t('localtime-errno-utc', 'dies', 'D408, T988: and with the zone the tests have, whatever the C library leaves.',
  V + 'my $s = localtime(0);\nsay $s;\nmy @g = gmtime(0);\ndie "stopped\\n";\n')

# ---- sleep (D409)
t('sleep-values', 'same', 'D409: the whole seconds; a Num cut; a statement alone; time after it.',
  V + 'say sleep(0);\nsay sleep 0;\nsay sleep(0.9);\nsay sleep("0");\nsleep(0);\nsleep 0;\nmy $r = sleep(0) + 5;\nsay $r;\nsay sleep(0) ? "slept" : "none";\nmy $before = time;\nmy $slept = sleep(1);\nsay $slept >= 1 ? "a second" : "less";\nsay time - $before >= 1 ? "moved" : "still";\nsay time - $before == $slept ? "by what it gave" : "by more";\nsleep 0 if 1;\nsay "done";\n')

# ---- floor and ceil (D410)
NUMS = ['2.5', '-2.5', '2', '-2', '0', '0.5', '0.999', '1e-300', '7.000001', '-7.000001', '999999999999998.5', '1e17', '-1e17', '9007199254740992', '9007199254740993',
        '9223372036854775807', '-9223372036854775807', '4611686018427387904', '1.5e300', '"3.2"', '"-3.2"', '"1e3"', '" 12 "', '"0x10"', '1/3', '-1/3', '10/2', '2**0.5', '-(2**0.5)']
t('floor-ceil-values', 'same', 'D410: the C library\'s, of the argument as a double: an Int past 2^53 loses its last digits, as in perl.',
  V + ''.join(f'say floor({x}), " ", ceil({x});\n' for x in NUMS if x not in ('" 12 "', '"0x10"')))
t('floor-ceil-as-numbers', 'same', 'D410, D35: a whole result below 2^53 is an integer to what follows it: sums at the edge of 64 bits, %, x, a subscript, a range, sprintf.',
  V + 'say floor(0.5) + 9223372036854775807;\nsay ceil(0.5) + 9223372036854775806;\nsay floor(2.5) * 4611686018427387903;\nsay floor(7.9) % 3;\nsay ceil(-7.9) % 3;\nsay "ab" x ceil(2.1);\nmy @a = (10, 20, 30);\nsay $a[floor(1.9)];\nsay $a[ceil(-1.5)];\nsay join(",", floor(1.5) .. ceil(3.5));\nsay sprintf("%d %s %.2f %5d|", floor(2.5), ceil(2.5), floor(-2.5), ceil(1e3 + 0.5));\nsay floor(2.5) == 2 ? "eq" : "ne";\nsay floor(1e17) == 1e17 ? "eq" : "ne";\nsay floor(2.5) . ceil(2.5);\nsay floor(1e17) + 1;\nsay ceil(9007199254740991.0) + 1;\nsay floor(2.5) ** 62;\nsay floor(2.5) << 3;\nsay floor(5.5) / 2;\nsay floor(floor(5.5) / 2);\nsay ceil(ceil(5.5) / 2);\nsay floor(-0.5) + ceil(0.5);\nsay abs(floor(-2.5)), int(ceil(2.5));\n')
t('floor-ceil-operand', 'same', 'D410: named unary operators: the operand is all that binds tighter, and brackets end it.',
  V + 'say floor 2.5 + 1;\nsay ceil 1.2 . "5";\nsay ceil(1.2) + 1;\nsay floor(2.5) . "x";\nsay floor 7 / 2;\nsay ceil 7 / 2, "|", floor -7 / 2;\nsay floor 2.5 > 2 ? "more" : "not more";\nmy @r = map { floor($_ / 2) } 1 .. 6;\nsay "@r";\nmy @c = map { ceil $_ / 2 } 1 .. 6;\nsay "@c";\nsay floor(2.5), ceil(2.5);\nsay -floor(2.5), -ceil(-2.5);\nsay !floor(0.5) ? "zero" : "not";\n')
t('floor-ceil-typed', 'same', 'D410, D368: what they give is a Num, an Int where it is whole; sleep gives an Int.',
  V + 'my Num $f = floor(2.5);\nmy Num $c = ceil(1e17 + 0.5);\nmy Int $s = sleep(0);\nmy Num $big = floor(1e300);\nsay "$f $c $s $big";\nsub half(Int $n) returns Num {\n    return floor($n / 2);\n}\nsay half(7);\n')

# ---- faults
RANGE = '{} of a time outside the years 0 to 9999'
t('gmtime-fault-after', 'fault', 'D407: the first second of the year 10000; perl says Sat Jan  1 00:00:00 10000.',
  V + 'say scalar(gmtime(253402300799));\nsay scalar(gmtime(253402300800));\n', out='Fri Dec 31 23:59:59 9999\n', fault=RANGE.format('gmtime'), at='say scalar(gmtime(253402300800')
t('gmtime-fault-before', 'fault', 'D407: the last second before the year 0; perl says Fri Dec 31 23:59:59 -1.',
  V + 'my @p = gmtime(-62167219201);\nsay "@p";\n', fault=RANGE.format('gmtime'), at='my @p')
t('gmtime-fault-far', 'fault', 'D407, T985: a Num far beyond; perl warns, gmtime(1e+30) too large, and gives undef.',
  V + 'my $s = gmtime(1e30);\nsay defined($s) ? $s : "undef";\n', fault=RANGE.format('gmtime'), at='my $s')
t('gmtime-fault-int-max', 'fault', 'D407, T985: the greatest Int; perl warns and gives undef.',
  V + 'my $s = gmtime(9223372036854775807);\nsay defined($s) ? $s : "undef";\n', fault=RANGE.format('gmtime'), at='my $s')
t('gmtime-fault-list-far', 'fault', 'D407: where a list is wanted too; perl warns and gives no values.',
  V + 'my @p = gmtime(-1e30);\nsay scalar(@p);\n', fault=RANGE.format('gmtime'), at='my @p')
t('localtime-fault-after', 'fault', 'D408: the same bounds, on the time and not on the zone\'s year; perl says a date in the year 10000.',
  V + 'say scalar(localtime(253402300799));\nsay scalar(localtime(253402300800));\n', out='Fri Dec 31 23:59:59 9999\n', fault=RANGE.format('localtime'), at='say scalar(localtime(253402300800')
t('localtime-fault-before', 'fault', 'D408: and below; perl says a date in the year -1.',
  V + 'my @p = localtime(-62167219201);\nsay "@p";\n', fault=RANGE.format('localtime'), at='my @p')
t('floor-fault-prints-two-ways', 'fault', 'D410, T989: a whole result from 10^15 below 2^53 is a float, to perl, which prints 1e+15; the language has one way to print it and faults.',
  V + 'say floor(999999999999999.5);\nsay floor(1e15) + 0;\nsay floor(1e15);\n', out='999999999999999\n1000000000000000\n', fault='a whole float this size prints two ways in perl (add 0 to print the integer)', at='say floor(1e15);')
t('gmtime-fault-undef', 'fault', 'D407, D48: undef for a time; perl warns and takes 0.',
  V + 'my $u;\nsay scalar(gmtime($u));\n', fault='undef where a number is wanted', at='say scalar')
t('gmtime-fault-string', 'fault', 'D407, D40: a string that is no number; perl warns and takes 0.',
  V + 'my $w = "today";\nsay scalar(gmtime($w));\n', fault='not a numeric string', at='say scalar')
t('localtime-fault-reference', 'fault', 'D408, D112: a reference for a time; perl takes its address.',
  V + 'my $r = [0];\nmy @p = localtime($r);\nsay scalar(@p);\n', fault='a reference where a number is wanted', at='my @p')
t('gmtime-fault-returned-for-one', 'fault', 'D407, D18: a sub gives a gmtime back to a caller that wants one value; perl gives its string there.',
  V + 'sub parts($t) {\n    return gmtime($t);\n}\nmy @p = parts(0);\nsay scalar(@p);\nmy $s = parts(0);\nsay $s;\n', out='9\n', fault='parts returned a list where one value is wanted', at='return gmtime')
t('sleep-fault-negative', 'fault', 'D409: a time below zero; perl warns, sleep() with negative argument, and gives 0.',
  V + 'say "before";\nsay sleep(-1);\n', out='before\n', fault='sleep of a time below zero', at='say sleep')
t('sleep-fault-huge', 'fault', 'D409: 2^31 seconds, sixty-eight years; perl sleeps.',
  V + 'say sleep(2 ** 31);\n', fault='sleep of 2^31 seconds or more', at='say sleep')
t('sleep-fault-undef', 'fault', 'D409, D48: undef; perl warns and does not sleep.',
  V + 'my $u;\nsleep($u);\n', fault='undef where a number is wanted', at='sleep($u)')
t('floor-fault-undef', 'fault', 'D410, D48: undef; perl warns and says 0.',
  V + 'my $u;\nsay floor($u);\n', fault='undef where a number is wanted', at='say floor')
t('ceil-fault-string', 'fault', 'D410, D40: a string that is no number; perl warns and says 0.',
  V + 'say ceil("abc");\n', fault='not a numeric string', at='say ceil')
t('floor-fault-reference', 'fault', 'D410, D112: a reference; perl takes its address.',
  V + 'say floor([1]);\n', fault='a reference where a number is wanted', at='say floor')

# ---- refusals
BARE = "{0} before '{1}': perl takes what follows {0} for its argument; write {0}() {1} ..."
r('sleep-alone', 'perl sleeps for ever.', 'sleep;', 'sleep', 'sleep with no argument: perl sleeps for ever (D409); write sleep(N)')
r('sleep-empty-brackets', 'perl sleeps for ever.', 'sleep();', 'sleep', 'sleep needs an argument')
r('times', 'perl gives the four times of the process.', 'my @t = times;', 'times', "'times' is not in the language (D411)")
r('times-brackets', 'perl gives the four times of the process.', 'my ($user, $system) = times();', 'times', "'times' is not in the language (D411)")
r('use-integer', 'perl does its arithmetic in integers from here on.', 'use integer;\nsay 7 / 2;', 'integer', "'use integer' is not in the language")
r('floor-alone', 'perl does not compile it: Not enough arguments for builtin::floor.', 'for (1.5) {\n    say floor;\n}', 'floor', 'floor needs an argument')
r('ceil-empty', 'perl does not compile it: Not enough arguments for builtin::ceil.', 'say ceil();', 'ceil', 'ceil needs an argument')
r('gmtime-before-plus', 'perl takes + 1 for its argument: the second after the epoch.', 'my $s = gmtime + 1;', '+', 'gmtime +: perl warns that this is ambiguous: write gmtime(+...)')
r('gmtime-before-star', 'perl takes * 2 for its argument, a glob.', 'my $s = gmtime * 2;', 'gmtime', BARE.format('gmtime', '*'))
r('localtime-before-dot', 'perl does not compile it.', 'my $s = localtime . "";', 'localtime', BARE.format('localtime', '.'))
r('gmtime-statement', 'perl warns: Useless use of gmtime in void context.', 'gmtime(0);', 'gmtime', 'this statement only has a value, and nothing is done with it: perl warns that it is useless')
r('sub-named-floor', 'perl warns twice as it compiles, and calls the program\'s.', 'sub floor($x) {\n    return 1;\n}', 'floor', None)
R[:] = [x for x in R if x[4] is not None]


def write(first):
    n = first
    for name, kind, why, body, out, fault, at, env in T:
        head = ('# kind: fault\n' if kind == 'fault' else '# kind: warns\n' if kind == 'warns' else '# kind: dies\n' if kind == 'dies' else '') + (f'# env: {env}\n' if env else '')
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
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)

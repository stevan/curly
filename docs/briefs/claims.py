#!/usr/bin/env python3
"""Every statement these documents make about what perl does, as a program
and what the document says of it, run under a perl and compared.

Step 0 wrote it to rerun under perl 5.42 what had been run under 5.38.2
(`docs/PLAN.md`, step 0). It is a record and a tool, not a test: nothing in
`make test` runs it. A document that gains a "perl prints" gains a row
here, and a new perl is met by running this first:

    python3 docs/briefs/claims.py                      # $CURLY_PERL, `use v5.42;`
    python3 docs/briefs/claims.py --perl perl --old    # the machine's 5.38.2

Each row is (id, where it is said, the program, what is said). What is
said is some of:

    out      perl's stdout, exactly
    outre    a pattern perl's whole stdout matches
    err      'none' (the default): nothing on stderr. 'some': something.
             Or a pattern found in it.
    exit     0 (the default), or the status, or 'nonzero'
    compiles False: `perl -c` fails, and err is searched in what it says
    raw      True: the program is the whole file, its first line included
    csda     True: perl is run with -CSDA, its streams UTF-8, as the oracle
             ran it before D39. What is said is then said of that.
    outbytes perl's stdout, exactly, as bytes: for a claim about encoding

The program is given `use v5.42;` (with --old, `use v5.38;` and the
experimental features 5.42 has since made stable), and perl is run as the
oracle runs it: plain, one hash seed, empty stdin.
"""

import os
import shutil
import re
import subprocess
import sys
import tempfile

NEW = 'use v5.42;\n'
OLD = "use v5.38; use experimental qw(try builtin for_list);\n"

def c(id, where, code, **said):
    return (id, where, code, said)

CLASS = "use experimental 'class';\n"

CLAIMS = [
    # ---- TRAPS.md: reading and evaluating
    c('T1', 'TRAPS', 'my $total = 5; sub step() { $total += 100; return 1 } say $total + step();', out='106\n'),
    c('T2', 'TRAPS', 'my %c = (n => 0); sub inc() { $c{n}++; return $c{n} } say join ",", $c{n}, inc(), $c{n};', out='1,1,1\n'),
    c('T3', 'TRAPS', 'my $n = 0; my @s = sort { $n++; $a <=> $b } (5,3,8,1,9,2,7); say $n;', out='14\n'),
    c('T4', 'TRAPS', 'say join ",", sort { length($a) <=> length($b) } qw(bb a ccc dd e fff);', out='a,e,bb,dd,ccc,fff\n'),
    # ---- aliases
    c('T5', 'TRAPS', 'my @a=(1,2,3); for my $x (@a) { $a[0] = 9; say $x }', out='9\n2\n3\n'),
    c('T6', 'TRAPS', 'my @a=(3,1,2); for my $x (sort { $a <=> $b } @a) { $a[0]=7; $a[1]=7; $a[2]=7; say $x }', out='7\n7\n7\n'),
    c('T6-grep', 'TRAPS', 'my @a=(3,1,2); for my $x (grep { 1 } @a) { $a[0]=7; $a[1]=7; $a[2]=7; say $x }', out='7\n7\n7\n'),
    c('T6-reverse', 'TRAPS', 'my @a=(3,1,2); for my $x (reverse @a) { $a[0]=7; $a[1]=7; $a[2]=7; say $x }', out='7\n7\n7\n'),
    c('T6-slice', 'TRAPS', 'my @a=(3,1,2); for my $x (@a[0,1,2]) { $a[0]=7; $a[1]=7; $a[2]=7; say $x }', out='7\n7\n7\n'),
    c('T6-ternary', 'TRAPS', 'my @a=(3,1,2); my $c = 1; for my $x ($c ? @a : ()) { $a[0]=7; $a[1]=7; $a[2]=7; say $x }', out='7\n7\n7\n'),
    c('T6-two', 'TRAPS', 'my @a=(3,1); my @b=(2); for my $x (@a, @b) { $a[0]=7; $a[1]=7; $b[0]=7; say $x }', out='7\n7\n7\n'),
    c('T6-elements', 'TRAPS', 'my @a=(3,1); for my $x ($a[0], $a[1]) { $a[0]=7; $a[1]=7; say $x }', out='7\n7\n'),
    c('T7', 'TRAPS', 'my %h=(a=>1); for my $v (values %h) { $h{a} = 9; say $v }', out='9\n'),
    c('T7-hash', 'TRAPS', 'my %h=(a=>1); for my $v (%h) { $h{a} = 9; say $v }', out='a\n9\n'),
    c('T7-slice', 'TRAPS', 'my %h=(a=>1,b=>2); for my $v (@h{"a","b"}) { $h{a} = 9; $h{b} = 9; say $v }', out='9\n9\n'),
    c('T7-keys', 'TRAPS; D17', 'my %h=(a=>1); for my $k (keys %h) { $h{$k}++ } say $h{a};', out='2\n'),
    c('T8', 'TRAPS', 'my @a=(1,2,3); say join ",", map { $a[2] = 8; $_ } grep { 1 } @a;', out='1,2,8\n'),
    c('T9', 'TRAPS', 'my @a=("ab","cd"); for my $x (@a) { chop $x } say "@a";', out='a c\n'),
    c('T9-substr', 'TRAPS', 'my @a=("ab","cd"); for my $x (@a) { substr($x, 0, 1, "Z") } say "@a";', out='Zb Zd\n'),
    c('T9-undef', 'TRAPS', 'my @a=("ab","cd"); for my $x (@a) { undef $x } say defined $a[0] ? "kept" : "gone";', out='gone\n'),
    c('T9-list', 'TRAPS', 'my @a=("ab","cd"); for my $x (@a) { ($x) = ("q") } say "@a";', out='q q\n'),
    c('T10', 'TRAPS', 'my @a=(1,2); my @b = sort { $a = 5; 0 } @a; say "@a";', out='5 2\n'),
    c('T11', 'TRAPS; D17', 'my @a=(1,2); my @s; for my $x (@a) { push @s, sub { $x } } $a[0]=9; say $s[0]->();', out='9\n'),
    c('T12', 'TRAPS; D17', 'my @a=(1,2); my @r; for my $x (@a) { push @r, \\$x } ${$r[0]} = 7; say "@a";', out='7 2\n'),
    c('T13', 'TRAPS', 'my ($p,$q)=(1,2); for my $x ($p,$q) { $p = 7; say $x }', out='7\n2\n'),
    c('T14', 'TRAPS', 'my $x = 10; my $f = sub { $x }; for $x (1,2) { say $f->() }', out='10\n10\n'),
    c('T15', 'TRAPS', 'sub show() { say $_ } for (1..2) { show() }', out='1\n2\n'),
    # ---- context
    c('T16', 'TRAPS; D18', 'sub a() { my @a = (42); return @a } my $x = a(); say $x;', out='1\n'),
    c('T17', 'TRAPS; D18', 'my @a=(7,8,9); sub f($c) { return $c ? @a : 0 } my $v = f(1); say $v;', out='3\n'),
    c('T18', 'TRAPS', 'sub f() { my @r = (5,6,7); } my $v = f(); say $v;', out='3\n'),
    c('T19', 'TRAPS; D18', 'sub f($x) { if ($x) { "yes" } } say "[", f(0), "]";', out='[0]\n'),
    c('T20', 'TRAPS', 'sub f() { return (1,2,3) } f(); say "ok";', out='ok\n'),
    c('T21', 'TRAPS', 'my @a=(1,2,3); say "x" . @a; say -@a; say uc(@a);', out='x3\n-3\n3\n'),
    c('T22', 'TRAPS', 'my @a=("%s-%s",2,3); say sprintf(@a);', out='3\n'),
    c('T23', 'TRAPS', 'say reverse("abc"); say scalar reverse("abc");', out='abc\ncba\n'),
    # ---- parsing
    c('T24', 'TRAPS; PLAN 0', 'say 010;', out='8\n'),
    c('T24-08', 'TRAPS; PLAN 0', 'say 08;', compiles=False, err='Illegal octal digit'),
    c('T25', 'TRAPS; D15; D21; PLAN 1', 'say (1+2)*3;', out='3\n', err='some'),
    c('T26', 'TRAPS', 'my $x = 5; say $x -1;', out='', err='some', exit='nonzero'),
    c('T27', 'TRAPS; PLAN 1', 'say - -5;', out='5\n'),
    c('T27-dec', 'TRAPS; PLAN 1', 'say --5;', compiles=False, err="Can't modify constant item"),
    c('T28', 'TRAPS; D21', 'sub q($x) { return $x * 2 } say q(5);', out='5\n'),
    c('T29', 'TRAPS; D21', 'sub dbl(@x) { return map { $_ * 2 } @x } my @s = sort dbl(3,1,2); say "@s";', out='3 1 2\n'),
    c('T30', 'TRAPS; D21', 'sub f($c) { my $x = 10 if $c; $x++; return $x } say f(1); say f(0); say f(0);', out='11\n1\n2\n'),
    c('T31', 'TRAPS; D21', 'for my $i (1..3) { my $n = $i * 10; sub get() { return $n } say get(); }', out='10\n10\n10\n'),
    c('T32', 'TRAPS', 'for my $i (1..3) { { last; } say $i }', out='1\n2\n3\n'),
    c('T33', 'TRAPS', 'say 2 == 2 == 2 ? "y" : "n"; say 1 < 5 < 3 ? "y" : "n";', out='y\nn\n'),
    c('T34', 'TRAPS', 'say "cost: $$";', outre=r'cost: \d+\n'),
    c('T34-at', 'TRAPS', 'say "user@example.com";', compiles=False, err='Possible unintended interpolation'),
    # ---- numbers
    c('T35', 'TRAPS; D23; PLAN 2', 'my $x = 1e15; say $x; my $y = $x + 1; say $x;', out='1e+15\n1000000000000000\n'),
    c('T36', 'TRAPS; D23', 'say 4000000000000000/2; say 18014398509481984/2;', out='2e+15\n9007199254740992\n'),
    c('T37', 'TRAPS; D23', 'say 10**15; say 7**20; say 2**50;', out='1000000000000000\n79792266297612001\n1.12589990684262e+15\n'),
    c('T38', 'TRAPS; D23', 'say "1e16" + 1; say 1e16 + 1;', out='10000000000000001\n1e+16\n'),
    c('T39', 'TRAPS; D23', 'say 9007199254740993 == 2**53 ? "eq" : "ne";', out='eq\n'),
    c('T40', 'TRAPS', 'say -10 % 3e19;', out='3e+19\n'),
    c('T40-half', 'TRAPS', 'say 7 % 0.5;', out='', err='Illegal modulus zero', exit='nonzero'),
    c('T41', 'TRAPS', 'say join ",", "08".."11"; say join ",", "a".."e";', out='08,09,10,11\na,b,c,d,e\n'),
    c('T42', 'TRAPS', 'my ($p, $q) = ([], []); say $p <=> $q;', outre=r'-?1\n'),
    c('T43', 'TRAPS', 'my $x; my $y = $x--; say defined $y ? "[$y]" : "undef";', out='undef\n'),
    c('T43-inc', 'TRAPS', 'my $x; my $y = $x++; say defined $y ? "[$y]" : "undef";', out='[0]\n'),
    c('T43-mul', 'TRAPS; SURFACE', 'my $x; $x *= 2; say $x;', out='0\n', err='uninitialized'),
    c('T43-add', 'TRAPS; SURFACE', 'my $x; $x += 2; say $x;', out='2\n'),
    c('T44', 'TRAPS; SURFACE', 'my $s = "ab"; $s--; say $s;', out='-1\n'),
    # ---- strings
    c('T45', 'TRAPS', 'use utf8;\nsay uc("straße"); say length(uc("straße"));', out='STRASSE\n7\n'),
    c('T73', 'TRAPS', 'use utf8; say uc("straße");', compiles=False, err='Use of non-ASCII character 0xC3 illegal'),
    c('T73-comment', 'TRAPS', '# café\nsay 1;', compiles=False, err='Use of non-ASCII character 0xC3 illegal'),
    c('T46', 'TRAPS', 'say "12" & "10"; say "12" &. "10";', out='8\n10\n'),
    c('T47', 'TRAPS', 'say -"foo"; say -"-foo";', out='-foo\n+foo\n'),
    # ---- reading that writes
    c('T48', 'TRAPS', 'my $h = {}; my $x = $h->{a}{b}; say exists $h->{a} ? "made" : "no";', out='made\n'),
    c('T49', 'TRAPS', 'my %h; for my $x ($h{l}->@*) { } say exists $h{l} ? "made" : "no";', out='made\n'),
    c('T49-map', 'TRAPS', 'my %h; my @m = map { $_ } $h{l}->@*; say exists $h{l} ? "made" : "no";', out='made\n'),
    c('T49-keys', 'TRAPS', 'my %h; my @k = keys $h{l}->%*; say exists $h{l} ? "made" : "no";', out='made\n'),
    c('T50', 'TRAPS', 'my @a; my $t = $a[3][0]; say scalar(@a);', out='4\n'),
    # ---- accepted by the obvious parser, refused by perl
    c('T51', 'TRAPS', 'say 1 <=> 2 == -1;', compiles=False, err='syntax error'),
    c('T51-range', 'TRAPS', 'my @r = (1 .. 2 .. 3);', compiles=False, err='syntax error'),
    c('T52', 'TRAPS', CLASS + 'class P { } my $o = P->new; say 0 < $o isa P;', compiles=False, err='syntax error'),
    c('T52-eq', 'TRAPS', CLASS + 'class P { } my $o = P->new; say $o isa P == 1 ? "y" : "n";', out='y\n'),
    c('T53', 'TRAPS', 'try { say 1 } catch { say 2 }', compiles=False, err=r'catch block requires a \(VAR\)'),
    c('T54', 'TRAPS', 'my @a = (1,2); my %h = map { "$_" => 1 } @a; say join ",", sort keys %h;', compiles=False, err='syntax error'),
    c('T54-semi', 'TRAPS', 'my @a = (1,2); my %h = map {; "$_" => 1 } @a; say join ",", sort keys %h;', out='1,2\n'),
    c('T54-plus', 'TRAPS', 'my @a = (1,2); my %h = map +( "$_" => 1 ), @a; say join ",", sort keys %h;', out='1,2\n'),
    c('T55', 'TRAPS', 'sub n(:$x) { }', compiles=False, err=r"A signature parameter must start with '\$', '@' or '%'"),
    c('T56', 'TRAPS; PLAN 17', CLASS + 'class A { field $x = 1; } class B :isa(A) { method m() { return $x } }', compiles=False, err=r'Global symbol "\$x" requires explicit package name'),
    c('T57', 'TRAPS', 'my $s = "ab"; say($s x3);', compiles=False, err='Bareword "x3" not allowed'),
    # ---- found by reading Crayon
    c('T58', 'TRAPS', 'my $x = 5; { my $x = $x // 9; say $x }', out='5\n'),
    c('T59', 'TRAPS', 'for my $i (1..3) { my @r = map { last if $_ == 2; $_ } (1,2,3); say $i } say "done";', out='done\n'),
    c('T60', 'TRAPS', 'sub f() { next } for my $i (1..3) { f() if $i == 2; say $i }', out='1\n3\n', err='Exiting subroutine via next'),
    c('T61', 'TRAPS', 'my $a = 5; my @s = sort { $a <=> $b } (3,1,2); say "@s";', out='2 1 3\n', err='some'),
    c('T62', 'TRAPS; SURFACE', 'say 65.66.67;', out='ABC\n'),
    c('T63', 'TRAPS; SURFACE', 'my %h = (010 => "a", 0x10 => "c"); say join ",", sort keys %h;', out='16,8\n'),
    c('T64', 'TRAPS', 'my $i = 5; do { say $i; $i++ } while ($i < 3);', out='5\n'),
    c('T65', 'TRAPS', 'sub f() { try { 42 } catch ($e) { 0 } } say "[", f(), "]";', out='[42]\n'),
    c('T66', 'TRAPS', '"abc" =~ /b/; say "xbx" =~ // ? "y" : "n";', out='y\n'),
    c('T67', 'TRAPS', 'use utf8;\nsay "٣" =~ /^\\d$/ ? "digit" : "no"; say "a\\n" =~ /a$/ ? "match" : "no";', out='digit\nmatch\n'),
    c('T68', 'TRAPS; SURFACE', 'my $x = (4,5,6); say $x;', out='6\n', err='Useless use of a constant'),
    c('T69', 'TRAPS; SURFACE', 'say -foo;', out='-foo\n'),
    c('T70', 'TRAPS', 'sub f() { ... } f();', out='', err=r'Unimplemented at \S+ line 2\.', exit=255),
    c('T71', 'TRAPS', 'my $name = "x"; say "$name\'s";', out="x's\n"),
    # ---- found at step 0
    c('T72', 'TRAPS; D33', '#!/usr/bin/perl -n\nuse v5.42;\nsay 42;', raw=True, out=''),
    c('T72-blanks', 'TRAPS; D33', ' \t#!/usr/bin/perl -n\nuse v5.42;\nsay 42;', raw=True, out=''),
    c('T72-other', 'TRAPS; D33', '#!/bin/echo hello\nuse v5.42;\nsay 42;', raw=True, out='hello claim.pl\n'),
    c('T72-plain', 'TRAPS; D33', '#!/usr/bin/perl\nuse v5.42;\nsay 42;', raw=True, out='42\n'),
    c('T72-line-2', 'TRAPS; D33', '\n#!/usr/bin/perl -n\nuse v5.42;\nsay 42;', raw=True, out='42\n'),
    c('T72-renumbered', 'TRAPS; D33', 'use v5.42;\nsay 1;\n# line 1\n#!perl -n\nsay 2;', raw=True, out='1\n'),
    c('T72-renumbered-other', 'TRAPS; D33', 'use v5.42;\nsay 1;\n# line 1\n#!/bin/echo hello\nsay 2;', raw=True, out='hello claim.pl\n'),
    c('T72-after-code', 'TRAPS; D33', 'use v5.42;\nsay 1;\n# line 1\nsay 2; #!perl -n\nsay 3;', raw=True, out='1\n2\n3\n'),
    c('T75', 'TRAPS', 'use v5.42#c\n;\nsay 42;', raw=True, compiles=False, err=r"Can't locate v5\.pm"),
    c('T75-space', 'TRAPS', 'use v5.42 #c\n;\nsay 42;', raw=True, out='42\n'),
    c('T74', 'TRAPS', '# line 100 "other.pl"\nsay 42;\ndie "x";', out='42\n', err=r'x at other\.pl line 101\.', exit=255),
    c('T74-tight', 'TRAPS', '#line 100\ndie "x";', out='', err=r'x at claim\.pl line 100\.', exit=255),
    c('T74-indented', 'TRAPS', '  # line 100\ndie "x";', out='', err=r'x at claim\.pl line 3\.', exit=255),
    c('T74-words', 'TRAPS', '# line 100 and more words\ndie "x";', out='', err=r'x at claim\.pl line 3\.', exit=255),
    c('S-ctrl-d', 'LANGUAGE; lexer.ts', 'say 1;\n\x04say 2;', out='1\n'),
    c('S-ctrl-z', 'LANGUAGE; lexer.ts', 'say 1;\n\x1asay 2;', out='1\n'),
    c('S-cr', 'LANGUAGE; lexer.ts', 'say 1;\rdie "x";', out='1\n', err=r'x at claim\.pl line 2\.', exit=255),
    c('S-42x3', 'lexer.ts', 'say 42x3; say 1_000; say 0x10; say 1e3;', out='424242\n1000\n16\n1000\n'),
    # ---- TRAPS.md: the checks themselves
    c('checks-100-deep', 'TRAPS; PLAN 8', 'sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(101);', out='101\n', err='Deep recursion'),
    c('checks-99-deep', 'TRAPS; PLAN 8', 'sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(98);', out='98\n'),
    c('checks-trim', 'TRAPS; PLAN 0', 'sub trim($s) { return "mine" } say trim("  x  ");', out='mine\n', err='Subroutine trim redefined'),
    c('checks-ceil', 'TRAPS; PLAN 0', 'sub ceil($n) { return "mine" } say ceil(1.5);', out='mine\n', err='Subroutine ceil redefined'),
    c('checks-for-list', 'TRAPS', 'my %h = (a => 1); for my ($k, $v) (%h) { say "$k=$v" }', out='a=1\n'),
    c('checks-try', 'TRAPS', 'try { die "x\\n" } catch ($e) { print "caught $e" }', out='caught x\n'),
    c('checks-xor', 'TRAPS; SURFACE', 'say((1 ^^ 0) ? "t" : "f"); my $t = 1; $t ^^= 1; say $t ? "t" : "f";', out='t\nf\n'),
    c('checks-any', 'TRAPS; SURFACE', 'say((any { $_ > 1 } 1, 2) ? "y" : "n");', compiles=False, err='syntax error'),
    c('checks-any-on', 'TRAPS; SURFACE', 'use feature "keyword_any"; no warnings "experimental::keyword_any"; say((any { $_ > 1 } 1, 2) ? "y" : "n");', out='y\n'),
    c('checks-source-encoding', 'TRAPS', 'say "é";', compiles=False, err='Use of non-ASCII character 0xC3 illegal when \'use source::encoding "ascii"\' is in effect'),
    c('checks-reader', 'TRAPS; PLAN 17', CLASS + 'class P { field $x :param :reader; field @l :reader = (1,2,3); method c() { return __CLASS__ } } my $p = P->new(x => 4); say $p->x; say scalar(my @got = $p->l); say $p->c;', out='4\n3\nP\n'),
    c('checks-writer', 'TRAPS; PLAN 17', CLASS + 'class P { field $x :param :writer :reader; } my $p = P->new(x => 4); $p->set_x(5); say $p->x;', out='5\n'),
    c('checks-my-method', 'TRAPS; PLAN 17', CLASS + 'class P { my method secret() { return 7 } method pub() { return $self->&secret() } } say P->new->pub;', out='7\n'),
    # ---- step 1
    c('T76', 'TRAPS', 'say (1 +\n2);', out='3\n', err=r'say \(\.\.\.\) interpreted as function'),
    c('T76-semicolon', 'TRAPS', 'say (1 + 2)\n;', out='3\n', err=r'say \(\.\.\.\) interpreted as function'),
    c('T76-comment', 'TRAPS', 'say (1 + 2) # c\n;', out='3\n', err=r'say \(\.\.\.\) interpreted as function'),
    c('T76-one-line', 'TRAPS', 'say (1 + 2) ; say ((1 + 2) * 3); # c', out='3\n9\n'),
    c('T76-two-blanks', 'TRAPS', 'say  (1 +\n2)\n;', out='3\n'),
    c('T76-tab', 'TRAPS', 'say\t(1 +\n2)\n;', out='3\n'),
    c('T76-newline', 'TRAPS', 'say\n(1 +\n2)\n;', out='3\n'),
    c('T76-none', 'TRAPS', 'say(1 +\n2\n)\n;', out='3\n'),
    c('T25-no-blank', 'TRAPS; LANGUAGE', 'say(1 + 2) * 3;', out='3\n', err='Useless use of multiplication'),
    c('T25-plus', 'LANGUAGE', 'say +(1 + 2) * 3; say -(1 + 2) * 3; say((1 + 2) * 3); say 3 * (1 + 2);', out='9\n-9\n9\n9\n'),
    c('S1-glob', 't/038', 'say 2 * *3;', out='0\n', err="isn't numeric in multiplication"),
    c('S1-glob-first', 'parser.test', 'say * 2;', out='*main::2\n'),
    c('S1-hash-first', 'parser.test', 'say % 2;', out='\n'),
    c('S1-empty', 'parser.test', 'say(());', out='\n'),
    c('S1-repeat', 'parser.test', 'say 4 x 2;', out='44\n'),
    c('S1-hard-against', 't/031', 'say 7 %+3; say 7 %-3; say 2 *-3; say 1 -(2);', out='1\n-2\n-6\n-1\n'),
    c('S1-mod', 'LANGUAGE; D23', 'say 7 % 3; say -7 % 3; say 7 % -3; say -7 % -3;', out='1\n2\n-2\n-1\n'),
    c('S1-mod-min', 'rt.c', 'say((-9223372036854775807 - 1) % -1); say -0;', out='0\n0\n'),
    c('S1-mod-zero', 'PLAN 1', 'say 1;\nsay 5 % 0;', out='1\n', err=r'Illegal modulus zero at claim\.pl line 3\.', exit=255),
    c('D34-line', 'D34', 'say 1;\nsay 2\n+ 5 % 0\n+ 3;', out='1\n', err=r'Illegal modulus zero at claim\.pl line 3\.', exit=255),
    c('S1-overflow', 'LANGUAGE', 'say 9223372036854775806 + 1; say 9223372036854775807 + 1; say -(-9223372036854775807 - 1);', out='9223372036854775807\n9223372036854775808\n9223372036854775808\n'),
    c('S1-back-in-range', 'TRAPS', 'say - - (-9223372036854775807 - 1); say 0 * (9223372036854775807 + 1);', out='-9223372036854775808\n0\n'),
    # ---- step 2's proposal (PLAN.md) and T77 to T82
    c('P2-table-1', 'PLAN 2', 'say 7 / 2; say 6 / 2; say 0.1 + 0.2; say 1 / 3; say 1e3 + 1; say 1e15 + 1; say 1e16 + 1;', out='3.5\n3\n0.3\n0.333333333333333\n1001\n1000000000000001\n1e+16\n'),
    c('P2-table-2', 'PLAN 2', 'say 10 ** 15; say 2 ** 10; say 2 ** 0.5; say 3 ** 40; say 18014398509481984 / 2; say 9223372036854775807 / 2;', out='1000000000000000\n1024\n1.4142135623731\n1.21576654590569e+19\n9007199254740992\n4.61168601842739e+18\n'),
    c('P2-table-3', 'PLAN 2', 'say 1e10 * 1e10; say 5e9 * 5e9; say 1.5e10 * 1e10; say 1e10 * 1e9; say 9223372036854775807 + 1.0;', out='1e+20\n2.5e+19\n1.5e+20\n10000000000000000000\n9223372036854775808\n'),
    c('P2-table-4', 'PLAN 2', 'say 1e15; say 2 ** 50; say 4000000000000000 / 2; say 1e15 + 0; say 1e16; say 2 ** 62;', out='1e+15\n1.12589990684262e+15\n2e+15\n1000000000000000\n1e+16\n4.61168601842739e+18\n'),
    c('P2-table-5', 'PLAN 2', 'say 1e308 * 10; say((-8) ** 0.5); say(0 ** -1); say 1e400;', out='Inf\nNaN\nInf\nInf\n'),
    c('P2-div-zero', 'PLAN 2', 'say 1;\nsay 1.5 / 0.0;', out='1\n', err='Illegal division by zero', exit=255),
    c('P2-zero-zero', 'PLAN 2', 'say 0 / 0;', out='', err='Illegal division by zero', exit=255),
    c('P2-precedence', 'PLAN 2', 'say -2 ** 2; say 2 ** 3 ** 2; say 2 ** -1; say 2 ** -2 ** 2; say 4 / 2 * 3; say 7 / 2 % 2;', out='-4\n512\n0.5\n0.0625\n6\n1\n'),
    c('P2-mod-num', 'PLAN 2', 'say 10 % 3.7; say -10 % 3.7; say 10.9 % 3; say 10 % -3.7; say 7.5 % 2.5; say 1e20 % 7;', out='1\n2\n1\n-2\n1\n2\n'),
    c('P2-mod-half', 'PLAN 2', 'say 7 % 0.5;', out='', err='Illegal modulus zero', exit=255),
    c('P2-print', 'PLAN 2', 'say 1e21; say 3.0; say 1.50; say 1e-5; say 0.0001; say 1234567890123456.7; say -0.0; say 0 * -1.5;', out='1e+21\n3\n1.5\n1e-05\n0.0001\n1.23456789012346e+15\n0\n0\n'),
    c('P2-nan-order', 'PLAN 2', 'my $n = 9**9**9 - 9**9**9; say defined($n <=> 1) ? "def" : "undef"; say -7 % 9**9**9; say "inf" + 0; say "nan" + 0; say "Infinity" + 0;', out='undef\nInf\nInf\nNaN\nInf\n'),
    c('P2-builtin-inf', 'PLAN 2', 'say builtin::inf();', out='Inf\n', err="Built-in function 'builtin::inf' is experimental"),
    c('P2-literals', 'PLAN 2', 'say 1.5; say .5; say 1e3; say 1.5e-3; say 1E3; say 0x1F; say 0X1f; say 0b101; say 0B101; say 0o17; say 0O17; say 1_000; say 0xff_ff; say 1.5_0; say 1e1_0;', out='1.5\n0.5\n1000\n0.0015\n1000\n31\n31\n5\n5\n15\n15\n1000\n65535\n1.5\n10000000000\n'),
    c('P2-32-bits', 'PLAN 2', 'say 0xFFFFFFFF; say 0b11111111111111111111111111111111; say 0o37777777777;', out='4294967295\n4294967295\n4294967295\n'),
    c('P2-33-bits-hex', 'PLAN 2', 'say 0x100000000;', out='4294967296\n', err='Hexadecimal number > 0xffffffff non-portable'),
    c('P2-33-bits-bin', 'PLAN 2', 'say 0b100000000000000000000000000000000;', out='4294967296\n', err='Binary number > 0b11111111111111111111111111111111 non-portable'),
    c('P2-33-bits-oct', 'PLAN 2', 'say 0o40000000000;', out='4294967296\n', err='Octal number > 0o37777777777 non-portable'),
    c('P2-octal', 'PLAN 2; T24', 'say 017; say 001; say 00;', out='15\n1\n0\n'),
    c('P2-point', 'PLAN 2', 'say 1.; say 1.e3;', out='1\n1000\n'),
    c('P2-hex-float', 'PLAN 2', 'say 0x1p3; say 0x1.8p3;', out='8\n12\n'),
    c('T77', 'TRAPS', 'say 10 ** 4611686018427387904; say 9 ** 4611686018427387904; say 7 ** 6148914691236517206; say 3 ** 9223372036854775807;', out='0\n1\n4660168006209859345\nInf\n'),
    c('T78', 'TRAPS', 'say 00.5; say 0x1.8; say 1.5 .5; say 1 .5; say 1.5e3.2;', out='05\n18\n1.55\n15\n15002\n'),
    c('T79-print', 'TRAPS', 'say -0.0; say 0 / -5; say sprintf("%g", -0.0); say sprintf("%.1f", 0 * -1.5); say atan2(0, -0.0);', out='0\n0\n-0\n-0.0\n3.14159265358979\n'),
    c('T79-fresh', 'TRAPS', 'my $x = 0.0; say atan2(0, -$x); say sprintf("%g", -$x); say((-$x) ** -1);', out='3.14159265358979\n-0\n-Inf\n'),
    c('T79-used', 'TRAPS', 'my $x = 0.0; my $t = $x + 1; say atan2(0, -$x); say sprintf("%g", -$x); say((-$x) ** -1);', out='0\n0\nInf\n'),
    c('T80', 'TRAPS', 'say 1e10 * 1e9; say 1e10 * 1e10; say 9223372036854775807 * 2.0; say 9223372036854775807 * 3.0; say -1e10 * 1e9; say -9223372036854775807 - 2.0;', out='10000000000000000000\n1e+20\n18446744073709551614\n2.76701161105643e+19\n-1e+19\n-9.22337203685478e+18\n'),
    c('T81', 'TRAPS', 'say 9223372036854775808; say 18446744073709551616; say 99999999999999999999; say 1e400; say 1e-400;', out='9223372036854775808\n1.84467440737096e+19\n1e+20\nInf\n0\n'),
    c('T82-1', 'TRAPS', 'say 1__0;', out='10\n', err='Misplaced _ in number'),
    c('T82-2', 'TRAPS', 'say 1_e3;', out='1000\n', err='Misplaced _ in number'),
    c('T82-3', 'TRAPS', 'say 1e_3;', out='1000\n', err='Misplaced _ in number'),
    c('T82-4', 'TRAPS', 'say 0x_ff;', out='255\n', err='Misplaced _ in number'),
    c('T82-5', 'TRAPS', 'say 0_17;', out='15\n', err='Misplaced _ in number'),
    c('T82-6', 'TRAPS', 'say 1_.5;', out='1.5\n', err='Misplaced _ in number'),
    c('T82-7', 'TRAPS', 'say 1.5_;', out='1.5\n', err='Misplaced _ in number'),
    c('T35-window', 'TRAPS', 'my $x = 9007199254740991.0; say $x; my $t = $x + 1; say $x; my $y = 9007199254740992.0; say $y; $t = $y + 1; say $y; my $z = 1e16; $t = $z + 1; say $z;', out='9.00719925474099e+15\n9007199254740991\n9.00719925474099e+15\n9.00719925474099e+15\n1e+16\n'),
    c('T35-below', 'TRAPS', 'my $x = 999999999999999.0; say $x; my $t = $x + 1; say $x; say -$x;', out='999999999999999\n999999999999999\n-999999999999999\n'),
    c('T35-negate', 'TRAPS', 'my $x = 2e15; say -$x; my $t = $x + 1; say -$x; my $y = 2e15; --$y; say $y; my $z = 2e15; $t = $z + 1; --$z; say $z;', out='-2e+15\n-2000000000000000\n2e+15\n1999999999999999\n'),
    c('L2-examples', 'LANGUAGE', 'say 1_000_000; say 0xff_ff; say 1.000_1; say 7 ** 20; say 4 / 2 * 3; say 2 - 3 - 4; say 7 % 3; say 7 % -3; say 1e19;', out='1000000\n65535\n1.0001\n79792266297612001\n6\n-5\n1\n-2\n1e+19\n'),
    c('T79-signs', 'TRAPS; runtime/tests/zero.c', 'say sprintf("%g %g %g %g %g %g %g", -(0.0), -(-(0.0)), 0 * -1.5, 0.0 * -1, 0 / -5, -(0.0) + 0, -(0));', out='-0 0 -0 0 -0 0 0\n'),
    # ---- step 3's proposal (PLAN.md) and T83 to T90
    c('T83-fresh', 'TRAPS; PLAN 3', 'my $s = "3.0";\nsay $s + 9007199254740990; say "3.0" + 1; say "10.00" * 3;', out='9.00719925474099e+15\n4\n30\n'),
    c('T83-used', 'TRAPS; PLAN 3', 'my $s = "3.0"; my $t = $s > 0.5;\nsay $s + 9007199254740990;', out='9007199254740993\n'),
    c('T83-exponent', 'TRAPS; PLAN 3; D23', 'my $s = "1e16"; say $s + 1; my $u = "1e16"; my $t = $u > 0.5; say $u + 1;', out='10000000000000001\n1e+16\n'),
    c('P3-silent', 'PLAN 3', 'say "12" + 1; say " -12 " + 1; say "012" + 1; say "12\\n" + 1; say "1e3" + 1; say "1.5e1" + 1; say ".5" + 1; say "+3" + 1; say "5." + 1;', out='13\n-11\n13\n13\n1001\n16\n1.5\n4\n6\n'),
    c('P3-silent-odd', 'PLAN 3', 'say "Inf" + 0; say "NaN" + 0; say "0 but true" + 5;', out='Inf\nNaN\n5\n'),
    c('P3-warns-1', 'PLAN 3', 'say "" + 1;', out='1\n', err="isn't numeric"),
    c('P3-warns-2', 'PLAN 3', 'say "1_000" + 1;', out='2\n', err="isn't numeric"),
    c('P3-warns-3', 'PLAN 3', 'say "0x10" + 1;', out='1\n', err="isn't numeric"),
    c('T84', 'TRAPS', 'my $s = "12abc"; my $t = $s + 0; say "between"; say $s + 1;', out='between\n13\n', err=r"\AArgument \"12abc\" isn't numeric in addition \(\+\) at claim\.pl line 2\.\n\Z"),
    c('T85', 'TRAPS; PLAN 3', 'say -"+0"; say -"+12"; say -"-foo"; say -"foo"; say -"12"; say -"0";', out='-0\n-12\n+foo\n-foo\n-12\n0\n'),
    c('T86', 'TRAPS; PLAN 3', 'say length "\\x"; say length "\\x{}"; say ord "\\x"; say "\\-\\%\\ |";', out='1\n1\n0\n-% |\n'),
    c('T86-warns', 'TRAPS; PLAN 3', 'say "\\q";', out='q\n', err=r'Unrecognized escape \\q passed through'),
    c('T86-digit', 'TRAPS; PLAN 3', 'say "\\8";', out='8\n', err=r'Unrecognized escape \\8 passed through'),
    c('P3-escapes', 'PLAN 3', 'say "\\x41\\x{263A}\\101\\o{101}\\N{U+263A}\\e[0m\\0|\\$x \\@y \\" \\\\";', out='A\u263aAA\u263a\x1b[0m\x00|$x @y " \\\n', csda=True),
    c('P3-single', 'PLAN 3', "say 'a\\tb \\\\ \\' $x @y';", out="a\\tb \\ ' $x @y\n"),
    c('T87', 'TRAPS; PLAN 3', 'say length "abc" . "de"; say length("abc") . "de"; say length ("abc") . "de"; say length "abc" == 3; say uc "abc" . "def";', out='5\n3de\n3de\n1\nABCDEF\n'),
    c('T87-warns', 'TRAPS; PLAN 3', 'say length "abc" + 1;', out='1\n', err="isn't numeric in addition"),
    c('T88', 'TRAPS; PLAN 3', 'say length(chr(55296)); say length(chr(1114112)); say chr(65534);', out='1\n1\n\ufffe\n', err='Unicode non-character U\\+FFFE is not recommended for open interchange', csda=True),
    c('T88-open', 'TRAPS; PLAN 3', 'use open ":std", ":encoding(UTF-8)";\nsay chr(233); say chr(65534);', out='\xe9\n\\x{FFFE}\n', err='Unicode non-character'),
    c('T89', 'TRAPS; PLAN 3', 'say "ab" x 3; say "ab"x3; say "ab" x3; say "a" x 2.7; say "a" x "2"; say 2 x 3;', out='ababab\nababab\nababab\naa\naa\n222\n'),
    c('T89-negative', 'TRAPS; PLAN 3', 'say "a" x -1;', out='\n', err='Negative repeat count does nothing'),
    c('T89-huge', 'TRAPS; PLAN 3', 'say "a" x 1e30;', out='\n', err='Negative repeat count does nothing'),
    c('T90', 'TRAPS; PLAN 3', 'say "a".5; say 1 . .5; say "a" . 1 + 2 . "b";', out='a5\n10.5\n2b\n', err="isn't numeric"),
    c('P3-substr', 'PLAN 3', 'say "[", substr("abcdef", -9, 3), "]"; say substr("abcdef", 2, 3); say substr("abcdef", -2); say substr("abcdef", 6), "|";', out='[]\ncde\nef\n|\n'),
    c('P3-substr-outside', 'PLAN 3', 'say "before"; say substr("abcdef", 7);', out='before\n\n', err='substr outside of string'),
    c('P3-concat', 'PLAN 3', 'say 1 . 2 + 3; say "x" . 2 * 3; say "a" x 2 . "b"; say 1e16 . ""; say 0.1 + 0.2 . "";', out='15\nx6\naab\n1e+16\n0.3\n'),
    # ---- step 3 as built: D39 to D45, LANGUAGE.md, and what the build found (T94 to T99)
    c('D39-latin1', 'D39; LANGUAGE', 'say "\\x{e9}";', outbytes=b'\xe9\n'),
    c('D39-wide', 'D39; LANGUAGE', 'say "\\x{263A}";', outbytes=b'\xe2\x98\xba\n', err='Wide character in say'),
    c('D39-open', 'D39', 'use open ":std", ":encoding(UTF-8)";\nsay "\\x{e9}\\x{263A}";', outbytes=b'\xc3\xa9\xe2\x98\xba\n'),
    c('D39-qw', 'D39', 'use open qw(:std :encoding(UTF-8));\nuse open ":std", ":utf8";\nsay "\\x{e9}";', outbytes=b'\xc3\xa9\n'),
    c('D40-min', 'D40', 'say "-9223372036854775808" + 0; say "-9223372036854775808" + 1; say "9223372036854775808" + 0;', out='-9223372036854775808\n-9223372036854775807\n9223372036854775808\n'),
    c('D40-blanks', 'D40; LANGUAGE', 'say "3\\x0b" + 1; say "\\f3\\r" + 1; say " 12\\n" + 1; say "1.5" * 2;', out='4\n4\n13\n3\n'),
    c('D40-nul', 'D40', 'say "3\\0" + 1;', out='4\n', err="isn't numeric"),
    c('D40-plus', 'D40; LANGUAGE', 'say +"abc"; say -"12"; say -"7.5";', out='abc\n-12\n-7.5\n'),
    c('L3-concat', 'LANGUAGE', 'say "ab" . "cd"; say "ab" x 3; say "-" x 10 . ">"; say "a" . "b" x 2; say 1 + 2 . 3; say "n = " . (0.1 + 0.2); say length 1000;', out='abcd\nababab\n---------->\nabb\n33\nn = 0.3\n4\n'),
    c('L3-concat-fault', 'LANGUAGE', 'say "n = " . 0.1 + 0.2;', out='0.2\n', err="isn't numeric"),
    c('L3-builtins', 'LANGUAGE', 'say uc "abc"; say ord "A"; say chr 65; say chr 65.9; say length "ab" . "c"; say length("ab") . "c";', out='ABC\n65\nA\nA\n3\n2c\n'),
    c('L3-substr', 'LANGUAGE', 'say substr("abcdef", 2); say substr("abcdef", 2, 3); say substr("abcdef", -2); say substr("abcdef", 1, -1); say index("abcabc", "c"); say index("abcabc", "c", 3); say index("abcabc", "x");', out='cdef\ncde\nef\nbcde\n2\n5\n-1\n'),
    c('L3-utf8', 'LANGUAGE; D24', 'use utf8;\nuse open ":std", ":encoding(UTF-8)";\nsay length "café"; say "café";', outbytes=b'4\ncaf\xc3\xa9\n'),
    c('T94', 'TRAPS; D41', 'say length - 5;', out='2\n', err='Use of "length" without parentheses is ambiguous'),
    c('T94-hard', 'TRAPS; D41', 'say length-5;', out='2\n', err='Use of "length-5" without parentheses is ambiguous'),
    c('T94-fine', 'TRAPS; D41', 'say length -5; say length +"ab"; say - length "ab"; say -length "ab";', out='2\n2\n-2\n-2\n'),
    c('T95', 'TRAPS; D43', 'say "\\x4 ";', out='\x04 \n', err='Non-hex character .* terminates \\\\x early'),
    c('T95-end', 'TRAPS; D43', 'say "\\x4"; say "\\x41g";', out='\x04\nAg\n'),
    c('T95-octal', 'TRAPS; D43', 'say "\\18";', out='\x018\n', err="Non-octal character '8' terminates"),
    c('T95-octal-fine', 'TRAPS; D43', 'say "\\0008|\\1a|\\x048";', out='\x008|\x01a|\x048\n'),
    c('T95-quiet', 'TRAPS; D43', 'say "a\\\nb\\\t|\\_"; say "\\x{ 41 }\\x{4_1}";', out='a\nb\t|_\nAA\n'),
    c('T96', 'TRAPS; D41', 'say "[", substr("abcde", -8, 2), "]";', out='[]\n', err='substr outside of string'),
    c('T96-edge', 'TRAPS; D41', 'say "[", substr("abcde", -8, 3), "]"; say "[", substr("abc", 1, -5), "]"; say "[", substr("abc", -4), "]";', out='[]\n[]\n[abc]\n'),
    c('T97', 'TRAPS; D41', 'say substr("abc", 0, 1e30); say substr("abc", 1e30); say index("abc", "c", 1e30);', out='ab\nc\n2\n'),
    c('T98', 'TRAPS; D44', 'say "[", "a" x -0.5, "]";', out='[]\n', err='Negative repeat count does nothing'),
    c('T98-string', 'TRAPS; D44', 'say "[", "a" x "-0.5", "]"; say "[", "a" x -0.0, "]"; say "[", "" x 4611686018427387904, "]";', out='[]\n[]\n[]\n'),
    c('T98-chr', 'TRAPS; D42', 'say ord chr(-0.5);', out='65533\n', err='Invalid negative number \\(-0.5\\) in chr'),
    c('T99', 'TRAPS; D44', 'say "a"x 3; say "c" x.5, "|"; say "d" x"2"; say "b" x(2);', out='aaa\n|\ndd\nbb\n'),
    c('T99-assign', 'TRAPS; D44', 'say "a" x= 3;', compiles=False, err="Can't modify constant item in repeat"),
    c('D44-print', 'D44', 'print "a"; print "b\\n"; print -1; print "\\n"; say -"1"; say\'a\';', out='ab\n-1\n-1\na\n'),
    c('D42-noncharacter-source', 'D42', 'use utf8;\nsay length "￾";', out='1\n'),
    # ---- found by the review of step 3's definition (T100 to T103)
    c('T94-below', 'TRAPS; D41', 'say length\n-5;', out='2\n', err='without parentheses is ambiguous'),
    c('T94-below-fine', 'TRAPS; D41', 'say length\n    -5;', out='2\n'),
    c('T100', 'TRAPS', 'say ("(");', out='(\n', err=r'say \(\.\.\.\) interpreted as function'),
    c('T100-closes-early', 'TRAPS', 'say (")" . "a");', out=')a\n', err=r'say \(\.\.\.\) interpreted as function'),
    c('T100-fine', 'TRAPS', 'say (1); # and (\nsay\t("(");\nsay  ("(");\nsay("(");', out='1\n(\n(\n(\n'),
    c('T101', 'TRAPS; D44', 'say(("a") x 3); say +("a") x 3; say length(("a") x 3);', out='aaa\naaa\n3\n'),
    c('T101-memory', 'TRAPS; D44', 'say "before"; say(("") x 9223372036854775807);', out='before\n', err='Out of memory', exit=255),
    c('T102', 'TRAPS', 'say "before";\nsay length("b" x 999999999999999);', out='', err='fold_constants', exit='nonzero'),
    c('T102-wrap', 'TRAPS; t/models/str.py 148', 'say "before";\nsay length("ab" x 9223372036854775807);', out='before\n', err='panic: memory wrap', exit='nonzero'),
    c('T103-fresh', 'TRAPS; D40', 'my $x = "1.99999999999999999"; say substr("abcdefgh", $x); my $y = "0.99999999999999995"; say "<" . "ab" x $y . ">"; my $z = "0.99999999999999995"; say ord(chr($z));', out='bcdefgh\n<>\n1\n'),
    c('T103-used', 'TRAPS; D40', 'my $x = "1.99999999999999999"; my $t = $x + 0.5; say substr("abcdefgh", $x); my $y = "0.99999999999999995"; $t = $y * 1.5; say "<" . "ab" x $y . ">"; my $z = "0.99999999999999995"; $t = $z + 0; say ord(chr($z));', out='cdefgh\n<ab>\n0\n'),
    # ---- step 4's proposal (PLAN.md) and T104 to T108
    c('P4-bool', 'PLAN 4', 'say true; say "[", false, "]"; say true + 1; say false + 1; say true . "x"; say false . "x"; say length false; say -true; say -false; say true x 3;', out='1\n[]\n2\n1\n1x\nx\n0\n-1\n0\n111\n'),
    c('P4-bool-results', 'PLAN 4', 'say 1 == 1; say "[", 1 == 2, "]"; say "[", !1, "]"; say !0; say !!"a"; say true == 1; say "[", false eq "", "]"; say "[", false eq "0", "]"; say false == 0;', out='1\n[]\n[]\n1\n1\n1\n[1]\n[]\n1\n'),
    c('P4-empty-is-not-false', 'PLAN 4', 'say "" == 0;', out='1\n', err="isn't numeric"),
    c('P4-undef-warns', 'PLAN 4', 'say "a" . undef; say 1 + undef; say undef == 1; say undef eq ""; say undef;', out='a\n1\n\n1\n\n', err='uninitialized'),
    c('P4-undef-quiet', 'PLAN 4', 'say undef // 1; say undef || 2; say undef ? 3 : 4; say !undef; say "[", defined undef, "]"; say defined 1; say "[", defined length undef, "]"; say defined false;', out='1\n2\n4\n1\n[]\n1\n[]\n1\n'),
    c('T105', 'TRAPS; PLAN 4', 'say "before"; say undef * 2; say undef % 2;', out='before\n\n\n', err='uninitialized value in say'),
    c('T105-plus', 'TRAPS; PLAN 4', 'say undef + 1;', compiles=False, err="Can't modify constant item in undef operator"),
    c('T105-less', 'TRAPS; PLAN 4', 'say undef < 1;', compiles=False, err='Unterminated <> operator'),
    c('T105-fine', 'TRAPS; PLAN 4', 'say(undef or 1); say(undef xor 1); say defined(1 ? undef : 2) ? "d" : "u";', out='1\n1\nu\n'),
    c('P4-compare', 'PLAN 4; T39', 'say 9007199254740993 == 2**53; say "[", 9007199254740993 == 9007199254740992, "]"; say 9007199254740993 == 9007199254740992.0; say 9007199254740993 <=> 9007199254740992.0; say 1 <=> 2; say 2 <=> 1; say 3 <=> 3.0; say "1.0" == 1; say 9223372036854775807 == 9223372036854775808.0;', out='1\n[]\n1\n0\n-1\n1\n0\n1\n1\n'),
    c('P4-strings', 'PLAN 4', 'say 10 lt 9; say "[", 10 < 9, "]"; say "[", "1.0" eq 1, "]"; say 1.0 eq 1; say "[", 0.1 + 0.2 == 0.3, "]"; say 0.1 + 0.2 eq 0.3; say "a" cmp "b"; say "2" cmp "10"; say "\\x{e9}" lt "\\x{100}"; say "\\x{10000}" gt "\\x{ffff}"; say "a\\0" gt "a";', out='1\n[]\n[]\n1\n[]\n1\n-1\n1\n1\n1\n1\n'),
    c('T33-chains', 'TRAPS; PLAN 4', 'say 1 < 5 < 3 ? "y" : "n"; say "[", 1 != 1 == 0, "]"; say 1 < 2 == 1; say 1 == 2 < 3; say 1 < 2 lt 3;', out='n\n[]\n1\n1\n1\n'),
    c('T51-more', 'TRAPS; PLAN 4', 'say 1 == 2 <=> 3;', compiles=False, err='syntax error'),
    c('P4-truth', 'PLAN 4', 'say "0.0" || "f"; say "00" || "f"; say " " || "f"; say 0.0 || "f"; say -0.0 || "f"; say "0" || "f"; say "" || "f"; say 5e-324 || "f"; say "[", 0 && 1, "]"; say 2 || 3; say 1 && "y"; say 0 // 5; say "[", "" // 5, "]";', out='0.0\n00\n \nf\nf\nf\nf\n4.94065645841247e-324\n[0]\n2\ny\n0\n[]\n'),
    c('P4-short', 'PLAN 4', 'say 1 || 1/0; say 0 && 1/0; say 1 // 1/0; say 1 ? 2 : 1/0;', out='1\n0\n1\n2\n'),
    c('P4-ternary', 'PLAN 4', 'say 0 ? 2 : 3 ? 4 : 5; say 1 ? 0 ? "a" : "b" : "c"; say 0 ? 2 : 3 + 1; say 1 || 2 ? 3 : 4; say 0 ? 1 : 2 || 3;', out='4\nb\n4\n3\n2\n'),
    c('P4-precedence', 'PLAN 4', 'say "[", !2 ** 2, "]"; say !1 + 1; say !1 . "a"; say 1 && 0 || 2; say 1 || 0 && 2; say 0 || 0 // 5; say length "ab" == 2; say defined 1 == 1; say 1 + 2 == 3; say "a" . "b" eq "ab"; say 2 x 3 == 222;', out='[]\n1\na\n2\n1\n0\n1\n1\n1\n1\n1\n'),
    c('T106', 'TRAPS; PLAN 4', 'say 0 or 2;', out='0\n', err='Useless use of a constant'),
    c('T106-and', 'TRAPS; PLAN 4', 'say true and false;', out='1\n'),
    c('T106-brackets', 'TRAPS; PLAN 4', 'say(0 or 2); say(1 and 2); say "[", (1 xor 1), "]"; say(0 xor 5); say(1 or 0 and 0); say "[", (0 or 1 xor 1), "]";', out='2\n2\n[]\n1\n1\n[]\n'),
    c('T107', 'TRAPS; PLAN 4', 'say "[", (not 0 || 1), "]"; say(not(0) || 1); say(not (0) + 1); say((not 1) . "a"); say(1 + not 0); say(1 && not 0);', out='[]\n1\n2\na\n2\n1\n'),
    c('T104', 'TRAPS; PLAN 4', 'say scalar(() = (0 || ("a") x 3)); say scalar(() = (1 && ("a") x 3)); say scalar(() = (undef // ("a") x 3)); say scalar(() = (1 ? ("a") x 3 : "b")); say scalar(() = (("a") x 3 || 0)); say scalar(() = (1 xor ("a") x 3));', out='3\n3\n3\n3\n1\n1\n'),
    c('P4-spelling', 'PLAN 4', 'say 1<2; say 1 <=>2; say "a"lt"b"; say 1?2:3; say true .5; say true -1; say true x3;', out='1\n-1\n1\n2\n15\n0\n111\n'),
    c('P4-spelling-refused', 'PLAN 4', 'say 1 lt2;', compiles=False, err='syntax error'),
    c('P4-defined-ambiguous', 'PLAN 4; T94', 'say defined - 1;', out='1\n', err='Use of "defined" without parentheses is ambiguous'),
    c('P4-newer', 'PLAN 4; SURFACE', 'say 1 ^^ 0; say true(); say "[", (defined), "]";', out='1\n1\n[]\n'),
    c('T109', 'TRAPS; D51', 'say substr("abcdef", not 0, 1); say substr("abcdef", (not 0), 1); say substr("abcdef", not(0), 1);', out='abcdef\nb\nb\n'),
    c('T109-or', 'TRAPS; D51', 'say index("abcabc", "c", 0 or 3);', out='', err='Not enough arguments for index', compiles=False),
    c('L4-examples', 'LANGUAGE', 'say 1 < 2; say "[", 1 > 2, "]"; say true + 1; say "[" . (1 > 2) . "]"; say 2 <=> 10; say "2" == 2.0; say "apple" lt "banana"; say "2" cmp "10"; say 0 || "default"; say 5 && 7; say 0 && 7; say 0 ? "a" : 1 ? "b" : "c"; say defined undef ? "yes" : "no"; say undef // "fallback"; say 0 // 5; say 0 || 5;', out='1\n[]\n2\n[]\n-1\n1\n1\n1\ndefault\n7\n0\nb\nno\nfallback\n0\n5\n'),
    # ---- step 5's proposal (PLAN.md) and T110 to T114
    c('T110', 'TRAPS; PLAN 5; D14', 'my $x = 3; say $x + ($x = 5); $x = 3; say(($x || 0) + ($x = 5)); $x = 3; say((1 ? $x : 0) + ($x = 5)); $x = 3; say((++$x) + ($x = 5)); $x = 3; say(($x += 1) + ($x = 5)); $x = 3; say(+$x + ($x = 5));', out='10\n10\n10\n10\n10\n10\n'),
    c('T110-values', 'TRAPS; PLAN 5', 'my $x = 3; say(($x++) + ($x = 5)); $x = 3; say(-$x + ($x = 5)); $x = 3; say(($x == 3) + ($x = 5)); $x = 1; say $x . $x++; $x = 1; say ++$x + $x++;', out='8\n2\n6\n21\n5\n'),
    c('T110-lvalue', 'PLAN 5', 'my $x = 2; ($x = 5) = 7; say $x; ($x += 1) *= 3; say $x; (1 ? $x : $x) = 8; say $x;', out='7\n24\n8\n'),
    c('T111', 'TRAPS; PLAN 5; T26', 'my $x = 5; say "before"; say $x -1;', out='before\n', err="Can't use string", exit='nonzero'),
    c('T111-brackets', 'TRAPS; PLAN 5', 'my $x = 5; say "before"; say($x -1);', out='before\n', err="Can't use string", exit='nonzero'),
    c('T111-plus', 'TRAPS; PLAN 5', 'my $x = 5; my $y = 2; say "before"; say $x +$y;', out='before\n', err="Can't use string", exit='nonzero'),
    c('T111-point', 'TRAPS; PLAN 5', 'my $x = 5; say "before"; print $x .5;', out='before\n', err="Can't use string", exit='nonzero'),
    c('T111-step', 'TRAPS; PLAN 5', 'my $x = 5; say $x ++;', compiles=False, err='syntax error'),
    c('T111-inner', 'TRAPS; PLAN 5', 'my $x = 5; say(($x -1));', compiles=False, err='syntax error'),
    c('T111-less', 'TRAPS; PLAN 5', 'my $x = 5; say $x <true;', compiles=False, err='Unterminated <> operator'),
    c('T111-fine', 'TRAPS; PLAN 5', 'my $x = 5; say $x - 1; say $x-1; say +$x -1; say "" . $x -1; say $x ?1 : 2; say $x **2; say $x -= 1; say -$x -1; say length $x -1; my $y = $x -1; say $y; say $x x 2; say $x lt 6;', out='4\n4\n4\n4\n1\n25\n4\n-5\n1\n3\n44\n1\n'),
    c('T112', 'TRAPS; PLAN 5', 'my $x = 5; if ($x = 6) { say $x }', out='6\n', err='Found = in conditional'),
    c('T112-places', 'TRAPS; PLAN 5', 'my $x = 5; say(($x = 6) ? "t" : "f"); say(($x = 6) && "t"); say(($x = 6) || "t"); say(($x = 6) // "t"); say "t" if $x = 6; if (1 && ($x = 6)) { say $x } if (my $y = 6) { say $y } if ($x = true) { say $x }', out='t\nt\n6\n6\nt\n6\n6\n1\n', err='(?s)(Found = in conditional.*){8}'),
    c('T112-quiet', 'TRAPS; PLAN 5', 'my $x = 5; my $y = 6; if ($x = $y) { say $x } if ($x += 1) { say $x } if ($x = undef) { say 1 } else { say "e" } say "[", !($x = 6), "]"; say "[", (($x = 6) xor 1), "]"; say(1 && ($x = 6)); if (0) { } elsif ($x = 7) { say $x }', out='6\n7\ne\n[]\n[]\n6\n7\n'),
    c('T113-strings', 'TRAPS; PLAN 5', 'my $s = "aa"; $s++; say $s; $s = "Az"; $s++; say $s; $s = "zz"; $s++; say $s; $s = "a9"; $s++; say $s; $s = ""; $s++; say $s; $s = "ab"; $s--; say $s; $s = "12"; $s++; say $s; $s = "1.5"; $s++; say $s;', out='ab\nBa\naaa\nb0\n1\n-1\n13\n2.5\n'),
    c('T113-two', 'TRAPS; PLAN 5', 'my $s = "009"; $s++; say $s; my $u = "009"; my $t = $u + 0; $u++; say $u; my $d = "010"; $d--; say $d;', out='010\n10\n9\n'),
    c('T113-lost', 'TRAPS; PLAN 5', 'my $x = 1e16; $x--; say $x;', out='1e+16\n', err='Lost precision when decrementing'),
    c('T113-lost-up', 'TRAPS; PLAN 5', 'my $x = 9007199254740992.0; $x++; say $x;', out='9.00719925474099e+15\n', err='Lost precision when incrementing'),
    c('T113-ends', 'TRAPS; PLAN 5', 'my $x = 9223372036854775807; $x++; say $x; my $y = 1e15; $y++; say $y; my $z = 1.5; $z++; say $z; $z--; $z--; say $z; my $t = true; $t++; say $t;', out='9223372036854775808\n1000000000000001\n2.5\n0.5\n2\n'),
    c('T43-more', 'TRAPS; PLAN 5', 'my $x; say ++$x; my $y; say --$y; my $z; my $old = $z++; say $old; my $w; $old = $w--; say defined $old ? "defined" : "undef";', out='1\n-1\n0\nundef\n'),
    c('P5-assigning', 'PLAN 5; SURFACE', 'my $a1; $a1 += 1; say $a1; my $b1; $b1 -= 1; say $b1; my $c1; $c1 .= "a"; say $c1; my $d1; $d1 ||= 5; say $d1; my $e1; $e1 //= 6; say $e1; my $f1; $f1 &&= 7; say defined $f1 ? "d" : "u";', out='1\n-1\na\n5\n6\nu\n'),
    c('P5-assigning-warns', 'PLAN 5; SURFACE', 'my $x; $x *= 2; my $y; $y /= 2; my $z; $z **= 2; my $w; $w %= 2; my $v; $v x= 2; say "done";', out='done\n', err='(?s)(Use of uninitialized value.*){5}'),
    c('T114-masks', 'TRAPS; PLAN 5', 'my $x = 1; my $x = 2; say $x;', out='2\n', err='"my" variable \\$x masks earlier declaration in same scope'),
    c('T114-undeclared', 'TRAPS; PLAN 5', 'my $y = $y; say 1;', compiles=False, err='Global symbol "\\$y" requires explicit package name'),
    c('T114-scopes', 'TRAPS; PLAN 5; T58', 'my $x = 5; { my $x = $x + 1; say $x } say $x; if ((my $n = 5) > 3) { say $n } else { say -$n }', out='6\n5\n5\n'),
    c('T114-void', 'TRAPS; PLAN 5', 'my $x = 3; $x; $x + 1; $x == 3; say "done";', out='done\n', err='(?s)Useless use of private variable.*Useless use of addition.*Useless use of numeric eq'),
    c('T114-spellings', 'TRAPS; PLAN 5', 'my $x = 1; say $ x; ($x) = 4; say $x; my $a = 1; my $b = 2; say $a + $b; our $o = 1; say $o;', out='1\n4\n3\n1\n'),
    c('T114-braces', 'TRAPS; PLAN 5', 'my $x = 1; say ${x};', out='1\n', err='Ambiguous use of \\$\\{x\\} resolved to \\$x'),
    c('T30-again', 'TRAPS; PLAN 5', 'my $x = 10 if 1; say $x; my $y = 0; unless ($y) { say "a" } elsif (1) { say "b" } unless (1) { say "c" } else { say "d" }', out='10\na\nd\n'),
    c('T112-not', 'TRAPS; D53', 'my $x = 5; my $y = 1; if (!($x = 6)) { say 1 } if (not $x = 6) { say 1 } if (+($x = 6)) { say 2 } say(!($x = 6) && 1); if (!(($x = 6) && $y)) { say 1 }', out='2\n\n', err='(?s)(Found = in conditional.*){5}'),
    c('T112-not-quiet', 'TRAPS; D53', 'my $x = 5; my $y = 1; say "[", !($x = 6), "]"; $y = !($x = 6); if (!($y && ($x = 6))) { say 1 } if (-($x = 6)) { say 2 } if (!!($x = 6)) { say 3 }', out='[]\n1\n2\n3\n'),
    c('T112-joined', 'TRAPS; D56', 'my $x; my $y; $x = 1 and $y = 2; say $x, $y;', out='12\n', err='Found = in conditional'),
    c('T116', 'TRAPS; D56', '{ }', out='', err='Useless use of anonymous hash \\(\\{\\}\\) in void context'),
    c('T116-nested', 'TRAPS; D56', 'say 1; { { } } say 2;', out='1\n2\n', err='Useless use of anonymous hash'),
    c('T116-syntax', 'TRAPS; D56', 'say 1; { } say 2;', compiles=False, err='syntax error'),
    c('T116-if', 'TRAPS; D56', 'if (1) { } else { } say 1;', out='1\n'),
    c('T117', 'TRAPS; D57', 'my $x = 3; say $x . "a" . ($x = 5);', out='5a5\n'),
    c('T117-folded', 'TRAPS; D57', 'my $x = 3; say((1 ? $x . "" : 0) . ($x = 5)); $x = 3; say(($x . "a") . ($x = 5));', out='55\n5a5\n'),
    c('T117-values', 'TRAPS; D57', 'my $x = 3; my $y = $x . "a"; say $y . ($x = 5); $x = 3; say(($x . "a") x 1 . ($x = 5)); $x = 3; say(($x + 0) . "a" . ($x = 5)); $x = 3; say(length($x . "abc") . ($x = "wxyz"));', out='3a5\n3a5\n3a5\n4wxyz\n'),
    c('T117-earlier', 'TRAPS; D57', 'my $x = 3; say(($x = 5) . $x); say $x++ . $x; say $x . ++$x; $x = 3; $x .= "a" . $x++; say $x;', out='55\n56\n77\n4a3\n'),
    c('T118', 'TRAPS; D56', 'my $u;\nsay 1\n  if\n  $u + 1;\nif (0) { }\nelsif\n  (\n  $u * 2) { }', out='1\n', err='(?s)in addition \\(\\+\\) at \\S+ line 3\\..*in multiplication \\(\\*\\) at \\S+ line 7\\.'),
    c('D56-undef-modifier', 'DECISIONS D56', 'my $x = 1; my $y = 1; $x = undef if $y; say defined $x ? "def" : "undef";', out='undef\n'),
    # ---- by the review of step 5
    c('T112-folded', 'TRAPS; D53', 'my $x = 1; my $y = 3; if ($x = 0 && $y) { say "a" } say $x; say "b" if $x = "p" . (1 || $y); if (my $w = (1 || $y)) { say $w }', out='0\nb\n1\n', err='(?s)(Found = in conditional.*){3}'),
    c('T112-not-folded', 'TRAPS; D53', 'my $x = 1; my $y = 3; if ($x = $y && 0) { say "a" } if ($x = $y || 5) { say $x } if ($x = $y ? 1 : 0) { say $x }', out='3\n1\n'),
    c('T125', 'TRAPS; D56', 'my $x = 5; say substr($x -1, 0);', compiles=False, err='Missing comma after first argument to substr function'),
    c('T125-index', 'TRAPS; D56', 'my $x = "abc"; say index($x .5, "c");', compiles=False, err='Missing comma after first argument to index function'),
    c('T125-fine', 'TRAPS; D56', 'my $n = 5; my $m = 2; say substr("abcdef", $n -1); say index("abcabc", "c", $m +1); say substr($n - 1, 0); say length $n -1;', out='ef\n5\n4\n1\n'),
    c('T126', 'TRAPS; D55', 'my $' + 'v' + 'a' * 251 + ' = 1;', compiles=False, err='Identifier too long'),
    c('T126-fine', 'TRAPS; D55', 'my $' + 'v' + 'a' * 250 + ' = 251; say $' + 'v' + 'a' * 250 + ';', out='251\n'),
    c('T127', 'TRAPS; D56', 'my $y = 2; my $x =- $y; say $x; $x =+ $y; say $x;', out='-2\n2\n', err='(?s)Reversed -= operator.*Reversed \\+= operator'),
    c('T127-quiet', 'TRAPS; D56', 'my $y = 2; my $x =-$y; $x = - $y; $x +=- 1; $x -=+ 1; say $x; say $x ==- 4;', out='-4\n1\n'),
    c('T128', 'TRAPS; T76', 'my $x = 1;\nsay ("a")\nif $x;\nprint ("b" .\n"c") unless !$x;\nsay "";', out='a\nbc\n', err='(?s)say \\(...\\) interpreted as function.*print \\(...\\) interpreted as function'),
    c('T128-quiet', 'TRAPS; T76', 'my $x = 1; say ("a") if $x; say ("b")   unless !$x;', out='a\nb\n'),
    c('T129', 'TRAPS; D57', 'my $t = "t"; my $u = "u"; my $x = "a"; my $z = "1"; $t .= ($u = $x . $z); say $t; say $u;', out='ta1\nu\n'),
    c('T129-shapes', 'TRAPS; D57', 'my $t = "t"; my $u = "u"; my $x = "a"; $t .= $u = $x . 1; say $u; $t .= +($u = "k" . $x); say $u; $t .= (1 ? ($u = $x . "-") : 0); say $u; $t .= (my $w = $x . $x); say defined $w ? "def" : "undef";', out='u\nu\nu\ndef\n'),
    c('T129-fine', 'TRAPS; D57', 'my $t = "t"; my $u = "u"; my $x = "a"; my $z = "1"; $t .= ($u .= $x); say $u; $t = $t . ($u = $x . $z); say $u; $t .= ($u = $z . $x) . "b"; say $u; $t .= ($u = $x x 2); say $u; $t .= ($u = $x . $z . $x); say $u; say $t;', out='ua\na1\n1a\naa\na1a\ntuaa11abaaa1a\n'),
    c('T130', 'TRAPS; D52', 'my $x = 9007199254740994.0; $x++; say $x;', out='9.007199254741e+15\n', err='Lost precision when incrementing 9007199254740994.000000 by 1'),
    c('T130-edges', 'TRAPS; D52', 'my $p = 9007199254740992.0; my $x = $p; $x--; $x = -$p; $x++; $x = $p; $x++; $x = -$p; $x--; $x = $p + 2; $x--; $x = -$p - 2; $x++; say "done";', out='done\n', err='(?s)^(Lost precision when (in|de)crementing \\S+ by 1 at \\S+ line \\d+\\.\\n){4}$'),
    # ---- building step 6
    c('T131', 'TRAPS; t/README', 'my $i = 9223372036854775806; my $k = 0; while ($k++ < 3) { $i++; } say $i; $i = "zero"; $k = 0; while ($i == 0 && $k++ < 2) { print $k; } say "";', out='9223372036854775809\n12\n', err='(?s)^(Argument "zero" isn\'t numeric in numeric eq \\(==\\) at \\S+ line 2\\.\\n)$'),
    # ---- proposing step 6
    c('T32-next', 'TRAPS; PLAN 6', 'my $i = 0; while ($i++ < 3) { { next; } print $i; } say ""; $i = 0; while ($i++ < 3) { { { last; } print "a"; } print $i; } say ""; { last; say "no"; } say "after";', out='123\na1a2a3\nafter\n'),
    c('T32-if', 'TRAPS; PLAN 6', 'my $i = 0; while ($i++ < 3) { if ($i == 2) { next; } print $i; } say ""; $i = 0; W: while ($i++ < 3) { { last W; } say "no"; } say $i;', out='13\n1\n'),
    c('T64-last', 'TRAPS; PLAN 6', 'my $i = 0; while ($i++ < 3) { do { last; } while (0); say "in ", $i; } say "out";', out='out\n'),
    c('T64-dies', 'TRAPS; PLAN 6', 'my $i = 0; do { last; } while ($i++ < 3); say "out";', out='', err='Can\'t "last" outside a loop block', exit=255),
    c('T119', 'TRAPS; PLAN 6', 'my $i = 0; while ((my $x .= "a") && $i++ < 3) { print $x, " "; } say "";', out='a a a \n'),
    c('T119-body', 'TRAPS; PLAN 6', 'my $i = 0; while ($i < 4) { $i++; next if $i == 2; my $x; $x++; print $x; } say "";', out='111\n'),
    c('T119-scope', 'TRAPS; PLAN 6', 'my $i = 0; while ((my $d = $i++) < 3) { my $d = "s"; print $d; } say ""; for (my $k = 0; $k < 3; $k++) { my $k = 9; print $k; } say "";', out='sss\n999\n'),
    c('T119-gone', 'TRAPS; PLAN 6', 'for (my $i = 0; $i < 3; $i++) { } say $i;', compiles=False, err='Global symbol "\\$i" requires explicit package name'),
    c('T119-modifier', 'TRAPS; PLAN 6', 'my $i = 0; my $x = 5 while $i++ < 3; say $x;', out='\n', err='Use of uninitialized value \\$x in say'),
    c('T120', 'TRAPS; PLAN 6', 'my $i = 0; while ($i++ < 3) { last + 1; } say $i;', out='', err='Label not found for "last 1"', exit=255),
    c('T120-dynamic', 'TRAPS; PLAN 6', 'my $i = 0; my $l = "L"; L: while ($i++ < 3) { last $l; } say $i; $i = 0; L: while ($i++ < 3) { last "L"; } say $i;', out='1\n1\n'),
    c('T120-expression', 'TRAPS; PLAN 6', 'my $i = 0; while ($i++ < 3) { $i == 2 and last; print $i; } say ""; $i = 0; while ($i++ < 3) { my $x = last; } say $i; $i = 0; while ($i++ < 3) { say last; } say $i; $i = 0; while ($i++ < 3) { last while 1; } say $i; $i = 0; while ($i++ < 3) { last() if $i == 2; } say $i;', out='1\n1\n1\n1\n2\n'),
    c('T121', 'TRAPS; PLAN 6', 'my $i = 0; L: say 1; M: if ($i == 0) { say 2; } outer: while ($i++ < 3) { last outer; } say $i; N : while (1) { last N; }', out='1\n2\n1\n'),
    c('T121-missing', 'TRAPS; PLAN 6', 'my $i = 0; say "before"; while ($i++ < 3) { last NOPE; } say $i;', out='before\n', err='Label not found for "last NOPE"', exit=255),
    c('T121-inner', 'TRAPS; PLAN 6', 'my $i = 0; L: while ($i++ < 3) { L: while (1) { last L; } print $i; } say "";', out='123\n'),
    c('T121-two', 'TRAPS; PLAN 6', 'my $i = 0; A: B: while ($i++ < 3) { last A; } say $i;', out='', err='Label not found for "last A"', exit=255),
    c('T121-block', 'TRAPS; PLAN 6', 'my $i = 0; L: { last L; say "no"; } say "after"; loop: { $i++; next loop if $i < 3; } say $i;', out='after\n1\n'),
    c('T122', 'TRAPS; PLAN 6', 'for (my $i = 0, my $j = 9; $i < $j; $i++, $j--) { print $i, $j, " "; } say "";', out='09 18 27 36 45 \n'),
    c('T122-condition', 'TRAPS; PLAN 6', 'my $j; for (my $i = 0, $j = 9; $i < 3, $j > 7; $i++, $j--) { print $i, $j, " "; } say "";', out='09 18 \n', err='Useless use of numeric lt \\(<\\) in void context'),
    c('T122-void', 'TRAPS; PLAN 6', 'my $i = 0; for ($i + 1; $i < 3; $i++) { } for (; $i < 6; $i + 1) { $i++; } say $i;', out='6\n', err='(?s)(Useless use of addition \\(\\+\\) in void context.*){2}'),
    c('T122-my', 'TRAPS; PLAN 6', 'for (my $i = 0; $i < 3; my $k = $i++) { print $i; } say ""; for (my $i = 0; (my $c = $i) < 3; $i++) { print $c; } say ""; foreach (my $i = 0; $i < 3; $i++) { print $i; } say "";', out='012\n012\n012\n'),
    c('T122-next', 'TRAPS; PLAN 6', 'for (my $i = 0; $i < 5; $i++) { next if $i == 2; last if $i == 4; print $i; } say ""; my $n = 0; for (;;) { last if $n++ > 2; } say $n;', out='013\n4\n'),
    c('T123', 'TRAPS; PLAN 6', 'my $i = 0; while () { last if $i++ > 2; } say $i;', out='4\n'),
    c('T123-until', 'TRAPS; PLAN 6', 'my $i = 0; until () { last if $i++ > 2; } say $i;', compiles=False, err='syntax error'),
    c('T124', 'TRAPS; PLAN 6', 'my $u; my $i = 0;\nwhile (\n  $i++ < 2 + ($i > 1 ? $u : 0)) {\n  my $s = 1;\n  my $t = 1;\n}\nsay $i;', out='3\n', err='in addition \\(\\+\\) at \\S+ line 6\\.'),
    c('T124-for', 'TRAPS; PLAN 6', 'my $u; my $i;\nfor ($i = 0;\n  $i < 2 + ($i > 0 ? $u : 0);\n  $i += 1 + ($i > 5 ? $u : 0)) {\n  my $t = 1;\n}\nsay $i;', out='2\n', err='in addition \\(\\+\\) at \\S+ line 3\\.'),
    c('T124-postfix', 'TRAPS; PLAN 6', 'my $u; my $i = 0;\n$i++\n  while\n  $i < 2 + ($i > 0 ? $u : 0);\nsay $i;', out='2\n', err='in addition \\(\\+\\) at \\S+ line 3\\.'),
    c('T112-loops', 'TRAPS; D53; PLAN 6', 'my $i = 0; while ($i = 5) { last; } until ($i = 5) { last; } for (; $i = 5; ) { last; } $i++ while $i = 0; say $i;', out='0\n', err='(?s)(Found = in conditional.*){4}'),
    c('PLAN6-postfix', 'PLAN 6', 'my $i = 5; say $i++ while $i < 3; say "after ", $i; my $t = 0; $i = 0; $t += $i while $i++ < 4; say $t; $i = 10; $i-- until $i <= 3; say $i;', out='after 5\n10\n3\n'),
    c('PLAN6-labels', 'PLAN 6', 'my $i = 0; OUTER: while ($i++ < 3) { my $j = 0; while ($j++ < 3) { next OUTER if $j == 2; print $i, $j, " "; } } say ""; $i = 0; OUTER: while ($i++ < 3) { my $j = 0; INNER: while ($j++ < 3) { last OUTER if $i == 2; print $i, $j, " "; } } say "";', out='11 21 31 \n11 12 13 \n'),
    c('PLAN6-cut', 'PLAN 6', 'my $i = 0; while ($i < 3) { $i++; } continue { print "c"; } say ""; $i = 0; while ($i < 3) { $i++; redo if $i == 1; } say $i; for my $k (1, 2) { print $k; } for (1, 2) { print "x"; } say "";', out='ccc\n3\n12xx\n'),
    c('T115', 'TRAPS; D50', 'say(!(undef) == 1);', out='1\n', err='Possible precedence problem between ! and numeric eq'),
    c('T115-more', 'TRAPS; D50', 'say(! defined 1 == 0); say(+!defined(1) le 1);', out='1\n1\n', err='(?s)Possible precedence problem between ! and numeric eq.*between ! and string le'),
    c('T115-quiet', 'TRAPS; D50', 'say(!1 == 0); say((!defined(1)) == 0); say(!defined(1) <=> 0); say(!defined(1) == !1); say(!(undef) + 0 == 1);', out='1\n1\n0\n1\n1\n'),
    # ---- found by the review of step 2
    c('T91', 'TRAPS', 'say 1;\nsay 1.' + '0' * 249 + ';', compiles=False, err='Number too long'),
    c('T91-250', 'TRAPS', 'say 1.' + '0' * 248 + '; say 0x' + '0' * 300 + '1F;', out='1\n31\n'),
    c('T92-fresh', 'TRAPS; PLAN 3', 'my $x = 10000000000000000; say $x + 1.0; say $x * 3.0; say 10000000000000000 + 1.0;', out='10000000000000001\n30000000000000000\n10000000000000001\n'),
    c('T92-used', 'TRAPS; PLAN 3', 'my $x = 10000000000000000; my $t = $x / 3; say $x + 1.0; say $x * 3.0; say $x + 1;', out='1e+16\n3e+16\n10000000000000001\n'),
    c('T92-odd', 'TRAPS', 'my $x = 9007199254740993; my $t = $x / 3; say $x + 1.0; my $y = 9223372036854775807; $t = $y / 3; say $y - 1.0;', out='9007199254740994\n9223372036854775806\n'),
    c('T92-other', 'TRAPS', 'my $i = 10000000000000000; my $u = $i / 3; my $one = 1.0; my $v = $one % 7; say $i + $one;', out='10000000000000001\n'),
    c('T93-fresh', 'TRAPS', 'my $x = -9007199254740991.0; $x--; say $x - 1;', out='-9.00719925474099e+15\n'),
    c('T93-used', 'TRAPS', 'my $x = -9007199254740991.0; my $t = $x % 7; $x--; say $x - 1;', out='-9007199254740993\n'),
    c('T79-more', 'TRAPS', 'my $x = 0.0; say unpack("H*", pack("d", -$x)); say sprintf("%a", -$x); my $y = 0.0; my $t = $y % 7; say unpack("H*", pack("d", -$y)); say sprintf("%a", -$y);', out='0000000000000080\n-0x0p+0\n0000000000000000\n0x0p+0\n'),
    # ---- DECISIONS.md
    c('D13-catch', 'D13', 'my $z = 0; try { say 1 / $z } catch ($e) { say "caught" }', out='caught\n'),
    c('D14-late', 'D14; BACKGROUND', 'my $r = [0]; sub f($v) { $r->[0] = $v; return $v } say f(1), $r->[0], f(0), $r->[0];', out='1000\n'),
    c('D14-element', 'D14', 'my @a = (1); say $a[0] + ($a[0] = 10) + $a[0];', out='30\n'),
    c('D15-abc', 'D15', 'say "abc" + 1;', out='1\n', err="isn't numeric"),
    c('D15-undef', 'D15', 'my $u; say $u + 1;', out='1\n', err='uninitialized'),
    c('D15-interp', 'D15', 'my $u; say "x: $u";', out='x: \n', err='uninitialized'),
    c('D15-substr', 'D15', 'my $s = "abc"; my $t = substr($s, 5); say defined $t ? "def" : "undef";', out='undef\n', err='substr outside of string'),
    c('D15-my-twice', 'D15; PLAN 5', 'my $x; my $x; say "ran";', out='ran\n', err='masks earlier declaration'),
    c('D15-12', 'D15', 'say "12" + 1; say "3 " + 1;', out='13\n4\n'),
    c('D15-count', 'D15', 'my %count; my $word = "w"; $count{$word}++; say $count{$word};', out='1\n'),
    c('D15-plus-eq', 'D15', 'my %total; my $k = "k"; $total{$k} += 5; my $s; $s .= "x"; say $total{$k}, $s;', out='5x\n'),
    c('D17-rewrite', 'D17; BACKGROUND', 'my @a = (1,2,3); for my $x (@a) { $x *= 2 } say "@a";', out='2 4 6\n'),
    c('D18-list', 'D18', 'sub a() { return (4, 5, 6) } my $x = a(); say $x;', out='6\n'),
    c('D21-say', 'D21', 'sub say($x) { print "mine\\n" } sub defined($x) { return "mine" } say(defined(1));', out='1\n'),
    c('D21-print', 'D21', 'sub print($x) { say "mine" } print("x\\n");', out='x\n'),
    c('D23-unsigned', 'D23; PLAN 0', 'say 9223372036854775807 + 1; say 9223372036854775808;', out='9223372036854775808\n9223372036854775808\n'),
    c('D23-float', 'D23', 'say 5_000_000_000 * 5_000_000_000;', out='2.5e+19\n'),
    c('D23-mod', 'D23; PLAN 1', 'say -7 % 3; say 7 % -3;', out='2\n-2\n'),
    c('D23-values', 'D23', 'say 1e15 + 1; say 1e15 * 10; say 1e16 + 1;', out='1000000000000001\n10000000000000000\n1e+16\n'),
    c('D23-div', 'D23', 'say 7 / 2;', out='3.5\n'),
    c('D23-history-compare', 'D23', 'my $x = 1e15; my $c = $x > 1; say $x;', out='1000000000000000\n'),
    c('D23-history-mod', 'D23', 'my $x = 1e15; my $c = $x % 7; say $x;', out='1000000000000000\n'),
    c('D23-history-int', 'D23', 'my $x = 1e15; my $c = int($x); say $x;', out='1000000000000000\n'),
    c('D23-history-index', 'D23', 'my @a = (1); my $x = 1e15; my $c = $a[$x]; say $x;', out='1000000000000000\n'),
    c('D23-history-sort', 'D23', 'my $x = 1e15; my @s = sort { $a <=> $b } ($x, 2); say $x;', out='1000000000000000\n'),
    c('D23-string-history', 'D23', 'my $h = "1e16"; my $c = $h > 0.5; say $h + 1;', out='1e+16\n'),
    c('D12-die', 'D12', 'say "before"; die "stopped\\n";', out='before\n', err='stopped', exit=255),
    # ---- PLAN.md
    c('P1-plus', 'PLAN 1; SURFACE', 'say +(1 + 2) * 3;', out='9\n'),
    c('P1-min', 'PLAN 1', 'say -9223372036854775807 - 1;', out='-9223372036854775808\n'),
    c('P2-sum', 'PLAN 2', 'say 0.1 + 0.2; say 1e16;', out='0.3\n1e+16\n'),
    c('P2-inf', 'PLAN 2', 'say 9**9**9; say -9**9**9; say 9**9**9 - 9**9**9;', out='Inf\n-Inf\nNaN\n'),
    c('P2-mod', 'PLAN 2', 'say 10 % 3.7;', out='1\n'),
    c('P2-underscores', 'PLAN 2', 'say 1__0;', out='10\n', err='Misplaced _ in number'),
    c('P2-hex', 'PLAN 2', 'say 0x1_0000_0000;', out='4294967296\n', err='some'),
    c('P2-literals', 'PLAN 2', 'say 0o17; say .5; say 1.; say 1e3;', out='15\n0.5\n1\n1000\n'),
    c('P3-quiet', 'PLAN 3', 'say "3 " + 0; say " 3" + 0; say "1e3" + 0; say ".5" + 0; say "+3" + 0; say "Inf" + 0; say "0 but true" + 5;', out='3\n3\n1000\n0.5\n3\nInf\n5\n'),
    c('P3-empty', 'PLAN 3', 'say "" + 0;', out='0\n', err="isn't numeric"),
    c('P3-12abc', 'PLAN 3', 'say "12abc" + 0;', out='12\n', err="isn't numeric"),
    c('P3-0x10', 'PLAN 3', 'say "0x10" + 0;', out='0\n', err="isn't numeric"),
    c('P4-bool', 'PLAN 4', 'say true; say "[" . false . "]"; say false + 0;', out='1\n[]\n0\n'),
    c('P8-args', 'PLAN 8', 'sub f($x) { return $x } say "before"; f(1, 2);', out='before\n', err='Too many arguments for subroutine', exit=255),
    c('P9-past', 'PLAN 9', 'my @a = (1); say defined $a[5] ? "def" : "undef"; say scalar(@a); $a[3] = 1; say scalar(@a);', out='undef\n1\n4\n'),
    c('P13-write', 'PLAN 13; SURFACE', 'my %h; $h{a}{b} = 1; push $h{k}->@*, 1; say join ",", sort keys %h;', out='a,k\n'),
    # ---- SURFACE.md
    c('S-undef-quiet', 'SURFACE', 'my ($p, $q, $r, $s, $t, $u); $p += 1; $q -= 1; $r .= "x"; $s ||= 2; $t //= 3; $u++; say "$p $q $r $s $t $u";', out='1 -1 x 2 3 1\n'),
    c('S-undef-div', 'SURFACE', 'my $x; $x /= 2; say $x;', out='0\n', err='uninitialized'),
    c('S-undef-pow', 'SURFACE', 'my $x; $x **= 2; say $x;', out='0\n', err='uninitialized'),
    c('S-undef-mod', 'SURFACE', 'my $x; $x %= 2; say $x;', out='0\n', err='uninitialized'),
    c('S-undef-x', 'SURFACE', 'my $x; $x x= 2; say "[$x]";', out='[]\n', err='uninitialized'),
    c('S-chain', 'SURFACE', 'my $x = 5; say 1 < $x < 10 ? "y" : "n"; say "a" lt "b" lt "c" ? "y" : "n";', out='y\ny\n'),
    c('S-given', 'SURFACE', 'my $x = 1; given ($x) { when (1) { say "one" } }', compiles=False, err='syntax error'),
    c('S-refmy', 'SURFACE', 'my $y = 1; \\my $x = \\$y; say $x;', compiles=False, err='some'),
    c('S-builtins', 'SURFACE', 'say ceil(1.2), floor(1.8), "[", trim("  a "), "]"; for my ($i, $v) (indexed "p", "q") { say "$i=$v" } my $keep = []; my $r = $keep; say reftype($r), defined blessed($r) ? 1 : 0, refaddr($r) > 0 ? 1 : 0; weaken($r); say is_weak($r) ? 1 : 0; unweaken($r); say is_tainted($r) ? 1 : 0;', out='21[a]\n0=p\n1=q\nARRAY01\n1\n0\n'),
    c('S-qw-comma', 'SURFACE', 'my @w = qw(a, b); say scalar(@w);', out='2\n', err='Possible attempt to separate words with commas'),
    c('S-symref', 'SURFACE', 'my $n = "x"; say "before"; say $$n;', out='before\n', err='as a SCALAR ref while "strict refs"', exit=255),
    c('S-defer', 'SURFACE', 'use feature "defer"; { defer { say "later" } say "now" }', out='now\nlater\n', err='defer is experimental'),
    c('S-finally', 'SURFACE', 'try { say "t" } catch ($e) { } finally { say "f" }', out='t\nf\n', err='try/catch/finally is experimental'),
    c('S-module-true', 'SURFACE', 'BEGIN { open my $f, ">", "M.pm" or die; print $f "package M; use v5.42; sub f() { return 7 } 0;\\n"; close $f } use lib "."; use M; say M::f();', out='7\n'),
    # ---- BACKGROUND.md, CLAUDE.md
    c('B-lvalue', 'BACKGROUND', 'my $x; ($x = 5) += 2; say $x;', out='7\n'),
    c('B-incr', 'BACKGROUND', 'my $s = "Zz9"; $s++; say $s;', out='AAa0\n'),
    c('B-pow', 'BACKGROUND; CLAUDE', 'say 2 ** 62;', out='4.61168601842739e+18\n'),
    # ---- found proposing step 8
    c('T1-args', 'TRAPS; PLAN 8', 'my $x = 1; sub set() { $x = 9; return 0 } sub show($p, $q) { return $p } say show($x, set()); $x = 1; say show($x + 0, set()); $x = 1; say show($x, $x++); $x = 1; say show($x, $x = 5); $x = 1; say show($x++, $x);', out='9\n1\n2\n5\n1\n'),
    c('T1-return', 'TRAPS; PLAN 8', 'my $total = 5; sub step() { $total += 100; return 1 } sub get() { return $total } sub get2() { $total } say get() + step(); $total = 5; say get2() + step(); $total = 5; sub show($p, $q) { return $p } say show(get(), step()); $total = 5; say show(get2(), step());', out='6\n6\n5\n5\n'),
    c('T19-more', 'TRAPS; PLAN 8', 'sub f($x) { if ($x) { "yes" } } say "[" . f(0) . "]"; say "[" . f(5) . "]"; sub g($c) { return "yes" if $c; } say "[" . g(0) . "]"; say "[" . g("") . "]"; sub mx($p, $q) { if ($p > $q) { $p } else { $q } } say mx(1, 2); sub h() { { 7 } } say h(); sub k($c) { unless ($c) { 8 } } say k(3);', out='[0]\n[yes]\n[0]\n[]\n2\n7\n3\n'),
    c('T132', 'TRAPS; PLAN 8', 'my $x = "a"; sub ch() { $x = "b"; return "c" } say $x . "-" . ch(); $x = "a"; say "<" . $x . ch() . $x; $x = "a"; my $t = "t"; $t .= $x . ch(); say $t; $x = "a"; say(($x . "-") . ch());', out='b-c\n<bcb\ntbc\nb-c\n'),
    c('T132-two', 'TRAPS; PLAN 8', 'my $x = "a"; sub ch() { $x = "b"; return "c" } say $x . ch();', out='bc\n'),
    c('T133', 'TRAPS; PLAN 8', 'sub f() { return; } sub e() { } sub g($x = "default") { return defined($x) ? "given $x" : "undef" } say g(f()); say g(e()); my $v = f(); say defined($v) ? "d" : "u"; $v = e(); say defined($v) ? "d" : "u"; say f(); say e(); say "[" . (defined(f()) ? 1 : 0) . "]";', out='given default\ngiven default\nu\nu\n\n\n[0]\n'),
    c('T134', 'TRAPS; PLAN 8', 'bump(); my $x; say defined($x) ? "d[$x]" : "u"; sub bump() { $x++ }', out='d[1]\n'),
    c('T134-not-yet', 'TRAPS; PLAN 8', 'sub bump() { $x++ } my $x;', compiles=False, err='Global symbol "\\$x" requires explicit package name'),
    c('T135', 'TRAPS; PLAN 8', 'sub e($p) { return $p + 10 } my $n = -e(2); say defined($n) ? "d[$n]" : "u"; $n = - e(2); say $n; say -(e(2)); sub ee($p) { return $p + 10 } say -ee(2);', out='u\n-12\n-12\n-12\n'),
    c('T135-binary', 'TRAPS; PLAN 8', 'sub f($x) { return $x + 1 }\nsay 5-f(2);', compiles=False, err='syntax error at .* line 3, near "5-f"'),
    c('T136-after', 'TRAPS; PLAN 8', 'sub f($x) { return $x + 1 } say f (1); print f (1); print "\\n"; my $r = f (1) * 3; say $r;', out='2\n2\n6\n'),
    c('T136-before', 'TRAPS; PLAN 8', 'say f (1); sub f($x) { return $x + 1 }', compiles=False, err='Bareword filehandle "f" not allowed'),
    c('T136-touching', 'TRAPS; PLAN 8', 'say f(1); say F(1); my $r = f\n  (1); say $r; $r = f (1) + 1; say $r; sub f($x) { return $x + 1 } sub F($x) { return $x + 1 }', out='2\n2\n2\n3\n'),
    c('T136-v', 'TRAPS; PLAN 8', 'sub v65() { return 1 } say v65();', out='1\n'),
    c('T136-v-before', 'TRAPS; PLAN 8', 'say v65(); sub v65() { return 1 }', compiles=False, err='syntax error at .* near "v65\\("'),
    c('T137', 'TRAPS; PLAN 8', 'sub f($x, $y) { return $x + $y } say f(1,,2); say f(1, 2,); sub g($x, $y,) { return $x } say g(1, 2);', out='3\n3\n1\n'),
    c('T137-leading', 'TRAPS; PLAN 8', 'sub f($x, $y) { return $x + $y } say f(,1,2);', compiles=False, err='syntax error'),
    c('T28-warns', 'TRAPS; PLAN 8', 'sub trim($p) { return "mine" } say trim(" a ");', out='mine\n', err='(?s)Prototype mismatch: sub trim.*Subroutine trim redefined'),
    c('T28-lc', 'TRAPS; PLAN 8', 'sub lc($x) { return "mine" } say lc("A");', out='a\n', err='Ambiguous call resolved as CORE::lc'),
    c('T28-special', 'TRAPS; PLAN 8', 'sub BEGIN() { say "begin" } sub END() { say "end" } sub AUTOLOAD() { say "auto"; return 1 } say "x"; nosuch();', out='begin\nx\nauto\nend\n'),
    c('T28-fine', 'TRAPS; PLAN 8', 'sub x($p) { return $p } say x(3); sub any($p) { return "mine" } say any(1); sub main() { return "m" } say main(); sub STDOUT($p) { return $p + 1 } say STDOUT(1); sub L1() { return 1 } my $i = 0; L1: while ($i < 1) { $i++; next L1; } say L1();', out='3\nmine\nm\n2\n1\n'),
    c('T138', 'TRAPS; PLAN 8', 'my $y = 10; sub f($x = $y, $y = 2) { return "$x $y" } say f(); my $x = 3; sub g($x = $x) { return $x } say g();', out='10 2\n3\n'),
    c('T138-none', 'TRAPS; PLAN 8', 'sub f($x = $x) { return $x } say f();', compiles=False, err='Global symbol "\\$x" requires explicit package name'),
    c('T139', 'TRAPS; PLAN 8', 'sub a1() { return (5) + 1 } say a1(); sub a2() { return(5) + 1 } say a2(); sub a4($c) { $c and return "t"; return "f" } say a4(1), a4(0); sub f() { my $x = return 5; return 9 } say f(); sub g() { return 1 + return 2 } say g(); sub h($x = return 7) { return $x } say h(); say h(1);', out='6\n6\ntf\n5\n2\n7\n1\n'),
    c('T139-or', 'TRAPS; PLAN 8', 'sub a5() { my $v = 3; return $v or 9 } say a5();', out='3\n', err='Possible precedence issue with control flow operator \\(return\\)'),
    c('T139-top', 'TRAPS; PLAN 8', 'say "a"; return; say "b";', out='a\n', err="Can't return outside a subroutine", exit=255),
    c('T140', 'TRAPS; PLAN 8', 'sub f() { say "hi" } my $x = f(); say $x; sub g() { print "" } say g(); sub w() { my $i = 0; while ($i < 3) { $i++ } } my $v = w(); say defined($v) ? "d[$v]" : "u";', out='hi\n1\n1\nd[]\n'),
    c('D70', 'DECISIONS', 'use builtin "is_bool"; sub f() { say "hi" } sub g() { print "" } my $x = f(); say is_bool($x) ? "bool" : "not"; $x = g(); say is_bool($x) ? "bool" : "not"; say f() + g(); sub h($c) { say "hi" if $c } $x = h(0); say "[$x]";', out='hi\nbool\nbool\nhi\n2\n[0]\n', err='is experimental'),
    c('T140-last', 'TRAPS; PLAN 8', 'sub a1() { my $x = 5; } say a1(); sub a2() { my $x; } my $v = a2(); say defined($v) ? "d" : "u"; my $i = 3; sub a3() { $i++ } say a3(); say $i; sub a4($x) { $x * 2 } say a4(4); sub a5() { 42; } say a5();', out='5\nu\n3\n4\n8\n42\n'),
    c('T140-useless', 'TRAPS; PLAN 8', 'sub f($x) { $x * 2; return 1 } say f(2);', out='1\n', err='Useless use of multiplication \\(\\*\\) in void context'),
    c('T140-quiet', 'TRAPS; PLAN 8', 'sub f($x) { if ($x) { $x * 2 } } f(2); sub h() { "s" } h(); sub k($x) { $x } k(1); say "ok";', out='ok\n'),
    c('T141', 'TRAPS; PLAN 8', 'sub f($x, $x) { return $x } say f(1, 2);', out='2\n', err='"my" variable \\$x masks earlier declaration in same scope'),
    c('T141-my', 'TRAPS; PLAN 8', 'sub f($x) { my $x = 5; return $x } say f(1);', out='5\n', err='"my" variable \\$x masks earlier declaration in same scope'),
    c('T141-file', 'TRAPS; PLAN 8', 'my $x = 1; sub f($x) { $x++; return $x } say f(5); say $x; sub g($p) { $p = $p * 2; $p++; return $p } my $v = 4; say g($v); say $v;', out='6\n1\n9\n4\n'),
    c('T142-99', 'TRAPS; PLAN 8', 'sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(98);', out='98\n'),
    c('T142-100', 'TRAPS; PLAN 8', 'sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(99);', out='99\n', err='^Deep recursion on subroutine "main::d" at \\S+ line 2\\.\\n$'),
    c('T142-mutual', 'TRAPS; PLAN 8', 'sub ev($n) { return $n == 0 ? 1 : od($n - 1) } sub od($n) { return $n == 0 ? 0 : ev($n - 1) } say ev(150);', out='1\n'),
    c('T142-mutual-deep', 'TRAPS; PLAN 8', 'sub ev($n) { return $n == 0 ? 1 : od($n - 1) } sub od($n) { return $n == 0 ? 0 : ev($n - 1) } say ev(250);', out='1\n', err='(?s)Deep recursion on subroutine "main::ev".*Deep recursion on subroutine "main::od"'),
    c('T142-pragma', 'TRAPS; PLAN 8', "no warnings 'recursion'; sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(5000);", out='5000\n'),
    c('T142-scope', 'TRAPS; PLAN 8', 'sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } { no warnings "recursion"; say d(200); } no warnings "recursion"; say d(200);', out='200\n200\n', err='(?s)(Deep recursion on subroutine "main::d".*){2}'),
    c('T142-inside', 'TRAPS; PLAN 8', 'sub d($n) { no warnings "recursion"; return $n == 0 ? 0 : 1 + d($n - 1) } say d(200);', out='200\n'),
    c('PLAN8-arity', 'PLAN 8', 'sub f($x, $y) { return $x } say "a";\nsay f(1);', out='a\n', err="Too few arguments for subroutine 'main::f' \\(got 1; expected 2\\) at \\S+ line 3\\.", exit=255),
    c('PLAN8-arity-many', 'PLAN 8', 'sub f($x, $y = 2) { return $x + $y } say f(1); say f(1, 5);\nsay f(1,\n2, 3);', out='3\n6\n', err="Too many arguments for subroutine 'main::f' \\(got 3; expected at most 2\\) at \\S+ line 3\\.", exit=255),
    c('PLAN8-arity-order', 'PLAN 8', 'sub f($x) { return $x } sub loud() { say "loud"; return 1 } say f(loud(), loud());', out='loud\nloud\n', err='Too many arguments', exit=255),
    c('PLAN8-defaults', 'PLAN 8', 'sub f($x //= 7, $y ||= 8) { return "$x,$y" } say f(); say f(undef, 0); say f(0, ""); say f(1, 2); sub g($x, $y = $x * 2) { return $y } say g(4); say g(4, 1); my $n = 0; sub h($x = $n++) { return $x } say h(); say h(9); say h(); say $n;', out='7,8\n7,8\n0,8\n1,2\n8\n1\n0\n9\n1\n2\n'),
    c('PLAN8-placeholders', 'PLAN 8', 'sub f($, $y) { return $y } say f(1, 2); sub g($=) { return "g" } say g(); say g(1); sub h($ = 5, $z = 6) { return $z } say h(); say h(1,2); my $n = 0; sub k($ = $n++) { return "k" } k(); k(1); k(); say $n; sub m2($//=, $||=) { return "m" } say m2();', out='2\ng\ng\n6\n2\n2\nm\n'),
    c('PLAN8-mandatory', 'PLAN 8', 'sub f($x = 1, $y) { return $x }', compiles=False, err='Mandatory parameter follows optional parameter'),
    c('PLAN8-default-call', 'PLAN 8', 'sub f($n, $acc = one()) { return $n == 0 ? $acc : f($n - 1, $acc * 2) } sub one() { return 1 } say f(10); sub g($x, $y = ($x = 9)) { return "$x $y" } say g(1); say g(1, 2);', out='1024\n9 9\n1 2\n'),
    c('PLAN8-redefined', 'PLAN 8', 'sub f() { return 1 } sub f() { return 2 } say f();', out='2\n', err='Subroutine f redefined'),
    c('PLAN8-undefined', 'PLAN 8', 'say "before"; g(1); say "after";', out='before\n', err='Undefined subroutine &main::g called', exit=255),
    c('PLAN8-bare', 'PLAN 8', 'say "a"; f; sub f() { say "f" }', compiles=False, err='Bareword "f" not allowed'),
    c('PLAN8-forms', 'PLAN 8', 'sub f ($x) { return $x } sub g\n($x)\n{ return $x } say f(1), g(2); sub h($x){return $x} say h(3); sub k() { return 1 }; say k(); sub a3($c) { return 1 if $c; return 2 } say a3(1), a3(0);', out='12\n3\n1\n12\n'),
    c('PLAN8-return-loop', 'PLAN 8', 'sub f() { my $i = 0; while (true) { $i++; return $i if $i > 3; } } say f(); sub g() { my $i = 0; while ($i < 5) { $i++; next if $i < 3; return $i; } return -1 } say g(); sub v() { return 5 } v(); v() if true; say "ok";', out='4\n3\nok\n'),
    c('PLAN8-lines', 'PLAN 8', 'sub f() { return 1 } my $u; say "a";\nmy $r = f()\n  + $u;\nsub g($w) {\n  return 1 + $w;\n}\n$r = g(undef);', out='a\n', err='(?s)in addition \\(\\+\\) at \\S+ line 3\\..*in addition \\(\\+\\) at \\S+ line 6\\.'),
    c('PLAN8-not-perl', 'PLAN 8', 'sub n(:$x) { }', compiles=False, err="A signature parameter must start with '\\$', '@' or '%'"),
    c('PLAN8-underscore', 'PLAN 8', 'sub f($_) { return 1 }', compiles=False, err="Can't use global \\$_ in subroutine signature"),
    c('PLAN8-deep', 'PLAN 8', "no warnings 'recursion'; sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(1000000);", out='1000000\n'),
    # ---- found by the review of step 8
    c('T143', 'TRAPS; PLAN 8', 'sub g($p = "d") { return "[" . $p . "]" } sub cnt($p = "-", $q = "-", $r = "-") { return $p . "," . $q . "," . $r } sub three() { return ("a") x 3 } sub last2($x) { ($x) x 2 } my $n = 0; say g(("a") x $n); say cnt(("a") x $n, "z"); say cnt(("a") x 2); say cnt(1 ? ("a") x 2 : "b"); say cnt(0 || ("a") x 2); say cnt(three()); say cnt(last2("k")); my $s = three(); say $s; sub d($x = ("a") x 2) { return $x } say d();', out='[d]\nz,-,-\na,a,-\na,a,-\na,a,-\na,a,a\nk,k,-\naaa\naa\n'),
    c('T144', 'TRAPS; PLAN 8', 'my $g = 1; sub bump() { $g = 9; return 5 } sub f($x //= bump(), $y = 0) { return $x . "," . $y } say f(undef, $g); $g = 1; sub h($x ||= bump(), $y = 0) { return $x . "," . $y } say h(0, $g); $g = 1; say f(undef, $g + 0);', out='5,9\n5,9\n5,1\n'),
    c('T145', 'TRAPS; PLAN 8', 'sub a($x, $c) { $x * 2 if $c } sub b($x, $c) { $x++ if $c } sub c($x, $c) { $x = 7 unless $c } sub d($x, $c) { a($x, 1) if $c } say "[" . a(4, 1) . "]"; say "[" . a(4, 0) . "]"; say "[" . a(4, "") . "]"; say "[" . b(4, 0) . "]"; say "[" . c(4, 3) . "]"; say "[" . d(4, 0) . "]"; a(1, 1); a(1, 0);', out='[8]\n[0]\n[]\n[0]\n[3]\n[0]\n'),
    c('T146', 'TRAPS; PLAN 8', 'sub none() { return; } sub show($p) { return defined($p) ? "[" . $p . "]" : "U" } sub cnt($p = "-", $q = "-") { return show($p) . show($q) } say cnt((none())); say cnt(+none()); say cnt((1 and none())); say cnt((0 or none())); say cnt(1 && none()); say cnt(none() || none()); say cnt(1 ? none() : 0); say cnt((none()), "z"); my $v = (none()); say show($v); say cnt((1 xor none())); say cnt(!none());', out='[-][-]\n[-][-]\n[-][-]\n[-][-]\n[-][-]\n[-][-]\n[-][-]\n[z][-]\nU\n[1][-]\n[1][-]\n'),
    c('T136-brackets', 'TRAPS; PLAN 8', 'say((f (1)));\nsub f($x) { return $x + 1 }', compiles=False, err='syntax error at .* near "f \\("'),
    c('T136-brackets-after', 'TRAPS; PLAN 8', 'sub f($x) { return $x + 1 } say((f (1)));', out='2\n'),
    c('T136-not-first', 'TRAPS; PLAN 8', 'say(+(f (1))); say 1 + f (1); say g(f (1)); my $r = (f (1)); say $r; sub f($x) { return $x + 1 } sub g($x) { return $x }', out='2\n3\n2\n2\n'),
    c('T136-v-underscore', 'TRAPS; PLAN 8', 'say v1_0(); sub v1_0() { return 1 }', compiles=False, err='syntax error at .* near "v1_0\\("'),
    c('T136-v-fine', 'TRAPS; PLAN 8', 'say v_1(), v1a(), vv1(), V1(); sub v_1() { return 1 } sub v1a() { return 2 } sub vv1() { return 3 } sub V1() { return 4 }', out='1234\n'),
    c('T28-for', 'TRAPS; PLAN 8', 'sub for($p) { return $p + 10 }\nmy $r = 1 + for(3);', compiles=False, err='syntax error at .* near "\\+ for"'),
    c('T135-t', 'TRAPS; PLAN 8', 'sub t($p) { return $p + 10 } my $n = -t(2); say defined($n) ? "d[" . $n . "]" : "u";', out='d[]\n'),
    c('T147', 'TRAPS; PLAN 8', 'bump(); my $x += 10; say $x; tag(); my $s .= "a"; say $s; one(); my $d //= 10; say $d; sub bump() { $x++ } sub tag() { $s = "q" } sub one() { $d = 1 }', out='11\nqa\n1\n'),
    c('T148', 'TRAPS; PLAN 8', 'my $n; sub v($x) { $x * 2 } say "a";\nv($n);', out='a\n', err='Use of uninitialized value \\$x in multiplication \\(\\*\\)'),
    c('T132-not-a-rule', 'TRAPS; PLAN 8', 'my $x = "a"; sub ch() { $x = "b"; return "c" } say "<" . ($x . "-") . ch(); $x = "a"; say(($x . "-") . ch());', out='<a-c\nb-c\n'),
    # ---- found building step 8
    c('PLAN8-bare-call', 'PLAN 8; t/962', 'sub f() { return 1 }\nmy $x = f + 1;', out='', err="Too many arguments for subroutine 'main::f' \\(got 1; expected 0\\)", exit=255),
    c('PLAN8-for-call', 'PLAN 8; D74', 'my $n = 0; sub init() { $n = 5; } sub step() { $n++; } for (init(); $n < 8; step()) { print $n; } say "";', out='567\n'),
    c('PLAN8-append', 'PLAN 8; D74', 'my $x = "a"; sub set() { $x = "b"; return 3 } $x .= set(); say $x;', out='b3\n'),
    c('PLAN8-collatz', 'PLAN 8', 'sub collatz($n, $steps = 0) { return $steps if $n == 1; return collatz($n % 2 ? $n * 3 + 1 : $n / 2, $steps + 1); } say collatz(27);', out='111\n', err='Deep recursion on subroutine "main::collatz"'),
    c('PLAN8-no-semicolon', 'PLAN 8', 'sub double($x) { $x * 2 } say double(4); if (true) { say "a" }', out='8\na\n'),
    # ---- found proposing step 9
    c('T5-more', 'TRAPS; PLAN 9', 'my @a = (1,2,3); my $k = 0; for my $x (@a) { push @a, $x + 10 if $k++ < 2; print $x, " "; } say scalar(@a); @a = (1,2,3,4); for my $x (@a) { shift @a; print $x, " "; } say ""; @a = (1,2,3); for my $x (@a) { @a = (7,8,9) if $x == 1; print $x, " "; } say "";', out='1 2 3 11 12 5\n1 3 \n1 8 9 \n'),
    c('T5-reach', 'TRAPS; PLAN 9', 'my @a = (1,2); my @b = (3,4); for my $x (@a, @b) { $b[0] = 9; print $x; } say ""; for my $x (@a[0,1]) { $a[1] = 7; print $x; } say ""; my $c = 1; for my $x ($c ? @a : @b) { $a[1] = 5; print $x } say ""; for my $x ($a[0], $a[1]) { $a[1] = 6; print $x } say ""; for my $x (@a, ()) { $a[0] = 8; print $x } say "";', out='1294\n17\n15\n16\n86\n'),
    c('T5-sub', 'TRAPS; PLAN 9', 'my @a = (1,2,3); sub poke() { $a[2] = 30; return 0; } for my $x (@a) { poke(); print $x, " " } say "";', out='1 2 30 \n'),
    c('T5-range', 'TRAPS; PLAN 9', 'my $n = 3; for my $i (1..$n) { $n = 10; print $i; } say ""; my @a = (1,2,3); for my $i (0..$#a) { push @a, 0 if $i == 0; print $i; } say ""; for my $i (1.5..3.5) { print $i } say ""; for my $i (3..1) { print $i } say "none"; for my $i (1..3) { $i++; print $i } say "";', out='123\n012\n123\nnone\n234\n'),
    c('T5-alias', 'TRAPS; PLAN 9', 'my @a = (1,2,3); for my $x (@a) { $x *= 2; } say $a[0], $a[1], $a[2];', out='246\n'),
    c('T13-more', 'TRAPS; PLAN 9', 'my ($p,$q)=(1,2); for my $x ($p,$q) { $p = 7; print $x } say ""; for my $x ($p + 0, $q) { $q = 9; print $x } say "";', out='72\n79\n'),
    c('T14-more', 'TRAPS; PLAN 9', 'my $x = 10; for $x (1,2) { print $x } say $x; for (1,2) { print "x" } say "";', out='1210\nxx\n'),
    c('T149', 'TRAPS; PLAN 9', 'my @a = (1,2,3); say $a[0] + ($a[0] = 10) + $a[0]; @a = (1,2,3); say $a[0] + shift(@a); @a = (1,2,3); say $a[0] . "-" . shift(@a); @a = (1,2,3); say $a[2] + pop(@a); @a = (1,2,3); sub chg() { $a[0] = 50; return 1 } say $a[0] + chg(); @a = (1,2,3); say $a[1] * splice(@a, 0, 1);', out='30\n2\n1-1\n6\n51\n2\n'),
    c('T149-freed', 'TRAPS; PLAN 9', 'my @a = (1,2,3); say $a[0] + (@a = (7,8))[0];', out='7\n', err='Use of uninitialized value in addition'),
    c('T149-count', 'TRAPS; PLAN 9', 'my @a = (1,2,3); sub grow() { push @a, 9; return 1 } say @a + grow(); say scalar(@a) + grow(); say $#a + grow();', out='4\n5\n5\n'),
    c('T149-args', 'TRAPS; PLAN 9', 'my @a = (1,2); sub bump() { $a[1] = 9; return 5 } sub f($x //= bump(), $y = 0) { return "$x,$y" } say f(undef, $a[1]); @a = (undef, 2); say f(@a); @a = (1,2,3); sub two($p, $q) { return "$p|$q" } say two($a[0], shift(@a)); @a = (1,2,3); sub chg() { $a[0] = 50; return 1 } say two($a[0], chg());', out='5,9\n5,9\n1|1\n50|1\n'),
    c('T150', 'TRAPS; PLAN 9', 'my @a = (1,2,3); my @e; my @f = @a || (9); say scalar(@f), $f[0]; my @d = @e || (1,2); say scalar(@d); my $v = @e || 7; say $v; say @a && "t";', out='13\n2\n7\nt\n'),
    c('T151', 'TRAPS; PLAN 9', 'my @a = (4,5,6); my $x = @a[0,1]; say $x; my $e = (@a); say $e; my ($y) = (4,5,6); say $y; my $c = () = (4,5,6); say $c; my $n = (my ($p, $q) = @a); say $n; my $s = splice(@a, 0, 2); say $s;', out='5\n3\n4\n3\n3\n5\n'),
    c('T68-array', 'TRAPS; PLAN 9', 'my @a = (4,5,6); my $g = (@a, 9); say $g;', out='9\n', err='Useless use of private array in void context'),
    c('T152', 'TRAPS; PLAN 9', 'my @a = (1,2,3,4,5,6,7,8); my $x = (pop @a) + 1; say $x; say pop @a; $x = pop @a || 0; say $x; say pop @a ? "t" : "f";', out='9\n7\n6\nt\n'),
    c('T152-plus', 'TRAPS; PLAN 9', 'my @a = (1,2,3);\nmy $x = pop @a + 1;', compiles=False, err='Experimental pop on scalar is now forbidden'),
    c('T152-shift', 'TRAPS; PLAN 9', 'my @a = (1,2); my $x = shift; say defined($x) ? "d" : "u";', out='u\n'),
    c('T153', 'TRAPS; PLAN 9', 'my @a = (1); my $v = $a[1e30]; say defined($v) ? "d" : "u"; $v = $a[9223372036854775807]; say defined($v) ? "d" : "u";', out='d\nu\n'),
    c('T154', 'TRAPS; PLAN 9', 'my @a = ("a".."e"); say scalar(@a); @a = ("08".."11"); say $a[0], scalar(@a); @a = ("a".."5"); say scalar(@a); @a = ("1".."3"); say scalar(@a);', out='5\n084\n26\n3\n'),
    c('T154-undef', 'TRAPS; PLAN 9', 'my $u; my @a = (1..$u); say scalar(@a);', out='0\n', err='Use of uninitialized value \\$u in range'),
    c('T154-scalar', 'TRAPS; PLAN 9', 'my $x = (1..3); say defined($x) ? "d" : "u";', out='d\n', err='uninitialized value \\$\\. in range'),
    c('T155', 'TRAPS; PLAN 9', 'for my $x () { say "never"; }', compiles=False, err='syntax error'),
    c('T156', 'TRAPS; PLAN 9', 'fill(); my @a; say scalar(@a); my @b = (9); say scalar(@b); sub fill() { push @a, 1, 2; push @b, 3; }', out='2\n1\n'),
    c('PLAN9-index', 'PLAN 9', 'my @a = (1,2,3); my $v = $a[5]; say defined($v) ? "d" : "u"; $v = $a[-5]; say defined($v) ? "d" : "u"; say scalar(@a); $a[5] = 9; say scalar(@a); say defined($a[4]) ? "d" : "u"; say $#a; say $a[-1]; say $a[1.9]; say $a[-1.9]; say $a["2"]; my @e; say $#e;', out='u\nu\n3\n6\nu\n5\n9\n2\n9\n3\n-1\n'),
    c('PLAN9-index-write', 'PLAN 9', 'my @a = (1,2,3); say "a"; $a[-5] = 1; say "b";', out='a\n', err='Modification of non-creatable array value attempted, subscript -5', exit=255),
    c('PLAN9-index-undef', 'PLAN 9', 'my @a = (1,2,3); my $u; say $a[$u]; say $a["x"];', out='1\n1\n', err='(?s)isn.t numeric in array element.*uninitialized value \\$u in array element'),
    c('PLAN9-count', 'PLAN 9', 'my @a = (1,2,3); my $n = @a; say $n; say "x" . @a; say -@a; say @a + 1; say uc(@a); say @a == 3 ? "y" : "n"; my @e; say @e ? "t" : "f"; say !@e; say @a * 2; say "-" x @a; $n = 0; $n += @a; say $n;', out='3\nx3\n-3\n4\n3\ny\nf\n1\n6\n---\n3\n'),
    c('PLAN9-length', 'PLAN 9', 'my @a = (1,2,3); say length(@a);', out='1\n', err='length\\(\\) used on @a'),
    c('PLAN9-say', 'PLAN 9', 'my @a = (1,2,3); my @e; say @a; say "a", "b"; say "x", @a, "y"; print @a, "\\n"; say @e; say("a", "b"); say "n", @a, scalar(@a);', out='123\nab\nx123y\n123\n\nab\nn1233\n'),
    c('PLAN9-assign', 'PLAN 9', 'my ($p, $q) = (1, 2); ($p, $q) = ($q, $p); say "$p $q"; my ($x, $y, $z) = (1, 2); say defined($z) ? "d" : "u"; my ($m, $n) = (1,2,3); say "$m $n"; my ($f, @rest) = (1,2,3); say $f, scalar(@rest); my (undef, $s) = (1, 2); say $s; my @c = (1, (2, 3), ((4))); say scalar(@c); my @d = 5; say scalar(@d); my @t = (1,2,3,); say scalar(@t); ($x, $y) = ($y, $x + $y); say "$x $y";', out='2 1\nu\n1 2\n12\n2\n4\n1\n3\n2 3\n'),
    c('PLAN9-assign-elements', 'PLAN 9', 'my @a = (1,2,3); ($a[0], $a[2]) = ($a[2], $a[0]); say $a[0], $a[1], $a[2]; @a = (@a, 4); say scalar(@a); @a = @a[1,2]; say $a[0], $a[1]; my @b = @a; $b[0] = 9; say $a[0], $b[0];', out='321\n4\n21\n29\n'),
    c('PLAN9-my-twice', 'PLAN 9', 'my ($x, $x) = (1, 2); say $x;', out='2\n', err='"my" variable \\$x masks earlier declaration in same statement'),
    c('PLAN9-push', 'PLAN 9', 'my @a; my $r = push @a, 1, 2; say $r; say pop(@a); say shift(@a); my $u = pop(@a); say defined($u) ? "d" : "u"; $r = unshift @a, 5, 6; say $r, $a[0], $a[1]; my @b = (7, 8); push @a, @b, 9; say scalar(@a); push @a, @a; say scalar(@a);', out='2\n2\n1\nu\n256\n5\n10\n'),
    c('PLAN9-push-none', 'PLAN 9', 'my @a; push @a; say scalar(@a);', out='0\n', err='Useless use of push with no values'),
    c('PLAN9-splice', 'PLAN 9', 'my @a = (0,1,2,3,4,5); my @r = splice(@a, 1, 2); say "@r | @a"; @r = splice(@a, 2); say "@r | @a"; @r = splice(@a, 1, 0, 7, 8); say "@r | @a"; @r = splice(@a, -1); say "@r | @a"; @r = splice(@a, 0, -1); say "@r | @a"; @r = splice(@a); say "@r | @a"; @a = (1,2,3); @r = splice(@a, 3, 1, 9); say "@a"; @r = splice(@a, 1, 10); say "@r | @a";', out='1 2 | 0 3 4 5\n4 5 | 0 3\n | 0 7 8 3\n3 | 0 7 8\n0 7 | 8\n8 | \n1 2 3 9\n2 3 9 | 1\n'),
    c('PLAN9-splice-past', 'PLAN 9', 'my @a = (1,2,3); my @r = splice(@a, 5, 1); say scalar(@a);', out='3\n', err='splice\\(\\) offset past end of array'),
    c('PLAN9-splice-before', 'PLAN 9', 'my @a = (1,2,3); my @r = splice(@a, -9);', err='Modification of non-creatable array value attempted, subscript -9', exit=255),
    c('PLAN9-range', 'PLAN 9', 'my @a = (1..5); say scalar(@a); @a = (3..1); say scalar(@a); @a = (-2..2); say "@a"; @a = (1.9..4.1); say "@a"; my $n = 3; @a = (1..$n); say "@a"; @a = (9223372036854775806..9223372036854775807); say scalar(@a);', out='5\n0\n-2 -1 0 1 2\n1 2 3 4\n1 2 3\n2\n'),
    c('PLAN9-range-far', 'PLAN 9', 'my @a = (1e20..1e20);', err='Range iterator outside integer range', exit=255),
    c('PLAN9-foreach', 'PLAN 9', 'my @a = (1,2,3); for my $x (@a) { print $x; } say ""; foreach my $x (@a, 4, 5..6) { print $x; } say ""; OUT: for my $x (@a) { for my $y (@a) { next OUT if $y > $x; last OUT if $x == 3; print $x, $y, " "; } } say ""; my $x = 5; for my $x (1..$x) { print $x } say $x; my @u = (1); $u[2] = 3; for my $e (@u) { print defined($e) ? $e : "u" } say "";', out='123\n123456\n11 21 22 \n123455\n1u3\n'),
    c('PLAN9-foreach-many', 'PLAN 9', 'my $c = 0; for my $i (1..3000000) { $c++ } say $c;', out='3000000\n'),
    c('PLAN9-flatten', 'PLAN 9', 'sub three($p, $q, $r) { return "$p$q$r" } my @a = (1,2); say three(@a, 3); say three(0, @a); my @e; say three(@e, 1, @a); sub cnt($p = "-", $q = "-") { return "$p$q" } say cnt(@e); say cnt(@a); say cnt((@a)[0]);', out='123\n012\n112\n--\n12\n1-\n'),
    c('PLAN9-flatten-many', 'PLAN 9', 'sub two($p, $q) { return "$p$q" } my @a = (1,2,3); say "x"; say two(@a);', out='x\n', err="Too many arguments for subroutine 'main::two' \\(got 3; expected 2\\)", exit=255),
    c('PLAN9-nothing', 'PLAN 9', 'sub f() { return 5 } sub none() { return } my @a = f(); say scalar(@a); my @c = none(); say scalar(@c); my @d = (1, none(), 2); say scalar(@d); my ($y, $z) = (none(), 7); say $y;', out='1\n0\n2\n7\n'),
    c('PLAN9-slice', 'PLAN 9', 'my @a = (10,20,30,40); my @s = @a[1,2]; say "@s"; @s = @a[1..3]; say "@s"; @s = @a[-1,0]; say "@s"; @s = @a[5,1]; say defined($s[0]) ? "d" : "u", $s[1]; my @i = (0,2); @s = @a[@i]; say "@s"; my ($x, $y) = @a[2,3]; say "$x$y"; say((10,20,30)[1]); my @t = (10,20,30)[0,2]; say "@t"; my @e = (@a)[9,10]; say scalar(@e); @e = ()[0,1]; say scalar(@e);', out='20 30\n20 30 40\n40 10\nu20\n10 30\n3040\n20\n10 30\n2\n0\n'),
    c('PLAN9-slice-left', 'PLAN 9', 'my @a = (1,2,3); @a[0,1] = (8,9); say "@a"; $#a = 0; say scalar(@a);', out='8 9 3\n1\n'),
    c('PLAN9-repeat', 'PLAN 9', 'my @a = (0) x 3; say "@a"; @a = (1,2) x 2; say "@a"; my @b = (@a) x 2; say scalar(@b); @a = ("a") x 0; say scalar(@a); @a = "ab" x 2; say "@a";', out='0 0 0\n1 2 1 2\n8\n0\nabab\n'),
    c('PLAN9-names', 'PLAN 9', 'my @a = (1,2); my @b = (3); say $a[0] + $b[0]; my $x = 9; my @x = (1,2,3); say $x; say $x[0]; say scalar(@x);', out='4\n9\n1\n3\n'),
    c('PLAN9-element-ops', 'PLAN 9', 'my @a = (1,2,3); $a[0]++; ++$a[1]; $a[2] += 10; $a[0] .= "x"; $a[5] //= 7; $a[4]++; say $a[0], $a[1], $a[2], $a[4], $a[5]; my @u; $u[2] .= "s"; $u[1] += 5; $u[0]++; say "@u"; my $i = 0; $a[$i++] = $i; say $a[0]; $a[$i] = $i++; say $a[2], $i; my @t = (10,20,30); $i = 0; say $t[$i++] + $t[$i++];', out='2x31317\n1 5 s\n1\n12\n30\n'),
    c('PLAN9-undef', 'PLAN 9', 'my @a = (1); @a = undef; say scalar(@a); my @b = (undef, undef); say scalar(@b); @a = (); say scalar(@a);', out='1\n2\n0\n'),
    c('PLAN9-scalar', 'PLAN 9', 'my @a = (1,2,3); say scalar(@a); say scalar(@a) + 1; say scalar(1 + 1);', out='3\n4\n2\n'),
    c('PLAN9-later', 'PLAN 9', 'my @a = (1,2,3); say exists $a[1] ? "y" : "n"; delete $a[2]; say scalar(@a); my @r = (1,2); for my ($i, $j) (@a, 4, 5) { print "$i$j " } say "";', out='y\n2\n12 45 \n'),
    # ---- found by the review of step 9
    c('T157', 'TRAPS; PLAN 9', 'my $x = 1; sub bump() { $x = 9; return 5 } my @b = ($x, bump()); say "@b"; $x = 1; say $x, bump(); $x = 1; my ($p, $q) = ($x, bump()); say "$p $q"; my $i = 1; @b = ($i, $i++); say "@b"; @b = ($i, $i = 7); say "@b"; $x = 1; @b = (($x) x 2, bump()); say "@b"; $x = 1; @b = ((1 ? $x : 0), bump()); say "@b";', out='9 5\n95\n9 5\n2 1\n7 7\n9 9 5\n9 5\n'),
    c('T157-array', 'TRAPS; PLAN 9', 'my @a = (1, 2, 3); sub chg() { $a[0] = 50; return 5 } my @b = (@a, chg()); say "@b"; @a = (1, 2, 3); say @a, chg(); @a = (1, 2, 3); @b = (@a[0, 1], chg()); say "@b"; @a = (1, 2, 3); @b = ($a[0], chg()); say "@b"; @a = (1, 2, 3); for my $x (@a, chg()) { print $x, " "; } say "";', out='50 2 3 5\n50235\n50 2 5\n50 5\n50 2 3 5 \n'),
    c('T158', 'TRAPS; PLAN 9', 'my @a = (1, 2, 3); my $i = 0; $a[$i] = ($i = 2); say "@a"; @a = (1, 2, 3); sub bump() { $a[0] = 99; return 1 } $a[bump()] = $a[0]; say "@a"; @a = (1, 2, 3); $i = 0; ($i, $a[$i]) = (1, 5); say "@a $i";', out='1 2 2\n99 99 3\n5 2 3 1\n'),
    c('T159', 'TRAPS; PLAN 9', 'my @a = (1, 2, 3); my $i = 0; $a[$i] += ($i = 2); say "@a"; @a = (1, 2, 3); $a[0] += shift(@a); say "@a"; @a = (1, 2, 3); $a[$#a] += pop(@a); say "@a"; my @e; $e[5] //= push(@e, 1); say scalar(@e), $e[5];', out='3 2 3\n2 3\n1 2\n77\n'),
    c('T160', 'TRAPS; PLAN 9', 'my @a; $a[5] &&= 1; say scalar(@a);', out='6\n'),
    c('T160-before', 'TRAPS; PLAN 9', 'my @e; say "a"; $e[-1] &&= 5; say "after";', out='a\n', err='Modification of non-creatable array value attempted, subscript -1', exit=255),
    c('T160-order', 'TRAPS; PLAN 9', 'my @a = (1); sub p($v) { say $v; return $v } $a[-9] += p(5);', out='', err='Modification of non-creatable array value attempted, subscript -9', exit=255),
    c('T161', 'TRAPS; PLAN 9', 'sub f($x = 0, $y = 0) { return 1 } my @a; for my $x ($a[5]) { say scalar(@a); } my @b; for my $x (@b[5, 6]) { } say scalar(@b); my @c; f($c[5]); say scalar(@c); f(@c[5, 6]); say scalar(@c); my @d; my $r = $d[5] // 0; my @t = @d[5, 6]; say scalar(@d), " ", scalar(@t);', out='6\n7\n0\n7\n0 2\n'),
    c('T161-before', 'TRAPS; PLAN 9', 'my @a; for my $x ($a[-5]) { say "in"; } say "after";', out='', err='Modification of non-creatable array value attempted, subscript -5', exit=255),
    c('T162', 'TRAPS; PLAN 9', 'my @a = (1,2,3); my @b = (4); for my $x ((@a) x 2) { $a[0] = 9; print $x; } say ""; @a = (1,2,3); for my $x ((@a)[0, 1]) { $a[0] = 9; print $x; } say ""; @a = (1,2,3); for my $x (@a && @b) { $b[0] = 9; print $x; } say ""; @a = (1,2,3); for my $x ($#a) { push @a, 7; print $x; } say ""; my $s = "abc"; for my $x (substr($s, 0, 1)) { $s = "zzz"; print $x; } say "";', out='923923\n92\n9\n3\nz\n'),
    c('T162-or', 'TRAPS; PLAN 9', 'my @a = (1,2,3); my @b = (4); for my $x (@a || @b) { print $x, " "; } say "";', out='3 \n'),
    c('T163', 'TRAPS; PLAN 9', 'sub p($v) { print "<", $v, ">"; return $v } say((p(10), p(20))[p(1)]); my $i = 0; say(($i, 5)[$i++]); my @a = (1, 2, 3); sub sh() { shift(@a); return 0 } say((@a)[sh()]);', out='<1><10><20>20\n1\n2\n'),
    c('T164', 'TRAPS; PLAN 9', 'my @e; my @b = (@e)[0, 1]; say scalar(@b); @b = (@e)[0]; say scalar(@b); @b = (1, 2, 3)[5, 6]; say scalar(@b); @b = (1, 2, 3)[5]; say scalar(@b); sub f($x = "d", $y = "d") { return $x . $y } say f((@e)[0]); my $v = (@e)[0]; say defined($v) ? 1 : 0;', out='0\n0\n2\n1\ndd\n0\n'),
    c('T165', 'TRAPS; PLAN 9', 'my @a = (1,2,3,4,5); my @r = splice(@a, 0, 1e30); say scalar(@r), " ", scalar(@a); @a = (1,2,3,4,5); @r = splice(@a, 1e30); say scalar(@r), " ", scalar(@a);', out='4 1\n1 4\n'),
    c('T166', 'TRAPS; PLAN 9', 'my $lo = -9223372036854775807 - 1; my @r = ($lo .. $lo + 1); say scalar(@r); for my $i (0, $lo .. $lo + 1) { print "."; } say ""; for my $i ($lo .. $lo + 1) { print "."; } say "not reached";', out='2\n...\n', err='Range iterator outside integer range', exit=255),
    c('T166-edge', 'TRAPS; PLAN 9', 'my $n = 0; for my $i (-9223372036854775295 .. -9223372036854775294) { $n++; } say $n; for my $i (3 .. -9223372036854775295) { $n++; } say $n; for my $i (3 .. -9223372036854775296) { $n++; } say "not reached";', out='2\n2\n', err='Range iterator outside integer range', exit=255),
    c('T169', 'TRAPS; PLAN 9', 'my @a = (1); for my $x (1 ? $a[5] : 0) { } print scalar(@a); my @b = (1); for my $x (0 || $b[5], 1 && $b[7]) { } print " ", scalar(@b); my @c = (1); for my $x (($c[5]) x 2, +$c[6]) { } print " ", scalar(@c); my @d = (1); for my $x ($d[5] || 0, $d[5] // 1, $d[5] ? 1 : 2, ($d[5], 1)[0]) { } say " ", scalar(@d);', out='6 8 7 1\n'),
    c('T170', 'TRAPS; PLAN 9', 'my @a = (1, 2); for my $x (@a) { my $x = 5; print $x; } say "";', out='55\n'),
    c('T171', 'TRAPS; PLAN 9', 'my $x = 7; for $x (1, 2) { print $x; } say $x; foreach (my $k = 0; $k < 2; $k++) { print $k; } say "";', out='127\n01\n'),
    c('T172', 'TRAPS; PLAN 9', 'my $n = 3; for my $i (1 .. $n) { $n = 1; print $i; } say "";', out='123\n'),
    c('T166-high', 'TRAPS; PLAN 9', 'my $n = 0; for my $i (9223372036854775805 .. 9223372036854775807) { $n++; } say $n;', out='3\n'),
    # ---- step 10, proposing it
    c('T173', 'TRAPS; PLAN 10', 'for my $r (2147483647, 2147483648, 4294967296, 4294967297, -2147483648, -2147483649, 1.9, -1.9, -0.5) { my @s = sort { $r } (1, 2); print "$r:@s  "; } say "";', out='2147483647:2 1  2147483648:1 2  4294967296:1 2  4294967297:2 1  -2147483648:1 2  -2147483649:2 1  1.9:2 1  -1.9:1 2  -0.5:1 2  \n'),
    c('T173-log', 'TRAPS; PLAN 10', 'my @log; my @s = sort { push @log, "$a$b"; $a <=> $b } (5,3,8,1,9,2,7); say "@log"; @log = (); @s = sort { push @log, "$a$b"; $b <=> $a } (5,3,8,1,9,2,7); say "@log"; @log = (); @s = reverse sort { push @log, "$a$b"; $a <=> $b } (5,3,8,1,9,2,7); say "@log | @s";', out='53 81 92 31 38 58 27 79 12 23 37 75 78 89\n53 81 92 58 51 31 97 72 89 87 57 52 32 21\n53 81 92 31 38 58 27 79 12 23 37 75 78 89 | 9 8 7 5 3 2 1\n'),
    c('T173-runs', 'TRAPS; PLAN 10', 'my @log; my @s = sort { push @log, "$a$b"; $a <=> $b } (1,2,3,4,5,6,7); say "@log"; @log = (); @s = sort { push @log, "$a$b"; $a <=> $b } (7,6,5,4,3,2,1); say "@log";', out='12 34 56 13 32 57 76 15 52 53 54\n76 54 32 64 65 21 41 42 43\n'),
    c('T173-loose', 'TRAPS; PLAN 10', 'my @s = sort { 1 } (1,2,3,4,5); say "@s"; @s = sort { -1 } (1,2,3,4,5); say "@s"; @s = sort { $a <=> $b } (9007199254740993, 9007199254740992.0, 9007199254740992); say "@s";', out='5 4 3 2 1\n1 5 3 2 4\n9007199254740992 9007199254740993 9.00719925474099e+15\n'),
    c('T173-stable', 'TRAPS; PLAN 10', 'my @s = reverse sort { lc($a) cmp lc($b) } ("b", "A", "a", "B"); say "@s"; @s = sort { lc($b) cmp lc($a) } ("b", "A", "a", "B"); say "@s"; @s = sort (10, 9, 2.5, "3", true, 1e1, "a", "B"); say "@s";', out='B b a A\nb B A a\n1 10 10 2.5 3 9 B a\n'),
    c('T174', 'TRAPS; PLAN 10', 'sub f() { my @s = sort { return 5 } (3,1,2); return "@s"; } say f(); sub g() { my @s = map { return 5 } (3,1,2); return "@s"; } say g(); my @t = sort { return $a <=> $b } (3,1,2); say "@t";', out='2 1 3\n5\n1 2 3\n'),
    c('T175', 'TRAPS; PLAN 10', 'my @s = map { "a", $_ } (1,2);', compiles=False, err='syntax error'),
    c('T175-number', 'TRAPS; PLAN 10', 'my @s = map { 1, $_ } (1,2);', compiles=False, err='syntax error'),
    c('T175-empty', 'TRAPS; PLAN 10', 'my @s = map { } (1,2);', compiles=False, err='syntax error'),
    c('T175-grep', 'TRAPS; PLAN 10', 'my @s = grep { 1, 0 } (1,2);', compiles=False, err='syntax error'),
    c('T175-sort', 'TRAPS; PLAN 10', 'my @s = sort { 1, 0 } (1,2);', compiles=False, err='syntax error'),
    c('T175-blocks', 'TRAPS; PLAN 10', 'my @s = map { 1.5, $_ } (1,2); print scalar(@s); @s = map { -1, $_ } (1,2); print scalar(@s); @s = map { true, $_ } (1,2); print scalar(@s); @s = map { lc("A"), $_ } (1,2); print scalar(@s); @s = map { $_, 1 } (1,2); print scalar(@s); @s = map { ; 1, $_ } (1,2); print scalar(@s); @s = map {; } (1,2); say scalar(@s);', out='4444440\n'),
    c('T176', 'TRAPS; PLAN 10', 'my @s = map { if ($_ > 1) { $_ } } (1,2,3); say scalar(@s), ":", join(",", @s);', out='3:,2,3\n'),
    c('T176-grep', 'TRAPS; PLAN 10', 'my @s = grep { ($_, 0) } (1,2,3); say scalar(@s);', out='0\n', err='Useless use of a variable in void context'),
    c('T177', 'TRAPS; PLAN 10', 'my @a = (1); my @r = map { $_ } $a[5]; print scalar(@a); @r = grep { 1 } $a[7]; print " ", scalar(@a); @r = map { $_ } @a[9, 10]; say " ", scalar(@a);', out='6 8 11\n'),
    c('T177-not', 'TRAPS; PLAN 10', 'my @a = (1); my $j = join(",", $a[9] // 0); my @r = reverse($a[12] // 0, 1); say scalar(@a);', out='1\n'),
    c('T177-sort', 'TRAPS; PLAN 10', 'my @a = (1); my @r = sort { $a <=> $b } $a[9], 1; say scalar(@a);', out='1\n', err='Use of uninitialized value in sort'),
    c('T178', 'TRAPS; PLAN 10', 'my @a = (1,2,3); my $n = grep { $_ > 1 } @a; my $m = map { ($_, $_) } @a; say "$n $m"; say "has" if grep { $_ == 2 } @a; say "n" . grep { $_ } @a; say 1 + map { $_ } @a;', out='2 6\nhas\nn3\n4\n'),
    c('T178-reverse', 'TRAPS; PLAN 10', 'my $r = reverse("abc", "def"); say $r; say reverse("abc", "def"); say scalar(reverse("abc"));', out='fedcba\ndefabc\ncba\n'),
    c('T178-sort', 'TRAPS; PLAN 10', 'my @a = (3,1,2); my $s = sort { $a <=> $b } @a; say defined($s) ? $s : "undef";', out='undef\n', err='Useless use of sort in scalar context'),
    c('T179', 'TRAPS; PLAN 10', 'my @a = (3,1,2); my @log; @a = sort { push @log, "$a[0]$a[1]$a[2]"; $a <=> $b } @a; say "@log | @a";', out='312 312 312 | 1 2 3\n'),
    c('T179-store', 'TRAPS; PLAN 10', 'my @a = (3,1,2); my @b = sort { $a[0] = 0; $a <=> $b } @a; say "@a | @b"; my @c = (3,1,2); my @d = sort { $a++; 0 } @c; say "@c";', out='0 1 2 | 0 1 2\n5 1 3\n'),
    c('T179-push', 'TRAPS; PLAN 10', 'my @a = (3,1,2); @a = sort { push @a, 1; $a <=> $b } @a; say "@a"; my @c = (3,1,2); my @d = sort { push @c, 1; $a <=> $b } @c; say "@c | @d";', out='1 2 3\n3 1 2 1 1 1 | 1 2 3\n'),
    c('T180', 'TRAPS; PLAN 10', 'sub show() { return $_ * 2 } my @s = map { show() } (1,2); say "@s"; sub cmpf() { return $a <=> $b } @s = sort { cmpf() } (3,1,2); say "@s";', out='2 4\n1 2 3\n'),
    c('T180-nest', 'TRAPS; PLAN 10', 'for (1,2) { print $_; for (7,8) { print $_; } print $_; } say ""; my @s = map { my $o = $_; map { $o . $_ } (1,2) } ("a","b"); say "@s"; @s = sort { my @t = sort { $b <=> $a } ($a, $b); $t[0] <=> $a } (3,1,2); say "@s";', out='17812782\na1 a2 b1 b2\n3 1 2\n'),
    c('T180-alias', 'TRAPS; PLAN 10', 'my @a = (1,2); for (@a) { $_ *= 2 } say "@a"; my @r = map { $_ *= 2 } @a; say "@a"; @r = grep { $_++ } @a; say "@a"; my $p = 1; my $q = 2; @r = map { $p = 7; $_ } ($p, $q); say "@r";', out='2 4\n4 8\n5 9\n7 2\n'),
    c('T180-default', 'TRAPS; PLAN 10', 'my @s = map { length } ("ab", "c"); say "@s"; @s = grep { defined } (1, undef); say scalar(@s); say for 1, 2;', out='2 1\n1\n1\n2\n'),
    c('T180-expr', 'TRAPS; PLAN 10', 'my @s = map lc, ("A", "B"); say "@s"; @s = grep $_ > 1, (1,2,3); say "@s"; @s = map +($_ * 2), (1,2); say "@s"; @s = (9, map { $_ * 2 } 1, 2, 9); say "@s";', out='a b\n2 3\n2 4\n9 2 4 18\n'),
    c('T180-expr-brackets', 'TRAPS; PLAN 10', 'my @s = map ($_ * 2), (1,2); say scalar(@s);', out='0\n', err='Useless use of a constant'),
    c('T181', 'TRAPS; PLAN 10', 'my @a = (1,2,3); my @r = map { push @a, 9 if @a < 6; $_ } @a; say "@r | @a"; for (@a) { push @a, 8 if @a < 8; print $_; } say "";', out='1 2 3 | 1 2 3 9 9 9\n12399988\n'),
    c('T182', 'TRAPS; PLAN 10', 'sub f(@rest, $x) { 1 }', compiles=False, err='Slurpy parameter not last'),
    c('T182-default', 'TRAPS; PLAN 10', 'sub g(@r = (1,2)) { 1 }', compiles=False, err='A slurpy parameter may not have a default value'),
    c('T182-copies', 'TRAPS; PLAN 10', 'sub f($x, @rest) { return scalar(@rest) . ":$x" } say f(1), " ", f(1, 2, 3); my @a = (5, 6); say f(@a, @a); sub g(@all) { $all[0] = 9; return "@all" } say g(@a); say "@a"; sub h($x, $y = 5, @rest) { return "$x $y @rest" } say h(1); say h(1, 2, 3, 4); sub k($x, @) { return $x } say k(1, 2, 3);', out='0:1 2:1\n3:5\n9 6\n5 6\n1 5 \n1 2 3 4\n1\n'),
    c('T182-join', 'TRAPS; PLAN 10', 'my @a = ("x", "y"); say join(@a, 1, 2); say join(",", 1, 2, 3); say join ",", (1, 2), 3; say join("-", @a) . "!"; say join(",", "a"); say join(",", 1.5, true, false, 1e20, 10/3);', out='122\n1,2,3\n1,2,3\nx-y!\na\n1.5,1,,1e+20,3.33333333333333\n'),
    c('T182-join-undef', 'TRAPS; PLAN 10', 'say join(",", 1, undef, 2);', out='1,,2\n', err='Use of uninitialized value in join or string'),
    c('T183', 'TRAPS; PLAN 10', 'sub f() { return (4, 5, 6) } my $x = f(); my ($y) = f(); my @z = f(); say "$x $y @z"; say scalar(f()); say f() + 1; say "n" . f();', out='6 4 4 5 6\n6\n7\nn6\n'),
    c('T183-shapes', 'TRAPS; PLAN 10', 'sub f() { my @a = (1,2,3); return reverse @a } my $x = f(); say $x; sub g() { return map { $_ } (4,5) } my $y = g(); say $y; sub h() { my @a = (7, 8); return splice(@a, 0, 2) } my $z = h(); say $z; sub sl() { my @a = (4, 5); return @a[0, 1] } my $w = sl(); say $w;', out='321\n2\n8\n5\n'),
    c('T183-sort', 'TRAPS; PLAN 10', 'sub f() { my @a = (3,1,2); return sort { $a <=> $b } @a } my $x = f(); say defined($x) ? $x : "undef";', out='undef\n'),
    c('T183-range', 'TRAPS; PLAN 10', 'sub f() { return 1 .. 3 } my @z = f(); say "@z"; my $x = f(); say defined($x) ? "d[$x]" : "u";', out='1 2 3\nd[]\n', err='Use of uninitialized value .* in range'),
    c('T183-empty', 'TRAPS; PLAN 10', 'sub f() { return () } my $x = f(); say defined($x) ? 1 : 0; my @z = f(); say scalar(@z); sub g() { return (7) } my $y = g(); say $y; sub n() { return } sub two() { return (n(), n()) } my @b = two(); say scalar(@b);', out='0\n0\n7\n0\n'),
    c('T183-arms', 'TRAPS; PLAN 10', 'sub f($c) { my @a = (7,8,9); return $c ? @a : 0 } say scalar(f(1)), scalar(f(0)); sub g($c) { my @a = (7,8); return $c || @a } say scalar(g(0)), scalar(g(5));', out='30\n25\n'),
    c('T183-last', 'TRAPS; PLAN 10', 'sub f() { my @a = (7,8,9); @a } my $x = f(); say $x; sub g() { (4,5,6) } my $y = g(); say $y;', out='3\n6\n'),
    c('T183-context', 'TRAPS; PLAN 10', 'sub c($w) { print $w, "=", wantarray ? "list" : defined(wantarray) ? "scalar" : "void", " "; return 1 } my @l = map { c("in"); c("last") } (1); my @g = grep { c("g") } (1); my @s = sort { c("s") } (1,2); my $j = join(c("sep"), c("item")); my @r = reverse(c("rev")); for (c("for")) { c("body") } c("stmt") for c("post"); sub p() { return map { c("ret") } (1) } my $sc = p(); say "";', out='in=void last=list g=scalar s=scalar sep=scalar item=list rev=list for=list body=void post=list stmt=void ret=list \n'),
    c('T183-uses', 'TRAPS; PLAN 10', 'sub f() { return (1, 2) } my @a = (f())[1]; say "@a"; my ($p, $q) = f(); say $p + $q; for my $x (f()) { print $x } say ""; say f(); sub r(@v) { return @v } my @b = r(f(), r(f())); say "@b";', out='2\n3\n12\n12\n1 2 1 2\n'),
    c('T184', 'TRAPS; PLAN 10', 'my $n = 0; $n += $_ for 1, 2, 3; say $n; my @b; push @b, $_ * 2 for (1,2), 3; say "@b"; my $i = 0; print $i++ for (1,2) x 2; say ""; print "$_ " for 1 .. 3; say "";', out='6\n2 4 6\n0123\n1 2 3 \n'),
    c('T184-global', 'TRAPS; PLAN 10', '$_ = 5; for (1) { } print $_; my @s = map { $_ } (1); say $_;', out='55\n'),
    # ---- step 10, by its review
    c('T185', 'TRAPS; PLAN 10', 'my @a = (1, 2, 3); sub chg() { $a[0] = 50; return 7 } my @r = (reverse(@a), chg()); say "@r"; @a = (1, 2, 3); @r = ((grep { 1 } @a), chg()); say "@r"; @a = (1, 2, 3); @r = ((sort { $a <=> $b } @a), chg()); say "@r"; @a = (1, 2, 3); @r = ((map { $_ } @a), chg()); say "@r"; @a = (1, 2, 3); say join("-", reverse(@a), chg());', out='3 2 50 7\n50 2 3 7\n50 2 3 7\n1 2 3 7\n3-2-50-7\n'),
    c('T185-scalar', 'TRAPS; PLAN 10', 'my $v = 5; sub bump() { $v = 9; return 5 } my @r = ((grep { 1 } $v), bump()); say "@r"; $v = 5; say((reverse($v, 0))[0] + bump());', out='9 5\n5\n'),
    c('T186', 'TRAPS; PLAN 10', 'my $sep = "-"; sub chs() { $sep = "+"; return 1 } say join($sep, chs(), 2, 3);', out='1+2+3\n'),
    c('T187', 'TRAPS; PLAN 10', 'my @d = (3); $d[3] = 1; @d = sort { ($a // 0) <=> ($b // 0) } @d; say scalar(@d); my @e = (3, undef, undef, 1); @e = sort { ($a // 0) <=> ($b // 0) } @e; say scalar(@e); my @f = (3); $f[3] = 1; my @c = sort { ($a // 0) <=> ($b // 0) } @f; say scalar(@c); my @g = (3); $g[3] = 1; @g = reverse sort { ($a // 0) <=> ($b // 0) } @g; say scalar(@g);', out='2\n4\n4\n4\n'),
    c('T188', 'TRAPS; PLAN 10', 'my @a = (1); my @r = sort { ($a // 0) <=> ($b // 0) } @a[0 .. 3]; print scalar(@a); my @b = (1); @r = sort { 0 } $b[5]; print " ", scalar(@b); my @c = (1); @r = sort { 1; ($a // 0) <=> ($b // 0) } $c[5], 1; say " ", scalar(@c);', out='4 6 6\n'),
    c('T189', 'TRAPS; PLAN 10', 'my @r = sort true, false; say join("|", @r); @r = sort false, 3, 2; say join("|", @r); @r = sort +true, false; say join("|", @r);', out='|true\n2|3|false\n|1\n'),
    c('T189-call', 'TRAPS; PLAN 10', 'sub k() { return 5 } my @r = sort k(), 3, 1; say "@r"; @r = sort(k(), 3, 1); say "@r"; @r = sort +k(), 3, 1; say "@r";', out='1 3\n1 3 5\n1 3 5\n'),
    c('T190', 'TRAPS; PLAN 10', 'my @z = ("abc"); my @r = sort { $a <=> $b } @z; say scalar(@r);', out='1\n', err="isn't numeric in sort"),
    c('T190-undef', 'TRAPS; PLAN 10', 'my @u = (undef); my @r = sort @u; say scalar(@r);', out='1\n', err='Use of uninitialized value .* in sort'),
    c('T190-block', 'TRAPS; PLAN 10', 'my @z = ("abc", undef); my @r = sort { 1; 0 } @z[0, 0]; my @q = sort { 0 } $z[1]; say scalar(@r) + scalar(@q);', out='3\n'),
    c('T190-brackets', 'TRAPS; PLAN 10', 'my @a = (3, 1, 2); my @r = (sort (@a), 9); say "@r";', out='1 2 3 9\n', err='interpreted as function'),
    c('T190-join', 'TRAPS; PLAN 10', 'say join(undef, "a");', out='a\n', err='Use of uninitialized value in join or string'),
    c('T191', 'TRAPS; PLAN 10', 'for my $i (1 .. 3) { last for 1, 2; print $i; } say ""; sub f() { return $_ for 4, 5; return 0 } say f();', out='123\n4\n'),
    c('T191-slurpy', 'TRAPS; PLAN 10', 'my $v = 5; sub bump() { $v = 9; return 5 } sub f($x, @rest) { return "$x|@rest" } say f(1, $v, bump()); $v = 5; sub g($x, $y //= bump(), @rest) { return "$x|$y|@rest" } say g(1, undef, $v);', out='1|9 5\n1|5|9\n'),
    c('T191-outer', 'TRAPS; PLAN 10', 'for (1, 2) { my @r = map { $_ * 10 } ($_, 5); print "@r;"; } say ""; my @s = map { my @t = sort { $a <=> $b } ($_, 1); $t[0] } (0, 3); say "@s";', out='10 50;20 50;\n0 1\n'),
    c('T192', 'TRAPS; PLAN 10', 'my @s = map { { 5 } } 1; say scalar(@s);', out='1\n', err='Odd number of elements in anonymous hash'),
    c('T192-for', 'TRAPS; PLAN 10', 'for () { say 1; }', compiles=False, err='syntax error'),
    c('T192-two', 'TRAPS; PLAN 10', 'my $n = 0; $n += $_ for 1 .. 3 if 1;', compiles=False, err='syntax error'),
    c('T192-handle', 'TRAPS; PLAN 10', 'my @r = map { say $_ -1 } (5);', out='', err='as a symbol ref', exit=255),
    c('T193', 'TRAPS; PLAN 10', 'sub f() { return 1, 2; } say f(); sub g(@r,) { return scalar(@r); } say g(5); my @b = reverse; say scalar(@b); my @a = (1, 2); sub h(@v) { my @v = (1); return 1; }', out='12\n1\n0\n', err='masks earlier declaration in same scope'),
    c('T193-wrong', 'TRAPS; PLAN 10', 'sub two() { return (1, 0); } my $x = (5, 6, 7)[two()]; say $x; my @a = (1, 2); for my $x (reverse @a) { push @a, 1; last; } say scalar(@a);', out='5\n3\n'),
    c('T194', 'TRAPS; PLAN 10', 'my @a = (1, 2, 3); my @r = map { shift(@a); $_ + 0 } @a; say scalar(@r), scalar(@a); my @b = (1, 2); my @s = (map { $_ + 1 } @b, 5); say "@s"; my @t = map { say $_ } (7); say "@t";', out='30\n2 3 6\n7\n1\n'),
    c('T194-crash', 'TRAPS; PLAN 10', 'my @a = (1, 2, 3); my @r = grep { shift(@a); $_ + 0 } @a; say scalar(@r);', out='', exit=-11),
    c('T194-declare', 'TRAPS; PLAN 10', 'my $_ = 5;', compiles=False, err='Can.t use global \\$_ in "my"'),
    c('T194-signature', 'TRAPS; PLAN 10', 'sub f($_) { return 1 }', compiles=False, err='Can.t use global \\$_ in subroutine signature'),
    c('T195', 'TRAPS; PLAN 10', 'my $x = 3; my $y = 1; my @r = sort +$x, $y; say "@r"; my @a = (3, 1, 2); @r = sort(@a); say "@r"; @r = sort { $a[0] <=> $a[1] } 5, 4; say "@r"; my $n = 0; @r = sort { $n++; $a <=> $b } 1 .. 20; say $n; my @one = sort { say "run"; 0 } 7; say scalar(@one);', out='1 3\n1 2 3\n4 5\n19\n1\n'),
    c('T192-loop', 'TRAPS; PLAN 10', 'my @r = map { my $t = 0; for my $i (1, 2, 3) { next if $i == 2; last if $i == 3; $t += $i; } $t + $_ } (10, 20); say "@r"; my @w = sort { $a <=> $b or $a cmp $b } (2, 1); say "@w"; say scalar(@{[ map({ $_ * 2 } 1, 2) ]});', out='11 21\n1 2\n2\n'),
    c('T167', 'TRAPS; PLAN 9', 'my @a = (1,2,3); my $j = 1; my @s = @a[0]; @s = @a[$j];', out='', err='(?s)Scalar value @a\\[0\\] better written as \\$a\\[0\\].*Scalar value @a\\[\\.\\.\\.\\] better written'),
    c('T167-quiet', 'TRAPS; PLAN 9', 'my @a = (1,2,3); my @b = (1); my $j = 1; my @s = @a[0,]; @s = @a[(0)]; @s = @a[@b]; @s = @a[0 .. 0]; @s = (@a)[0]; say scalar(@s);', out='1\n'),
    c('T168', 'TRAPS; PLAN 9', 'my @a = 1, 2, 3; say scalar(@a);', out='1\n', err='Useless use of a constant \\(2\\) in void context'),
    c('T168-defined', 'TRAPS; PLAN 9', 'my @a = (1);\nsay defined(@a) ? 1 : 0;', compiles=False, err="Can't use 'defined\\(@array\\)'"),
    c('T168-bracket', 'TRAPS; PLAN 9', 'my @a = (1, 2);\nsay(1, 2)[1];', compiles=False, err='syntax error at .* near "\\)\\["'),
    c('T168-last', 'TRAPS; PLAN 9', 'my @g; my ($p, $q); sub f1() { @g = (7, 8, 9) } sub f3() { ($p, $q) = (4, 5, 6) } my $n = f1(); say $n; my @l = f3(); say scalar(@l); $n = f3(); say $n;', out='3\n2\n3\n'),
    c('T168-repeat', 'TRAPS; PLAN 9', 'my @b = (1, 2) x 2 x 2; say scalar(@b), $b[0]; @b = ((1, 2) x 2) x 2; say scalar(@b);', out='12222\n8\n'),
    c('T31-nested', 'TRAPS; PLAN 8', 'sub outer($x) { sub innr() { return $x } return innr() } say outer(1); say outer(2);', out='1\n1\n', err='Variable "\\$x" will not stay shared'),
    c('T31-block', 'TRAPS; PLAN 8', '{ sub inner() { return 1 } } say inner(); if (true) { sub in2() { return 2 } } say in2();', out='1\n2\n'),
    c('T60-label', 'TRAPS; PLAN 8', 'sub f() { last OUT; } my $i = 0; OUT: while ($i++ < 3) { f(); say $i }', out='', err='Exiting subroutine via last'),
    # ---- step 11a, interpolation: found proposing it
    c('T196', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x-" . ($x = 5); $x = 3; say "$x" . "a" . ($x = 5); $x = 3; say "a$x" . ($x = 5); $x = 3; say $x . "a" . ($x = 5); $x = 1; say "a$x" . $x . ($x = 5);''', out='3-5\n3a5\na35\n5a5\na155\n'),
    c('T196-value', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x" + ($x = 5); $x = 3; sub ch() { $x = 5; return "c" } say "$x-" . ch(); $x = 3; my @l = ("$x", ch()); say @l; $x = 3; sub two($p, $q) { return "$p$q" } say two("$x", $x = 5);''', out='8\n3-c\n3c\n35\n'),
    c('T197', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); my $i = 0; say "$i $a[$i++] $i"; $i = 0; say "$i$a[$i = 1]";''', out='1 1 1\n12\n'),
    c('T198', 'TRAPS; PLAN 11a', r'''my $t = "t"; my $u = "u"; my $x = "a"; my $z = "z"; my @a = (1, 2); $t .= ($u = "$x$z"); say "$t $u"; $t = "t"; $t .= ($u = "a$x"); say "$t $u"; $t = "t"; $t .= +($u = "@a-"); say "$t $u"; $t = "t"; $t .= ($u = "$a[0]$a[1]"); say "$t $u";''', out='taz u\ntaa u\nt1 2- u\nt12 u\n'),
    c('T198-kept', 'TRAPS; PLAN 11a', r'''my $t = "t"; my $u = "u"; my $x = "a"; my $z = "z"; my @a = (1, 2); $t .= ($u = "$x"); say "$t $u"; $t = "t"; $t .= ($u = "@a"); say "$t $u"; $t = "t"; $t .= ($u = "$a[0]"); say "$t $u"; $t = "t"; $t .= (my $w = "$x$z"); say "$t $w"; $t = "t"; $t .= ($u = "$x$z") . "b"; say "$t $u"; $t = ($u = "$x$z"); say "$t $u"; $x = "$x$x"; say $x; $x .= "$x-$x"; say $x;''', out='ta a\nt1 2 1 2\nt1 1\ntaz az\ntazb az\naz az\naa\naaaa-aa\n'),
    c('T199', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x::y|"; say "$x::|"; my @a = (1, 2); say "$#a::|";''', out='|\n|\n-1|\n', err='Use of uninitialized value \\$x::y'),
    c('T199-quote', 'TRAPS; PLAN 11a', r'''my $x = 3; my @a = (1, 2); say "$x's"; say "$x:"; say "$x\::y"; say "${x}::y"; say "@a's"; say "$a[0]::x"; say "@a[0,1]::";''', out="3's\n3:\n3::y\n3::y\n1 2's\n1::x\n1 2::\n"),
    c('T200', 'TRAPS; PLAN 11a', 'my $b = 7; my $x = 3; say "a $ b"; say "$ x"; say "$\nx"; say "${ x }"; say "a ${\nx} b"; say "$ {x}";', out='a 7\n3\n3\n3\na 3 b\n3\n'),
    c('T200-at', 'TRAPS; PLAN 11a', r'''say "a @ b"; say "@"; say "a@"; say "@ x"; say "@@"; say "a@.b";''', out='a @ b\n@\na@\n@ x\n@@\na@.b\n'),
    c('T200-final', 'TRAPS; PLAN 11a', r'''say "cost $";''', compiles=False, err='Final \\$ should be'),
    c('T201', 'TRAPS; PLAN 11a', r'''my $x = 3; my @x = (7, 8, 9); say "$x[1]"; say "${x}[1]"; say "$x\[1]"; say "$x [1]"; say "@{x}[0,1]"; say "@x [0]"; say "$#{x}[0]";''', out='8\n3[1]\n3[1]\n3 [1]\n7 8 9[0,1]\n7 8 9 [0]\n2[0]\n'),
    c('T201-none', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x[1]";''', compiles=False, err='Global symbol "@x"'),
    c('T201-brace', 'TRAPS; PLAN 11a', r'''my @x = (7, 8, 9); say "${x[1]}"; say "@{x[0,1]}";''', out='8\n7 8\n', err='Ambiguous use of \\$\\{x\\[\\.\\.\\.\\]\\} resolved to \\$x\\[\\.\\.\\.\\]'),
    c('T202', 'TRAPS; PLAN 11a', r'''my @x = (7, 8, 9); my $i = 1; say "$x[01]"; say "$x[1.9]"; say "$x[1e0]"; say "$x[0x1]"; say "$x[ 1 ]"; say "$x[$i+1]"; say "$x[$i -1]"; say "$x[-$i]"; say "$x[$#x]"; say "$x[\"0\"]"; say "$x['1']"; say "$x[99999999999999999999]";''', out='8\n8\n8\n8\n8\n9\n7\n9\n9\n7\n8\n9\n'),
    c('T202-lines', 'TRAPS; PLAN 11a', 'my @x = (7, 8, 9); say "$x[\n1]"; say "$x[1 # c\n]"; say "@x[0,\n1]";', out='8\n8\n7 8\n'),
    c('T202-warns', 'TRAPS; PLAN 11a', r'''my @x = (7, 8, 9); say "$x[1,2]";''', out='9\n', err='Multidimensional syntax \\$x\\[1,2\\] not supported'),
    c('T202-under', 'TRAPS; PLAN 11a', r'''my @x = (7, 8, 9); say "$x[1_0]|";''', out='|\n', err='Use of uninitialized value \\$x\\[10\\]'),
    c('T202-quote', 'TRAPS; PLAN 11a', r'''my @x = (7, 8, 9); say "$x["0"]";''', compiles=False, err='Missing right curly or square bracket'),
    c('T203', 'TRAPS; PLAN 11a', r'''my $x = 3; my $y = 4; my @a = (1, 2); say "$x->"; say "$x->y"; say "$x->(1)"; say "$x->%*"; say "$x->$y"; say "$a[0]->"; say "@a[0,1]->"; say "$#a->"; say "${x}->[0]"; say "@{a}->[0]"; say "${x}{a}";''', out='3->\n3->y\n3->(1)\n3->%*\n3->4\n1->\n1 2->\n1->\n3->[0]\n1 2->[0]\n3{a}\n'),
    c('T203-arrow', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x->[0]";''', out='', exit=255, err='as an ARRAY ref'),
    c('T203-postfix', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x->@*";''', out='', exit=255, err='as an ARRAY ref'),
    c('T203-scalar', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x->$*";''', out='', exit=255, err='as a SCALAR ref'),
    c('T203-element', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); say "$a[0][0]";''', out='', exit=255, err='as an ARRAY ref'),
    c('T203-array', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); say "@a->[0]";''', out='', exit=255, err="Can't use an array as a reference"),
    c('T203-hash', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x{a}";''', compiles=False, err='Global symbol "%x"'),
    c('T203-slice', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); say "@a[0,1][0]";''', compiles=False, err='syntax error'),
    c('T203-last', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); say "$#a[0]";''', compiles=False, err='syntax error'),
    c('T204', 'TRAPS; PLAN 11a', r'''say "[@-]"; say "[@+]"; say "[@_]"; say "[@$]"; say "[@1]"; say "$(" eq $( ? "gid" : "no"; say "a$-b"; say "|$|"; say "$$" eq $$ ? "pid" : "no";''', out='[]\n[]\n[]\n[]\n[]\ngid\na0b\n|0\npid\n'),
    c('T204-email', 'TRAPS; PLAN 11a', r'''say "user@example.com";''', compiles=False, err='Possible unintended interpolation of @example'),
    c('T204-declared', 'TRAPS; PLAN 11a', r'''my @example = (1, 2); say "user@example.com"; say "100%"; my %h = (a => 1); say "%h"; sub f() { return 1 } say "&f()";''', out='user1 2.com\n100%\n%h\n&f()\n'),
    c('T204-backslash', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$\{x}|";''', out='|\n', err='Use of uninitialized value \\$\\\\\\{"x"\\}'),
    c('T205', 'TRAPS; PLAN 11a', 'use utf8;\nuse open ":std", ":encoding(UTF-8)";\nmy $x = "e"; say "$xé";', compiles=False, err='Global symbol "\\$xé"'),
    c('T205-digit', 'TRAPS; PLAN 11a', 'use utf8;\nuse open ":std", ":encoding(UTF-8)";\nmy $x = "e"; say "$x٣";', compiles=False, err='Global symbol'),
    c('T205-mark', 'TRAPS; PLAN 11a', 'use utf8;\nuse open ":std", ":encoding(UTF-8)";\nmy $x = "e"; say "$x́";', compiles=False, err='Global symbol'),
    c('T205-text', 'TRAPS; PLAN 11a', 'use utf8;\nuse open ":std", ":encoding(UTF-8)";\nmy $x = "e"; my @a = (1, 2); say "$x→"; say "$x—$x"; say "${x}é"; say "$x·"; say "$a[0]é";', out='e→\ne—e\neé\ne·\n1é\n'),
    c('T205-longest', 'TRAPS; PLAN 11a', r'''my $x = 3; say "$x_";''', compiles=False, err='Global symbol "\\$x_"'),
    c('T206', 'TRAPS; PLAN 11a', r'''my @a = (1, 2, 3); my $i = 0; say "@a[0]"; say "@a[$i]";''', out='1\n1\n', err='(?s)Scalar value @a\\[0\\] better written as \\$a\\[0\\].*Scalar value @a\\[\\.\\.\\.\\] better written'),
    c('T206-quiet', 'TRAPS; PLAN 11a', r'''my @a = (1, 2, 3); my $i = 1; my @w = (0, 2); say "@a[0, 1]"; say "@a[0 .. 1]"; say "@a[$i .. 2]"; say "@a[1,]"; say "@a[2 .. 0]|"; say "@a[-1, 0]"; say "@a[@w]"; say "@a[0 .. 1, 2]"; say "@a[1..1]";''', out='1 2\n1 2\n2 3\n2\n|\n3 1\n1 3\n1 2 3\n2\n'),
    c('T207', 'TRAPS; PLAN 11a', r'''my $t = true; my $f = false; say "[$t][$f]"; my $s = "$f"; say $s + 1;''', out='[1][]\n1\n', err='Argument "" isn.t numeric in addition'),
    c('T207-numbers', 'TRAPS; PLAN 11a', r'''my $n = 1e15; say "$n"; $n = 3.0; say "$n"; $n = 0.1 + 0.2; say "$n"; my @a = (0.1, 1e21, -0.0, 1/3, true); say "@a"; my $x = 5; say "$x" + "$x"; say "0$x" + 1; say "$x.$x" + 1;''', out='1e+15\n3\n0.3\n0.1 1e+21 0 0.333333333333333 1\n10\n6\n6.5\n'),
    c('T208', 'TRAPS; PLAN 11a', r'''my $u; say "a${u}b";''', out='ab\n', err='Use of uninitialized value \\$u in concatenation'),
    c('T208-array', 'TRAPS; PLAN 11a', r'''my @a = (1, undef, 2); say "@a";''', out='1  2\n', err='Use of uninitialized value \\$a\\[1\\] in join or string'),
    c('T208-element', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); say "$a[9]|"; say scalar(@a);''', out='|\n2\n', err='Use of uninitialized value \\$a\\[9\\]'),
    c('T208-slice', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); say "@a[5,6]|"; say scalar(@a);''', out=' |\n2\n', err='Use of uninitialized value in join or string'),
    c('T208-empty', 'TRAPS; PLAN 11a', r'''my @a = (); say "[@a]"; my @b = (1, 2); my @c = (3); say "@b@c"; say "@b" eq join(" ", @b) ? "same" : "differ";''', out='[]\n1 23\nsame\n'),
    c('T209', 'TRAPS; PLAN 11a', r'''my $x = 3; for my $v ("$x", "$x-") { $x = 5; say $v; } my @a = (1, 2); for my $v ("@a") { push @a, 3; say $v; } for my $v ("$a[0]") { $a[0] = 9; say $v; } my @b = map { "$_" } @a; $b[0] = 0; say "@a";''', out='3\n3-\n1 2\n1\n9 2 3\n'),
    c('T210', 'TRAPS; PLAN 11a', r'''my @a = (3, 1, 2); my @b = sort { say "$a[0]$b"; $a <=> $b } @a; say "$_:" for @b; my @c = map { "a$_" } @a; say "@c"; my @d = map { "$_" x 2 } @a; say "@d";''', out='31\n32\n33\n1:\n2:\n3:\na3 a1 a2\n33 11 22\n'),
    c('T210-underscore', 'TRAPS; PLAN 11a', r'''my @a = (3); for (@a) { say "$_[0]|"; }''', out='|\n', err='Use of uninitialized value \\$_\\[0\\]'),
    c('T210-hash', 'TRAPS; PLAN 11a', r'''my @a = (1, 2); my @b = map { "$_", 1 } @a;''', compiles=False, err='syntax error'),
    c('T210-brace', 'TRAPS; PLAN 11a', r'''my $s = 1; my $q = 2; my $y = 3; my $m = 4; my $tr = 5; my $print = 6; my @sort = (7, 8); say "${s}${q}${y}${m}${tr}${print}@{sort}";''', out='1234567 8\n'),
    # ---- step 11a: found by its review
    c('T211', 'TRAPS; PLAN 11a', r"""my @a = (0 .. 20); say "$a[010]"; say "$a[-010]"; say "@a[010, 011]"; say "@a[07 .. 010]";""", out='8\n13\n8 9\n7 8\n'),
    c('T211-eight', 'TRAPS; PLAN 11a', r"""my @a = (0 .. 20); say "$a[08]";""", compiles=False, err='Illegal octal digit .8.'),
    c('T211-large', 'TRAPS; PLAN 11a', r"""my @a = (0 .. 20); say "$a[18446744073709551615]"; say "$a[18446744073709551614]";""", out='20\n19\n'),
    c('T211-edge', 'TRAPS; PLAN 11a', r"""my @a = (0 .. 20); say "$a[9223372036854775807]|";""", out='|\n', err='Use of uninitialized value'),
    c('T212', 'TRAPS; PLAN 11a', r"""my $t = "t"; my $u = "u"; my $x = "a"; my $z = "z"; $t .= ($u = "$x$z$x"); say "$t $u"; $t = "t"; $t .= ($u = (1 ? "$x$z" : 0)); say "$t $u"; $x = 3; say "$x" -1; my @a = (1, 2); sub f() { return "@a" } my $v = f(); say $v;""", out='taza u\ntaz u\n2\n1 2\n'),
    # ---- found by the census's first run, before step 11b was proposed
    c('T213', 'TRAPS', r"""my @a = (1); my $n = ($a[0] = 5) + ($a[0] = 7); say $n; @a = (1); $n = ++$a[0] + ++$a[0]; say $n; @a = (1); $n = (++$a[0]) + $a[0]++; say $n; @a = (1, 2, 3); $n = ($a[0] += 1) + ($a[0] += 1); say $n; @a = (1); my @l = ($a[0] = 5, $a[0] = 7); say "@l"; @a = (1); my $v = (($a[0] = 5), ($a[0] = 7))[0]; say $v;""", out='14\n6\n5\n6\n7 7\n7\n'),
    c('T213-sub', 'TRAPS', r"""my @a = (1); sub nine() { $a[0] = 9; return 1; } my $n = ($a[0] = 5) + nine(); say $n;""", out='10\n'),
    # ---- step 12, hashes: found proposing it
    c('T214', 'TRAPS; PLAN 12', r"""my %h = (true => 1, undef => 2, print => 3, q => 4, x => 5, if => 6, and => 7, v65 => 8); say join ",", sort keys %h; sub f() { return "ff" } my %g = (f() => 1, f => 2); say join ",", sort keys %g; my %n = (1 => "a", 1.0 => "b", "1" => "c", 1e3 => "d", 0.5 => "e"); say join ",", map { "$_=$n{$_}" } sort keys %n;""", out='and,if,print,q,true,undef,v65,x\nf,ff\n0.5=e,1=c,1000=d\n'),
    c('T214-lines', 'TRAPS; PLAN 12', 'my %h = (a\n=> 1, b # c\n => 2); say join ",", sort keys %h;', out='a,b\n'),
    c('T214-octal', 'TRAPS; PLAN 12', r"""my %h = (010 => "a", 0x10 => "c", 01 => "d"); say join ",", sort keys %h; say $h{8}; say $h{010};""", out='1,16,8\na\na\n'),
    c('T214-package', 'TRAPS; PLAN 12', r"""my %h = (a::b => 1);""", compiles=False, err='Bareword "a::b" not allowed'),
    c('T214-minus', 'TRAPS; PLAN 12', r"""my %h = (-a => 1); say keys %h; my %g; $g{-b} = 1; say keys %g;""", out='-a\n-b\n'),
    c('T215', 'TRAPS; PLAN 12', r"""my %h; $h{q} = 1; $h{s} = 2; $h{y} = 3; $h{x} = 4; $h{if} = 5; $h{time} = 6; $h{shift} = 7; $h{true} = 8; $h{undef} = 9; $h{(true)} = 10; $h{v65} = 11; say join ",", sort keys %h;""", out='1,if,q,s,shift,time,true,undef,v65,x,y\n'),
    c('T215-plus', 'TRAPS; PLAN 12', r"""my %h; $h{+b} = 2;""", compiles=False, err='Bareword "b" not allowed'),
    c('T215-number', 'TRAPS; PLAN 12', r"""my %h = (1 => "x", 8 => "y"); say $h{1.0}, $h{01}, $h{1e0}, $h{0+1}, $h{010}, $h{0x8}, $h{4*2}; my %k; $k{1e15} = 1; $k{0.1+0.2} = 2; $k{-0.0} = 3; my $t = true; my $f = false; $k{$t} = 4; $k{$f} = 5; say join ",", map { "[$_]" } sort keys %k;""", out='xxxxyyy\n[],[0],[0.3],[1],[1e+15]\n'),
    c('T215-undef', 'TRAPS; PLAN 12', r"""my %h; my $u; $h{$u} = 1; say scalar(keys %h);""", out='1\n', err='Use of uninitialized value \\$u in hash element'),
    c('T216', 'TRAPS; PLAN 12', r"""my %h = (a => 1); my $v = $h{b}; my $x = $h{c} // 5; my $y = defined $h{d}; my @l = ($h{e}, 1); sub one($p) { return 1 } one($h{f}); say scalar(keys %h); $h{g} &&= 7; say exists $h{g} ? "made" : "not";""", out='1\nmade\n'),
    c('T216-made', 'TRAPS; PLAN 12', r"""my %h = (a => 1); for my $v ($h{p}) { } my @r = map { 1 } $h{q}; @r = sort { 0 } $h{r}, $h{s}; sub all(@x) { return 1 } all(@h{"t", "u"}); for my $v (@h{"v", "w"}) { } say join ",", sort keys %h;""", out='a,p,q,r,s,t,u,v,w\n'),
    c('T217', 'TRAPS; PLAN 12', r"""my %h = (a => 1); for my $v (values %h) { $h{a} = 9; say $v; } %h = (a => 1); for my $v (%h) { $h{a} = 9; say $v; } %h = (a => 1); for my $v ($h{a}) { $h{a} = 9; say $v; } %h = (a => 1); my @r = map { $h{a} = 9; $_ } values %h; say "@r"; %h = (a => 1); for my $k (keys %h) { $h{$k} = 9; $h{z} = 1; say $k; } say scalar(keys %h);""", out='9\na\n9\n9\n9\na\n2\n'),
    c('T218', 'TRAPS; PLAN 12', r"""my %c = (n => 0); sub inc() { $c{n}++; return $c{n} } say join ",", $c{n}, inc(), $c{n}; %c = (n => 0); say $c{n} + inc(); %c = (n => 1); sub chg() { $c{n} = 2; return 9 } my @l = (values(%c), chg()); say "@l"; %c = (n => 1); sub add() { $c{m} = 2; return 9 } @l = (keys(%c), add()); say scalar(@l); %c = (n => 1); my $s = ($c{n} = 5) + ($c{n} = 7); say $s;""", out='1,1,1\n2\n2 9\n2\n14\n'),
    c('T218-order', 'TRAPS; PLAN 12', r"""my %h; my $i = "a"; $h{$i} = ($i = "b"); say join ",", sort keys %h; %h = (); $i = "a"; $h{$i} .= ($i = "b"); say join ",", map { "$_=$h{$_}" } sort keys %h;""", out='b\na=b\n'),
    c('T219', 'TRAPS; PLAN 12', r"""my %h = (a => 1, b => 2); say scalar(%h); my $n = %h; say $n; say %h ? "t" : "f"; my %e; say %e ? "t" : "f"; say %h + 0; say "n" . %h; $n = keys %h; say $n; my @l = %h; say scalar(@l); my @y = (%h) x 2; say scalar(@y);""", out='2\n2\nt\nf\n2\nn2\n2\n4\n8\n'),
    c('T219-odd', 'TRAPS; PLAN 12', r"""my %h = (a => 1, "b"); say scalar(keys %h);""", out='2\n', err='Odd number of elements in hash assignment'),
    c('T219-odd-argument', 'TRAPS; PLAN 12', r"""sub f(%o) { return scalar(keys %o) } say f(a => 1, "b");""", out='', exit=255, err='Odd name/value argument for subroutine'),
    c('T219-twice', 'TRAPS; PLAN 12', r"""my %h = (a => 1, a => 2); say $h{a}, scalar(keys %h); sub f(%o) { return join ",", map { "$_=$o{$_}" } sort keys %o } say f(a => 1, b => 2); my %g = (c => 3); say f(%g, d => 4); sub g($x, %o) { return $x . scalar(keys %o) } say g(1), g(1, a => 2);""", out='21\na=1,b=2\nc=3,d=4\n1011\n'),
    c('T220', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say exists $h{a} + 1;""", out='', exit=255, err='exists argument is not a HASH or ARRAY element'),
    c('T220-delete', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say delete $h{a} + 1;""", out='', exit=255, err='delete argument is not a HASH or ARRAY element or slice'),
    c('T220-fine', 'TRAPS; PLAN 12', r"""my %h = (a => 1, b => 2, c => 3); say exists($h{a}) + 1; say "yes" if exists $h{a} and not exists $h{z}; my $n = delete($h{a}) + 1; say $n; my $e = delete $h{zz}; say defined($e) ? "def" : "undef"; my @d = delete @h{"b", "c"}; say "@d"; say scalar(keys %h); my %u = (a => undef); say exists $u{a} ? 1 : 0, defined $u{a} ? 1 : 0;""", out='2\nyes\n2\nundef\n2 3\n0\n10\n'),
    c('T221', 'TRAPS; PLAN 12', r"""my %h = (a => 1, "a b" => 2, 1 => "x"); my $k = "a"; say "v=$h{a} $h{$k} $h{'a b'} $h{1} $h{01} $h{ a }|$h{a}->|$h{a}::x|$h{a}s|%h";""", out='v=1 1 2 x x 1|1->|1::x|1s|%h\n'),
    c('T221-quote', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say "v=$h{"a"}";""", compiles=False, err='Missing right curly or square bracket'),
    c('T221-slice', 'TRAPS; PLAN 12', r"""my %h = (a => 1, b => 2); say "@h{'a','b'}"; say "@h{a}";""", out='1 2\n1\n', err='Scalar value @h\\{"a"\\} better written as \\$h\\{"a"\\}'),
    c('T221-nested', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say "$h{a}{b}";""", out='', exit=255, err='as a HASH ref'),
    c('T222', 'TRAPS; PLAN 12', r"""my %h = (b => 2, a => 1, c => 3); my @k = keys %h; my @v = values %h; my @p = %h; say $h{$k[0]} == $v[0] && $h{$k[2]} == $v[2] && $p[0] eq $k[0] && $p[1] == $v[0] ? "one order" : "not"; delete $h{a}; $h{a} = 3; say scalar(keys %h); my %g = %h; $g{a} = 9; say $h{a};""", out='one order\n3\n3\n'),
    # ---- step 12: found by its review
    c('T223', 'TRAPS; PLAN 12', 'my %h; $h{\n    true\n} = "a"; $h{ true } = "b"; $h{false   # the flag\n} = "c"; $h{\n    v65 } = "d"; $h{ v65 } = "e"; say join ",", map { "[$_]=$h{$_}" } sort keys %h;', out='[]=c,[1]=a,[A]=d,[true]=b,[v65]=e\n'),
    c('T223-word', 'TRAPS; PLAN 12', 'my %h; $h{\n    name\n} = 1;', compiles=False, err='Bareword "name" not allowed'),
    c('T224', 'TRAPS; PLAN 12', 'my %h = (v65 => 1, v66\n    => 2, v67   # c\n    => 3, name\n    => 4); say join ",", sort keys %h;', out='B,C,name,v65\n'),
    c('T225', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say keys %h + 1;""", compiles=False, err='Type of arg 1 to keys must be hash or array'),
    c('T225-values', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say values %h . "x";""", compiles=False, err='Type of arg 1 to values must be hash or array'),
    c('T225-fine', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say keys(%h) + 1; say "two" if keys %h == 1 or values %h > 5;""", out='2\ntwo\n'),
    c('T226', 'TRAPS; PLAN 12', r"""sub f($x, %) { return "ok $x" } say f(1, 2, 3); say f(1, 2);""", out='ok 1\n', exit=255, err='Odd name/value argument for subroutine'),
    c('T226-entry', 'TRAPS; PLAN 12', r"""sub t() { say "default"; return 1 } sub f($x //= t(), %o) { return 1 } say "before"; f(undef, "k");""", out='before\n', exit=255, err='Odd name/value argument for subroutine'),
    c('T227', 'TRAPS; PLAN 12', r"""my %h = (a => 1); my @r = (0, 0, 0); @r = ("$h{a}->", "$h{a}->%*", "$h{a}::x", "$h{a}(1)"); say "@r";""", out='1-> 1->%* 1::x 1(1)\n'),
    c('T227-index', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say "$h{a}[0]";""", out='', exit=255, err='as an ARRAY ref'),
    c('T227-arrow', 'TRAPS; PLAN 12', r"""my %h = (a => 1); say "$h{a}->{b}";""", out='', exit=255, err='as a HASH ref'),
    c('T228', 'TRAPS; PLAN 12', r"""my %h; @h{"a", "b"} = (1); say exists $h{b} ? "made" : "not"; my @a = (9); @a[1, 2] = (5); say scalar(@a); my @b; @b[2, 1] = (); say scalar(@b); my (%g, $x) = (p => 1, q => 2); say join(",", sort keys %g), defined $x ? "set" : "undef";""", out='made\n3\n3\np,qundef\n'),
    c('T229', 'TRAPS; PLAN 12', r"""my %h = (a => 1, b => 2); sub n() { return %h } my $c = n(); say $c;""", out='2\n'),
    c('T230', 'TRAPS', r"""my @a; my $i = 0; $a[$i = 2] = $i . "v"; say $a[2]; $i = 0; $a[$i = 2] = "$i$i"; say $a[2]; $i = 0; $a[$i = 2] = 0 || $i . "v"; say $a[2]; sub bump() { $i = 2; return 2 } $i = 0; $a[bump()] = $i . "v"; say $a[2]; my %h; $i = "a"; $h{$i = "k"} = $i . "v"; say %h;""", out='2v\n22\n2v\n2v\nkkv\n'),
    c('T230-early', 'TRAPS', r"""my @a; my $i = 0; $a[$i = 2] = $i x 1; say $a[2]; $i = 0; $a[$i = 2] = uc($i . "v"); say $a[2]; $i = 0; $a[$i = 2] = "$i"; say $a[2]; $i = 0; ($a[$i = 2]) = ($i . "v"); say $a[2];""", out='0\n0V\n0\n0v\n'),
    # ---- found proposing step 13
    c('T231', 'TRAPS; PLAN 13', r"""my $r; my $x = $r->{a}; say ref($r); my $s; my $y = $s->[0]; say ref($s); my $t; say exists $t->{a} ? "y" : "n", ref($t); my $u; delete $u->{a}; say ref($u); my $v; say $v->$#*, ref($v);""", out='HASH\nARRAY\nnHASH\nHASH\n-1ARRAY\n'),
    c('T232-dies', 'TRAPS; PLAN 13', r"""my $r; my @x = $r->@*; say "not reached";""", out='', exit=255, err='undefined value as an ARRAY reference'),
    c('T232-dies-count', 'TRAPS; PLAN 13', r"""my $r; my $n = scalar($r->@*); say "not reached";""", out='', exit=255, err='undefined value as an ARRAY reference'),
    c('T232-dies-sort', 'TRAPS; PLAN 13', r"""my $r; my @k = sort $r->@*; say "not reached";""", out='', exit=255, err='undefined value as an ARRAY reference'),
    c('T232-dies-join', 'TRAPS; PLAN 13', r"""my $r; my $j = join(",", $r->@*); say "not reached";""", out='', exit=255, err='undefined value as an ARRAY reference'),
    c('T232-dies-hash', 'TRAPS; PLAN 13', r"""my $r; if ($r->%*) { } say "not reached";""", out='', exit=255, err='undefined value as a HASH reference'),
    c('T232-dies-scalar', 'TRAPS; PLAN 13', r"""my $r; my $x = $$r; say "not reached";""", out='', exit=255, err='undefined value as a SCALAR reference'),
    c('T232-made', 'TRAPS; PLAN 13', r"""sub n(@a) { return scalar(@a) } my $r; for my $x ($r->@*) { } say ref($r); my $s; my @k = keys $s->%*; say ref($s); my $t; my @m = map { $_ } $t->@*; say ref($t); my $u; my @g = grep { $_ } $u->@*; say ref($u); my $v; say n($v->@*), ref($v); my $w; my @s = $w->@[0, 1]; say ref($w); my $p; my $q = pop @$p; say ref($p); my $o; my @vs = values $o->%*; say ref($o);""", out='ARRAY\nHASH\nARRAY\nARRAY\n0ARRAY\nARRAY\nARRAY\nHASH\n'),
    c('T233', 'TRAPS; PLAN 13', r"""my %h; say exists $h{a}{b} ? "y" : "n", exists $h{a} ? "made" : "no"; my %g; my $d = defined $g{a}{b}; say exists $g{a} ? "made" : "no"; my %f; my $x = $f{a}{b}{c}; say join(",", sort keys %f), ref($f{a}{b}); my %e; $e{y}{z} &&= 4; say exists $e{y} ? "made" : "no", exists $e{y}{z} ? "made" : "no"; my %d; if ($d{a} && $d{a}{b}) { } say exists $d{a} ? "made" : "no"; my @a; my $t = $a[3]{k}; say scalar(@a);""", out='nmade\nmade\naHASH\nmademade\nno\n4\n'),
    c('T234-string', 'TRAPS; PLAN 13', r"""my $x = 5; my $y = $x->[0]; say "not reached";""", out='', exit=255, err='as an ARRAY ref while \"strict refs\"'),
    c('T234-kind', 'TRAPS; PLAN 13', r"""my $x = [1]; my $y = $x->{k}; say "not reached";""", out='', exit=255, err='Not a HASH reference'),
    c('T234-empty', 'TRAPS; PLAN 13', r"""my $x = ""; $x->{a} = 1; say "not reached";""", out='', exit=255, err='as a HASH ref while \"strict refs\"'),
    c('T234-false', 'TRAPS; PLAN 13', r"""my $x = false; $x->[0] = 1; say "not reached";""", out='', exit=255, err='as an ARRAY ref while \"strict refs\"'),
    c('T235', 'TRAPS; PLAN 13', r"""my @a = (1, 2); my $r = \@a; say $a[0], ($r->[0] = 5); my $s = [1, 2]; sub f($q) { $q->[0] = 9; return "x" } say $s->[0], f($s); my $t = [1, 2]; say $t->[0] . f($t); my $u = [1, 2]; sub g($q) { $q->[0] = 9; return 1 } say $u->[0] + g($u); my $x = 1; my $p = \$x; say $x, ($$p = 5); my $y = 1; my $o = \$y; sub h($q) { $$q = 9; return 1 } say $y . h($o);""", out='55\n9x\n9x\n10\n55\n91\n'),
    c('T235-string', 'TRAPS; PLAN 13', r"""my $r = {a => 1}; sub f($q) { $q->{a} = 9; return "x" } my $s = "$r->{a}" . f($r); say $s; my $t = [1, 2]; sub g($q) { push $q->@*, 3; return 1 } my @b = ($t->@*, g($t)); say "@b";""", out='1x\n1 2 1\n'),
    c('T236', 'TRAPS; PLAN 13', r"""my $r = [1, 2, 3]; say $r->[0], ($r = [7, 8, 9])->[0];""", out='7\n', err='uninitialized'),
    c('T236-freed', 'TRAPS; PLAN 13', r"""my $r = [1, 2]; sub f($q) { $q->@* = (7, 8); return 1 } my @b = ($r->@*, f($r)); say scalar(@b);""", out='3\n', err='Attempt to free unreferenced scalar'),
    c('T237', 'TRAPS; PLAN 13', r"""my @a = (1, 2, 3); my $r = \@a; for my $v (@a) { $r->[1] = 9; say $v } my $s = [1, 2, 3]; my $t = $s; for my $v ($s->@*) { $t->[1] = 9; say $v } my $u = [1, 2, 3]; for my $v ($u->@*) { $u = [7, 8, 9]; say $v } my $x = 1; my $p = \$x; for my $v ($x) { $$p = 7; say $v }""", out='1\n9\n3\n1\n9\n3\n1\n2\n3\n7\n'),
    c('T238', 'TRAPS; PLAN 13', r"""my $r = [1]; my $i = 0; $r->[$i = 2] = $i . "v"; say $r->[2];""", out='2v\n'),
    c('T239', 'TRAPS; PLAN 13', r"""my @a = (1, 2); my $e = \$a[0]; $$e = 7; say "@a"; shift @a; say $$e, "@a"; my %h = (a => 1); my $f = \$h{a}; $$f = 7; say $h{a}; delete $h{a}; say $$f; my @b = (1, 2); my @r = \(@b); say scalar(@r), ref($r[0]); my $s = \@b[0, 1]; say ref($s); my ($x, $y) = (1, 2); my @t = \($x, $y); ${$t[1]} = 9; say $y;""", out='7 2\n72\n7\n7\n2SCALAR\nSCALAR\n9\n'),
    c('T12-13', 'TRAPS; PLAN 13', r"""my @a=(1,2); my @r; for my $x (@a) { push @r, \$x } ${$r[0]} = 7; say "@a";""", out='7 2\n'),
    c('T240', 'TRAPS; PLAN 13', r"""my @r; for my $i (1 .. 3) { my @a = ($i); push @r, \@a } say join ",", map { $_->[0] } @r; my @s; for my $i (1 .. 3) { my $x = $i; push @s, \$x } say join ",", map { $$_ } @s; my @t; my @o; for my $i (1 .. 3) { @o = ($i); push @t, \@o } say join ",", map { $_->[0] } @t; sub mk() { my @a = (1); return \@a } my $p = mk(); my $q = mk(); $p->[0] = 5; say $q->[0], $p == $q ? "same" : "two";""", out='1,2,3\n1,2,3\n3,3,3\n1two\n'),
    c('T241-identity', 'TRAPS; PLAN 13', r"""my $r = [1, 2]; my $s = $r; say $r == $s ? "y" : "n", [] == [] ? "y" : "n", $r != $s ? "y" : "n"; my @a; say \@a == \@a ? "same" : "diff"; my $x = 5; say \$x == \$x ? "same" : "diff"; say $r ? "t" : "f", !$r ? "t" : "f", defined $r ? "d" : "u";""", out='ynn\nsame\nsame\ntfd\n'),
    c('T241-silent', 'TRAPS; PLAN 13', r"""my $r = [1]; my $s = [1]; say $r == 0 ? "y" : "n"; my $n = $r + 0; say $n > 0 ? "num" : "no"; say "$r" =~ /^ARRAY\(0x[0-9a-f]+\)$/ ? "addr" : "no"; say $r eq $s ? "y" : "n", $r eq $r ? "y" : "n"; my %h = ($r => 1); say join(",", keys %h) =~ /^ARRAY/ ? "key" : "no"; my $c = $r < $s ? 1 : 0; my $m = -$r; say length($r) > 5 ? "len" : "no"; $s++; say ref($s) eq "" ? "a number now" : "ref";""", out='n\nnum\naddr\nny\nkey\nlen\na number now\n'),
    c('T242', 'TRAPS; PLAN 13', r"""my $r = [1]; my $x = 5; say ref($r), ref({}), ref(\$x), ref(\$r), ref(5), ref(undef), ref("x") eq "" ? "empty" : "no"; say ref $r eq "ARRAY" ? "y" : "n"; say ref($r) . "x"; say ref $r . "x";""", out='ARRAYHASHSCALARREFempty\ny\nARRAYx\n\n'),
    c('T242-warns', 'TRAPS; PLAN 13', r"""my $r = [1]; say ref $r == 1 ? "y" : "n";""", out='n\n', err="isn't numeric"),
    c('T243-block', 'TRAPS; PLAN 13', r"""sub f($x) { { $x => 1 } } say ref(f("a")) eq "" ? "a block" : "a hash"; sub g($x) { { lc($x) => 1 } } say ref(g("a")) eq "" ? "a block" : "a hash"; sub h($x) { { "$x" => 1 } } say ref(h("a")); sub i() { {a => 1} } say ref(i()); sub j() { {} } say defined j() ? ref(j()) : "undef";""", out='a block\na block\nHASH\nHASH\nHASH\n'),
    c('T243-term', 'TRAPS; PLAN 13', r"""my $x = "A"; sub g($h) { return ref($h) } sub f($y) { return { lc($y) => 1 } } my @l = ({ lc($x) => 1 }, { $x, 1 }, {}); my $t = $x ? { lc($x) => 1 } : { uc($x) => 2 }; my $u; my $v = $u || { lc($x) => 1 }; my %h = (a => { lc($x) => 1 }); say join ",", ref(f($x)), (map { ref($_) } @l), ref($t), ref($v), ref($h{a}), g({ lc($x) => 1 }), ref(+{ lc($x) => 1 }); my @m = map { { lc($_) => 1 } } ("A"); say scalar(@m), ref($m[0]); say {a => 1}->{a}; say [1, 2]->[1];""", out='HASH,HASH,HASH,HASH,HASH,HASH,HASH,HASH,HASH\n1HASH\n1\n2\n'),
    c('T244', 'TRAPS; PLAN 13', r"""my @a = [1, 2, 3]; say scalar(@a); my $r = {a => 1, a => 2}; say $r->{a}, scalar(keys %$r);""", out='1\n21\n'),
    c('T244-warns', 'TRAPS; PLAN 13', r"""my %h = {a => 1}; say "on";""", out='on\n', err='Reference found where even-sized list expected'),
    c('T244-odd', 'TRAPS; PLAN 13', r"""my $r = {a => 1, "b"}; say "on";""", out='on\n', err='Odd number of elements in anonymous hash'),
    c('T245', 'TRAPS; PLAN 13', r"""my $r = [1, [2, 3]]; my @c = @$r; $c[0] = 8; $c[1][0] = 9; say $r->[0], $r->[1][0]; my @x = ([0]) x 2; $x[0][0] = 5; say $x[1][0]; my @a = (1, 2); my $s = [@a]; $a[0] = 9; say $s->[0]; my $q = {}; $q->{self} = $q; say $q->{self}{self} == $q ? "cycle" : "no";""", out='19\n5\n1\ncycle\n'),
    c('T246', 'TRAPS; PLAN 13', r"""my @a = (1, 2); my $r = \@a; say $$r[0], ${$r}[1]; my @r = ([1, 2], [3, 4]); say ${$r[1]}[0], $r[1][0]; my $s = [1, 2, 3]; say scalar(@$s[0, 1]), "|", @$s[1];""", out='12\n33\n2|2\n'),
    c('T246-not', 'TRAPS; PLAN 13', r"""my @r = (\5, \6); say $$r[1];""", compiles=False, err=r'Global symbol "\$r" requires explicit package name'),
    c('T246-arrow', 'TRAPS; PLAN 13', r"""my $r = [[1, 2], [3]]; say @$r->[0];""", out='', exit=255, err="Can't use an array as a reference"),
    c('T246-push', 'TRAPS; PLAN 13', r"""my $r = [1, 2]; push $r, 3;""", compiles=False, err='Experimental push on scalar is now forbidden'),
    c('T247', 'TRAPS; PLAN 13', r"""my $r = [1, 2, 3]; my $i = 1; my $h = {a => 1}; say "$r->[0]$r->[1] $r->[$i] $r->[$i+1] $r->[-1] $r->[ 0 ] $h->{a} $h->{ a }"; say "$r->@* | $r->$#* | $r->@[0,1] | @{$r} | $#{$r} | @$r[0,1]"; say "$r ->[0]" =~ /^ARRAY\(0x[0-9a-f]+\) ->\[0\]$/ ? "text" : "no", "$r->" =~ /->$/ ? "text" : "no", "$r->foo" =~ /->foo$/ ? "text" : "no", "%$r" =~ /^%ARRAY/ ? "text" : "no"; say "email@$r";""", out='12 2 3 3 1 1 1\n1 2 3 | 2 | 1 2 | 1 2 3 | 2 | 1 2\ntexttexttexttext\nemail1 2 3\n'),
    c('T247-chain', 'TRAPS; PLAN 13', r"""my $r = [1, 2, 3]; say "$r->[0]->[1]";""", out='', exit=255, err='as an ARRAY ref while \"strict refs\"'),
    c('T247-brace', 'TRAPS; PLAN 13', r"""my $r = [1, 2, 3]; say "$r->[0]{x";""", compiles=False, err='Missing right curly or square bracket'),
    c('T247-scalar', 'TRAPS; PLAN 13', r"""my $x = 5; my $r = \$x; say "$$r|${$r}|$r->$*|${ $r }";""", out='5|5|5|5\n'),
    c('T247-element', 'TRAPS; PLAN 13', r"""my $x = 5; my $r = \$x; say "$$r[0]";""", out='', exit=255, err='Not an ARRAY reference'),
    c('T247-code', 'TRAPS; PLAN 13', r"""my $r = [1, 2]; say "@{[ scalar(@$r) ]} ${\ scalar(@$r)} @{[ map { $_ * 2 } @$r ]}";""", out='2 2 2 4\n'),
    c('T248', 'TRAPS; PLAN 13', r"""my $r; $r->{a}{b}[2] = 1; say ref($r), ref($r->{a}), ref($r->{a}{b}), scalar($r->{a}{b}->@*); my $s; $$s = 5; say ref($s), $$s; my $t; $t->[0]++; $t->[1] .= "x"; $t->[2] += 5; say "@$t"; my $u; push $u->@*, 1; my $v; $v->@* = (1, 2); my $w; unshift @$w, 1; say ref($u), ref($v), ref($w); my @a; push $a[2]->@*, 1; say scalar(@a), ref($a[2]), defined $a[0] ? "d" : "u"; my %h; $h{y}{z} //= 4; $h{w}{v} ||= 5; say $h{y}{z}, $h{w}{v}; my $o; ($o->[0], $o->[1]) = (1, 2); say "@$o";""", out='HASHHASHARRAY3\nSCALAR5\n1 x 5\nARRAYARRAYARRAY\n3ARRAYu\n45\n1 2\n'),
    c('T249', 'TRAPS; PLAN 13, the review', r"""my $r; for my $v ($r, $r) { say defined $v ? "d " . ref($v) : "u"; push $r->@*, 1; } my $cfg; sub get() { $cfg->{x} = 1; return 0 } my @l = ($cfg, get()); say defined $l[0] ? ref($l[0]) : "undef"; my $q; my $x; ($q->[0], $x) = ($q, 1); say ref($q->[0]);""", out='u\nd ARRAY\nHASH\nARRAY\n'),
    c('T250', 'TRAPS; PLAN 13, the review', r"""my @l = (undef, undef); for my $x (@l) { $x->[0] = 1 } say join ",", map { ref($_) || "plain" } @l; my @m = (undef); $_->{n} = 1 for @m; say ref($m[0]); my %h = (a => undef); for my $v (values %h) { $v->{z} = 1 } say ref($h{a}); sub f($p) { $p->[0] = 1; return 0 } my $u; f($u); say defined $u ? "made" : "undef";""", out='ARRAY,ARRAY\nHASH\nHASH\nundef\n'),
    c('T251', 'TRAPS; PLAN 13, the review', r"""my $r = [1, 2, 3]; my @m = map { $r = [7, 8, 9]; $_ * 10 } $r->@*; say scalar(@m);""", out='3\n', err='Attempt to free unreferenced scalar'),
    c('T251-for', 'TRAPS; PLAN 13, the review', r"""my $r = [1, 2, 3]; for my $x ($r->@*, 0) { $r = [7, 8, 9]; say $x; }""", out='1\n', exit=255, err='Use of freed value in iteration'),
    c('T251-chain', 'TRAPS; PLAN 13, the review', r"""my @a = ([1, 2]); for my $x ($a[0][0], $a[0][1]) { $a[0] = [8, 9]; say $x; }""", out='1\n', exit=255, err='Use of freed value in iteration'),
    c('T252', 'TRAPS; PLAN 13, the review', r"""sub f() { return undef } f()->[0] = 5; say "not reached";""", out='', exit=255, err='undefined value as an ARRAY reference'),
    c('T252-or', 'TRAPS; PLAN 13, the review', r"""my $r; my $s; ($r || $s)->[0] = 5; say "not reached";""", out='', exit=255, err='undefined value as an ARRAY reference'),
    c('T252-ternary', 'TRAPS; PLAN 13, the review', r"""my $r; my $s; my $c = 1; ($c ? $r : $s)->[0] = 5; say ref($r), defined $s ? "d" : "u";""", out='ARRAYu\n'),
    c('T253', 'TRAPS; PLAN 13, the review', r"""my $x = "abc"; my $r = \$x; say "<${ $r }->[0]>";""", out='', exit=255, err='as an ARRAY ref'),
    c('T253-postfix', 'TRAPS; PLAN 13, the review', r"""my $x = "abc"; my $r = \$x; my $s = [1, 2]; say "$r->$*[0] $r->$*->[0] $s->@*[0] $s->$#*[0]";""", out='abc[0] abc->[0] 1 2[0] 1[0]\n'),
    c('T254', 'TRAPS; PLAN 13, the review', r"""my $k = "a"; say({ $k => 1 }->{a});""", compiles=False, err='syntax error'),
    c('T254-braces', 'TRAPS; PLAN 13, the review', r"""my @k = keys %{ {} };""", compiles=False, err='Unmatched right curly bracket'),
    c('T254-word', 'TRAPS; PLAN 13, the review', r"""my @true = (1); say scalar(@{true});""", out='1\n'),
    c('T255', 'TRAPS; PLAN 13, the review', r"""my $r = g(); $r->$* = 7; my $x; say defined $x ? $x : "undef"; sub g() { return \$x }""", out='7\n'),
    c('T256', 'TRAPS; PLAN 13, the review', r"""my $r = [1]; say defined $r->@* ? 1 : 0;""", compiles=False, err='some'),
    # ---- found building step 13a
    c('T258', 'TRAPS; PLAN 13a, as built', r"""my $r = [1, 2]; my @l = map { $r = [7]; $_ } ($r->[0], $r->[1]); say "@l";""", exit='nonzero'),
    c('T259', 'TRAPS; PLAN 13a, as built', r"""my $r = [0]; my @a = (0); my %h; my ($t, $u, $v) = ("t", "u", "v"); my ($x, $z) = ("a", "b"); $t .= ($r->[0] = $x . $z); $u .= ($a[0] = $x . $z); $v .= ($h{k} = $x . $z); say $t, "|", $r->[0], "|", $u, "|", $a[0], "|", $v, "|", $h{k};""", out='tab|ab|uab|ab|vab|ab\n'),
    c('T340', 'TRAPS; PLAN 13a, as built', r"""say {a => 1}->{a}; say {"a", 2}->{a};""", out='1\n2\n'),
    c('13a-arrow-blank', 'PLAN 13a, as built', r"""my $h = {a => 1}; say $h-> {a}; my @a = ([1, 2]); say $a[0] [1]; my %g = (x => {y => 3}); say $g{x} {y};""", out='1\n2\n3\n'),
    c('13a-bracketed-made', 'PLAN 13a, as built', r"""my $r; ($r)->[0] = 5; say ref $r;""", out='ARRAY\n'),
    c('13a-no-warning', 'PLAN 13a, as built', r"""if (my $r = [1]) { say "y" }""", out='y\n'),
    c('13a-list-slice-subscript', 'PLAN 13a, as built', r"""my $x = ([1, 2])[0][1]; say $x;""", out='2\n'),
    c('13a-anon-subscript', 'PLAN 13a, as built', r"""my $x = [1, 2][0];""", compiles=False, err='syntax error'),
    c('13a-call-chain-step', 'PLAN 13a, as built', r"""my @x = ([1]); sub f() { return $x[0] } ++f()->[0]; say $x[0][0];""", out='2\n'),
    c('13a-deep-free', 'PLAN 13a, as built', r"""my $l; for (1 .. 1000000) { $l = [$l] } my $n = 0; while (defined $l) { $l = $l->[0]; $n++ } say $n;""", out='1000000\n'),
    c('13a-list-assign-made', 'PLAN 13a, as built', r"""my $o; ($o->[0], $o->[1]) = (1, 2); say "@$o";""", out='1 2\n'),
    # ---- found by the review of step 14 (D78)
    c('T257', 'TRAPS; DECISIONS D78', r"""sub f($n) { my @x = (1) x $n } say f(3) ? "true" : "false"; my (@a, %h, $g, $h); sub g() { my ($p, $q) = (7, 8) } sub k() { @a = (5, 6) } sub l() { ($g, $h) = (1, 2, 3) } sub m2() { my %x = (a => 1) } sub n() { @h{"p", "q"} = (1, 2) } sub o() { @a[0, 1] = (8, 9) } sub q2() { @a = () } say join ",", scalar(f(3)), scalar(g()), scalar(k()), scalar(l()), scalar(m2()), scalar(n()), scalar(o()), scalar(q2());""", out='true\n3,2,2,3,2,2,2,0\n'),
    # ---- step 12a, as built (D104; LANGUAGE "Hashes")
    c('D104-blank', 'DECISIONS D104', r"""my %h = (a => 1); say $h {a};""", out='1\n'),
    c('D104-void-exists', 'DECISIONS D104', r"""my %h = (a => 1); exists $h{a}; keys %h; say "quiet";""", out='quiet\n'),
    c('D104-kv-slice', 'DECISIONS D104', r"""my %h = (a => 1, b => 2, c => 3); my %g = %h{"a", "b"}; say scalar(%g);""", out='2\n'),
    c('12a-minus-word', 'LANGUAGE Hashes', r"""my %g = (-bar => 1, x => 2); say join(",", sort keys %g); say defined($g{-bar}) ? 1 : 0;""", out='-bar,x\n1\n'),
    c('12a-word-is-no-call', 'LANGUAGE Hashes', r"""sub total() { return "called" } my %g = (if => 1, print => 2, total => 3); say join(",", sort keys %g), $g{total}, $g{ if };""", out='if,print,total31\n'),
    c('12a-one-key', 'LANGUAGE Hashes', r"""my %n = (1 => "a", 1.0 => "b", "1" => "c"); say scalar(%n), $n{1}, $n{(true)};""", out='1cc\n'),
    c('12a-undef-key', 'LANGUAGE Hashes', r"""my %h; my $u; $h{$u} = 1; say exists $h{""} ? "empty" : "none";""", out='empty\n', err='uninitialized'),
    c('12a-and-assign', 'LANGUAGE Hashes', r"""my %h; $h{k} &&= 1; say exists $h{k} ? "made" : "not", defined $h{k} ? "set" : "undef";""", out='madeundef\n'),
    c('12a-read-makes-nothing', 'LANGUAGE Hashes', r"""my %h; my $v = $h{k}; say exists $h{k} ? "made" : "not";""", out='not\n'),
    c('12a-odd', 'LANGUAGE Hashes', r"""my %h = (1, 2, 3); say exists $h{3} ? "key" : "none", defined $h{3} ? "set" : "undef";""", out='keyundef\n', err='Odd number of elements'),
    c('12a-count', 'LANGUAGE Hashes', r"""my %h = (a => 1, b => 2); my $n = %h; my %e; say $n, keys(%h) + 0, scalar(%h), %e ? "some" : "none";""", out='222none\n'),
    c('12a-length', 'LANGUAGE Hashes', r"""my %h = (a => 1); say length(%h);""", out='1\n', err='length\\(\\) used on %h'),
    c('12a-defined', 'LANGUAGE Hashes', r"""my %h = (a => 1); say defined(%h) ? 1 : 0;""", exit='nonzero', err="Can't use 'defined\\(%hash\\)'"),
    c('12a-map-block', 'LANGUAGE Hashes', r"""my @a = (1, 2); my %g = map { ($_ => 1) } @a; say join(",", sort keys %g);""", out='1,2\n'),
    c('12a-delete-said', 'LANGUAGE Hashes', r"""my %h = (a => 1, b => 2); say $h{a}, delete $h{a};""", out='11\n'),
    # ---- step 12b, as built (LANGUAGE "A loop over a hash", "Slices")
    c('12b-slice-read', 'LANGUAGE Slices', r"""my %h = (a => 1, b => 2); my @v = @h{"b", "nope", "a"}; say scalar(@v), defined $v[1] ? "d" : "u", exists $h{nope} ? "made" : "not";""", out='3unot\n'),
    c('12b-slice-swap', 'LANGUAGE Slices', r"""my %h = (a => 1, b => 2); @h{"a", "b"} = @h{"b", "a"}; say $h{a}, $h{b}; my @r = (1, 2, 3); @r[0, 1] = ("x", "y"); say "@r";""", out='21\nx y 3\n'),
    c('12b-slice-of-one', 'LANGUAGE Slices', r"""my %h = (a => 1); say @h{"a"};""", out='1\n', err='better written as'),
    c('12b-slice-among-targets', 'LANGUAGE Slices', r"""my @a = (1, 2, 3); (@a[0, 1], my $z) = (7, 8, 9); say "@a $z";""", out='7 8 3 9\n'),
    c('12b-delete-slice', 'LANGUAGE Slices', r"""my %h = (a => 1, b => 2, c => 3); my @d = delete @h{"a", "c"}; say "@d", scalar(%h);""", out='1 31\n'),
    c('12b-keys-loop', 'LANGUAGE A loop over a hash', r"""my %h = (a => 0, b => 1); for my $k (sort keys %h) { delete $h{$k} if $h{$k} == 0; } say join(",", sort keys %h);""", out='b\n'),
    c('12b-values-loop', 'LANGUAGE A loop over a hash', r"""my %h = (a => 1, b => 2); for my $v (values %h) { $h{new} = 1; } say scalar(%h);""", out='3\n'),
    c('12b-range-to-a-hash', 'LANGUAGE A loop over a hash', r"""my %h = (a => 1, b => 2); for my $i (1 .. %h) { $h{"n$i"} = $i; } say scalar(%h);""", out='4\n'),
    c('12b-parameter', 'LANGUAGE A hash as the last parameter', r"""sub box($text, %opt) { my %o = (left => "[", right => "]", %opt); return $o{left} . $text . $o{right}; } say box("a"), box("b", left => "<", right => ">");""", out='[a]<b>\n'),
    c('12b-string-keys', 'LANGUAGE A hash\'s element in a string', r"""my %h = (a => 1, "a b" => 2); my $i = 0; say "$h{'a b'}$h{ a }$h{a}::x $h{a}->x";""", out='211::x 1->x\n'),
    c('12b-string-slice', 'LANGUAGE A hash\'s element in a string', r"""my %h = (a => 1, b => 2); say "@h{'a','b'} %h";""", out='1 2 %h\n'),
    # ---- D105: a sub or a method with no signature
    c('D105-any', 'PLAN', 'sub f { return 7 } say f(1, 2, 3);', out='7\n'),
    c('D105-none', 'PLAN', 'sub f() { return 7 } say f(1);', err='Too many arguments', exit=255),
    c('D105-run', 'PLAN', 'my $n = 0; sub f { return 1 } f($n++, $n++); say $n;', out='2\n'),
    c('D105-anon', 'PLAN', 'my $f = sub { 3 }; say $f->(1, 2);', out='3\n'),
    c('D105-anon-none', 'PLAN', 'my $f = sub () { 3 }; say $f->(1);', err='Too many arguments', exit=255),
    c('D105-method', 'PLAN', 'use experimental "class"; class P { method m { 5 } } say P->new->m(1, 2);', out='5\n'),
    c('D105-method-none', 'PLAN', 'use experimental "class"; class P { method z () { 6 } } say P->new->z(1);', err='Too many arguments', exit=255),
    c('D105-slice', 'PLAN', 'my @a = (1); sub f { 1 } f(@a[3, 4]); say scalar(@a);', out='5\n'),
    c('D105-element', 'PLAN', 'my @a = (1); sub f { 1 } f($a[5]); say scalar(@a);', out='1\n'),
]

# Step 16's rows are a file of their own, docs/briefs/claims16.py, so that
# it merges beside the steps built at the same time.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims16 import STEP16  # noqa: E402
CLAIMS += STEP16
from claims17 import STEP17  # noqa: E402
CLAIMS += STEP17
# And step 13d's, docs/briefs/claims13d.py.
from claims13d import STEP13D  # noqa: E402
CLAIMS += STEP13D
# And step 14's, docs/briefs/claims14.py.
from claims14 import STEP14  # noqa: E402
CLAIMS += STEP14
# And the census reading's, docs/briefs/claimscensus.py.
from claimscensus import CENSUS  # noqa: E402
CLAIMS += CENSUS
# And step 24's, docs/briefs/claims24.py: the examples' bends.
from claims24 import STEP24  # noqa: E402
CLAIMS += STEP24
# And the fuzzer's, docs/briefs/claimsfuzz.py.
from claimsfuzz import FUZZ  # noqa: E402
CLAIMS += FUZZ
# And step 16d's, docs/briefs/claims16d.py.
from claims16d import STEP16D  # noqa: E402
CLAIMS += STEP16D
# And step 22's, docs/briefs/claims22.py.
from claims22 import STEP22  # noqa: E402
CLAIMS += STEP22
# And step 21's, docs/briefs/claims21.py.
from claims21 import STEP21  # noqa: E402
CLAIMS += STEP21
# And step 19's, docs/briefs/claims19.py.
from claims19 import STEP19  # noqa: E402
CLAIMS += STEP19
# And step 18a's, docs/briefs/claims18.py.
from claims18 import STEP18  # noqa: E402
CLAIMS += STEP18
# And step 20's proposal's, docs/briefs/claims20.py.
from claims20 import STEP20  # noqa: E402
CLAIMS += STEP20

def run(perl, prelude, code, flags, said=None):
    # Step 21: a row may give perl its stdin (bytes), its arguments and
    # variables of its environment, as a golden test's headers do.
    said = said or {}
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'claim.pl')
        open(path, 'w', encoding='utf-8', newline='').write(prelude + code + '\n')
        env = {'PATH': os.environ.get('PATH', ''), 'PERL_HASH_SEED': '1', **said.get('env', {})}
        stdin = said.get('stdin')
        # Step 21b: and files (a dict of name to bytes), in the directory
        # perl runs in, which is its own.
        # (Step 18a: a file may be in a directory, a module's; and `inc`
        # names the directories perl is given as -I.)
        for name, content in said.get('files', {}).items():
            os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
            open(os.path.join(d, name), 'wb').write(content)
        try:
            r = subprocess.run([perl, *flags, *[f'-I{i}' for i in said.get('inc', [])], 'claim.pl', *said.get('args', [])], cwd=d, env=env,
                               input=stdin if stdin is not None else b'', capture_output=True, timeout=10)
        except subprocess.TimeoutExpired:
            return None, b'', b'(no end in 10 seconds)'
        return r.returncode, r.stdout, r.stderr

def judge(said, status, out, err):
    """What differs from what the document says; nothing if nothing does."""
    wrong = []
    if 'outbytes' in said and out != said['outbytes']:
        wrong.append(f'stdout is not the bytes {said["outbytes"]!r}')
    out, err = out.decode('utf-8', 'replace'), err.decode('utf-8', 'replace')
    if said.get('compiles', True) is False:
        if status == 0:
            wrong.append('it compiles')
        elif said.get('err', 'some') != 'some' and not re.search(said['err'], err):
            wrong.append(f'perl -c does not say /{said["err"]}/')
        return wrong, out, err
    if 'out' in said and out != said['out']:
        wrong.append(f'stdout is {out!r}, not {said["out"]!r}')
    if 'outre' in said and not re.fullmatch(said['outre'], out):
        wrong.append(f'stdout {out!r} is not /{said["outre"]}/')
    want = said.get('err', 'none')
    if want == 'none' and err:
        wrong.append('stderr is not empty')
    elif want == 'some' and not err:
        wrong.append('stderr is empty')
    elif want not in ('none', 'some') and not re.search(want, err):
        wrong.append(f'stderr does not have /{want}/')
    want = said.get('exit', 0)
    if want == 'nonzero' and status == 0 or want != 'nonzero' and status != want:
        wrong.append(f'exit status is {status}, not {want}')
    return wrong, out, err

# ---- step 13b, the whole container through a reference (PLAN 13, "13b, as
# built"; TRAPS T341 to T345)
CLAIMS += [
    c('T341', 'TRAPS; PLAN 13b', r"""my $q = [3]; $q->[3] = 1; $q->@* = sort { ($a // 0) <=> ($b // 0) } $q->@*; say join(",", map { $_ // "u" } $q->@*); my @a = (3); $a[3] = 1; my $ra = \@a; @a = sort { ($a // 0) <=> ($b // 0) } $ra->@*; say join(",", map { $_ // "u" } @a); my @b = (2); $b[2] = 1; my $rb = \@b; $rb->@* = sort { ($a // 0) <=> ($b // 0) } @b; say join(",", map { $_ // "u" } @b); my @d = (3); $d[3] = 1; @d = sort { ($a // 0) <=> ($b // 0) } @d; say join(",", map { $_ // "u" } @d);""", out='u,u,1,3\nu,u,1,3\nu,1,2\n1,3\n'),
    c('T342', 'TRAPS; PLAN 13b', r"""my $r = [1, 2]; my @l = ($r->@*, ($r = [9])->[0]); say scalar(@l);""", out='', exit='nonzero'),
    c('T342-push', 'TRAPS; PLAN 13b', r"""my $r = [1, 2]; push $r->@*, ($r = [9]); say scalar($r->@*);""", out='', exit='nonzero'),
    c('T342-map', 'TRAPS; PLAN 13b', r"""my $r = [1, 2]; my @m = map { $r = [7]; $_ } @{$r}; say scalar(@m);""", out='', exit='nonzero'),
    c('T343', 'TRAPS; PLAN 13b', r"""my $r = [1, 2]; my $h = {a => 1}; say @{$r} [0]; say @{$r}
[1]; say %{$h}{"a"};""", out='1\n2\na1\n'),
    c('T343-arrow', 'TRAPS; PLAN 13b', r"""my $r = [1, 2]; say @{$r}->[0];""", out='', exit=255, err="Can't use an array as a reference"),
    c('T344', 'TRAPS; PLAN 13b', r"""my $r; push $r->@*, defined($r) ? "made" : "not"; my $s; $s->@* = (defined($s) ? "made" : "not"); my $t; my $i = 0; $t->@[$i] = (defined($t) ? "made" : "not"); say "$r->[0] $s->[0] $t->[0]";""", out='made not not\n'),
    c('T345', 'TRAPS; PLAN 13b', r"""my $r = [3, 1, 2]; say join(",", sort $r->@*); say join(",", sort $r ->@*); my @s = sort $r; say scalar(@s);""", out='1,2,3\n1,2,3\n1\n'),
    c('13b-makes', 'PLAN 13b', r"""my ($a1, $a2, $a3, $a4, $a5, $a6, $a7) ; push $a1->@*, 1; unshift $a2->@*, 1; splice($a3->@*, 0, 0, 1); $a4->@* = (1); $a5->%* = (a => 1); $a6->@[0] = (1); $a7->@{"a"} = (1); say join(",", map { ref } $a1, $a2, $a3, $a4, $a5, $a6, $a7);""", out='ARRAY,ARRAY,ARRAY,ARRAY,HASH,ARRAY,HASH\n'),
    c('13b-reads-make', 'PLAN 13b', r"""my ($b1, $b2, $b3, $b4, $b5, $b6) ; my $x = pop $b1->@*; $x = shift $b2->@*; $x = $b3->$#*; my @k = keys $b4->%*; for my $v ($b5->@*) { } my @s = $b6->@[0]; say join(",", map { ref } $b1, $b2, $b3, $b4, $b5, $b6);""", out='ARRAY,ARRAY,ARRAY,HASH,ARRAY,ARRAY\n'),
    c('13b-reads-die', 'PLAN 13b', r"""my $r; my @x = $r->@*;""", out='', exit=255, err="Can't use an undefined value as an ARRAY reference"),
    c('13b-count-dies', 'PLAN 13b', r"""my $r; say "x" if $r->%*;""", out='', exit=255, err="Can't use an undefined value as a HASH reference"),
    c('13b-wrong-kind', 'PLAN 13b', r"""my $r = {}; push $r->@*, 1;""", out='', exit=255, err='Not an ARRAY reference'),
    c('13b-slice-of-one', 'PLAN 13b', r"""my $r = [1, 2]; my $h = {a => 1}; my @x = ($r->@[0], $h->@{a}); say "@x";""", out='1 1\n'),
    c('13b-defined', 'PLAN 13b', r"""my $r = [1]; say defined $r->@*;""", compiles=False, err=r"defined\(@array\)"),
    c('13b-not-compiled', 'PLAN 13b', r"""my $r = [1]; say $r->@*[0];""", compiles=False, err='syntax error'),
    c('13b-word-alone', 'PLAN 13b', r"""my @true = (1, 2); my @name = (3); my @a; say scalar(@{true}), scalar(@{ name }), $#{a};""", out='21-1\n'),
    c('13b-brace-first', 'PLAN 13b', r"""my @k = keys %{ {} };""", compiles=False, err='Unmatched right curly bracket'),
    c('13b-count-in-places', 'PLAN 13b', r"""my $l = [5, 6, 7]; my %by; $by{$l->@*} = 1; say keys %by; say $l->@* x 2; say "n" . $l->$#*;""", out='3\n33\nn2\n'),
    c('13b-copy-shallow', 'PLAN 13b', r"""my $grid = [[1], [2]]; my @rows = $grid->@*; push $rows[0]->@*, 9; say join(",", $grid->[0]->@*);""", out='1,9\n'),
]

def main(argv):
    perl = os.environ.get('CURLY_PERL', 'perl')
    prelude = NEW
    only = []
    i = 0
    while i < len(argv):
        if argv[i] == '--perl':
            perl = argv[i + 1]; i += 2
        elif argv[i] == '--old':
            prelude = OLD; i += 1
        else:
            only.append(argv[i]); i += 1
    version = subprocess.run([perl, '-e', 'print $^V'], capture_output=True, text=True).stdout
    print(f'perl {version} ({perl}), each program after: {prelude.strip()}')
    # A row marked roles is a statement about the roles perl (D181, D186),
    # which has no other way to be asked; without that perl the row fails.
    roles = os.environ.get('CURLY_PERL_ROLES', '/opt/perl-5.42-roles/bin/perl')
    print(f'roles perl ({roles}) for the rows marked roles')
    # (A row that could not be run is counted apart, so that the rest can
    # be seen to hold: it is no statement shown wrong, and still fails the
    # run, since nothing has shown it right.)
    differ = 0
    unrun = 0
    for id, where, code, said in CLAIMS:
        if only and id not in only:
            continue
        compiles = said.get('compiles', True)
        flags = ['-c'] if not compiles else ['-CSDA'] if said.get('csda') else []
        which = roles if said.get('roles') else perl
        if said.get('roles') and not shutil.which(roles):
            unrun += 1
            print(f'NOT RUN {id} ({where})\n    no roles perl at {roles} (tools/perl-roles/build.sh)')
            continue
        status, out, err = run(which, '' if said.get('raw') else prelude, code, flags, said)
        wrong, out, err = judge(said, status, out, err)
        if wrong or only:
            differ += bool(wrong)
            print(f'{"DIFFERS" if wrong else "as said"} {id} ({where})\n    {code}')
            for w in wrong:
                print(f'    {w}')
            print(f'    exit {status}; stdout {out!r}; stderr {err!r}')
    n = len(only) or len(CLAIMS)
    print(f'{n} claims: {n - differ - unrun} as said, {differ} differ from what the documents say, {unrun} not run')
    return 1 if differ or unrun else 0

# ---- step 15, proposed (PLAN 15; TRAPS T300 to T315). The program is
# claim.pl, and its first line is `use v5.42;`: a statement written on
# the first line of `code` is on line 2.
CLAIMS += [
    c('T300', 'TRAPS; PLAN 15', 'die;', out='', exit=255, err=r'^Died at claim\.pl line 2\.\n$'),
    c('T300-empty', 'TRAPS; PLAN 15', 'die "";', out='', exit=255, err=r'^Died at claim\.pl line 2\.\n$'),
    c('T300-false', 'TRAPS; PLAN 15', 'die false;', out='', exit=255, err=r'^Died at claim\.pl line 2\.\n$'),
    c('T300-array', 'TRAPS; PLAN 15', 'my @a; die @a;', out='', exit=255, err=r'^Died at claim\.pl line 2\.\n$'),
    c('T300-two-empty', 'TRAPS; PLAN 15', 'die "", "";', out='', exit=255, err=r'^Died at claim\.pl line 2\.\n$'),
    c('T300-joined', 'TRAPS; PLAN 15', 'my @a = (1, 2); die "a", @a, 1.5, true;', out='', exit=255, err=r'^a121\.51 at claim\.pl line 2\.\n$'),
    c('T300-undef', 'TRAPS; PLAN 15', 'my $u; die "x", $u;', out='', exit=255, err=r'Use of uninitialized value'),
    c('T301', 'TRAPS; PLAN 15', 'die "a\\nb";', out='', exit=255, err=r'^a\nb at claim\.pl line 2\.\n$'),
    c('T301-newline', 'TRAPS; PLAN 15', 'say "out"; die "x\\n\\n";', out='out\n', exit=255, err=r'^x\n\n$'),
    c('T301-number', 'TRAPS; PLAN 15', 'die 0;', out='', exit=255, err=r'^0 at claim\.pl line 2\.\n$'),
    c('T302', 'TRAPS; PLAN 15', 'my $x;\nmy $y = $x //\n  die "u";', out='', exit=255, err=r'^u at claim\.pl line 3\.\n$'),
    c('T302-args', 'TRAPS; PLAN 15', 'die "a",\n  "b";', out='', exit=255, err=r'^ab at claim\.pl line 2\.\n$'),
    c('T302-map', 'TRAPS; PLAN 15', 'my @a = map {\n  die "m" if $_ == 2; $_ } (1, 2);', out='', exit=255, err=r'^m at claim\.pl line 3\.\n$'),
    c('T302-map-one', 'TRAPS; PLAN 15', 'my @a = map { $_ == 2 ?\n  die("m") : $_ } (1, 2);', out='', exit=255, err=r'^m at claim\.pl line 2\.\n$'),
    c('T302-elsif', 'TRAPS; PLAN 15', 'my $x;\nif (0) {\n} elsif ($x\n  // die "u") { }', out='', exit=255, err=r'^u at claim\.pl line 4\.\n$'),
    c('T302-while', 'TRAPS; PLAN 15', 'my $x;\nwhile ($x\n  // die "u") { }', out='', exit=255, err=r'^u at claim\.pl line 3\.\n$'),
    c('T302-for-third', 'TRAPS; PLAN 15', 'my $x;\nfor (my $i = 0;\n  $i < 3;\n  $x // die "u") { }', out='', exit=255, err=r'^u at claim\.pl line 3\.\n$'),
    c('T302-default', 'TRAPS; PLAN 15', 'sub f($p,\n  $q = die "d") { }\nf(1);', out='', exit=255, err=r'^d at claim\.pl line 3\.\n$'),
    c('T302-sub', 'TRAPS; PLAN 15', 'sub f() {\n  die "in f";\n}\nsay "a",\n  f();', out='', exit=255, err=r'^in f at claim\.pl line 3\.\n$'),
    c('T302-modifier', 'TRAPS; PLAN 15', 'my $x;\nsay "x" if\n  $x // die "m";', out='', exit=255, err=r'^m at claim\.pl line 3\.\n$'),
    c('T303', 'TRAPS; PLAN 15', 'my $x = die("x") . "y";', out='', exit=255, err=r'Possible precedence issue with control flow operator \(die\)'),
    c('T303-test', 'TRAPS; PLAN 15', 'if (die "u") { }', out='', exit=255, err=r'Possible precedence issue with control flow operator \(die\)'),
    c('T303-modifier', 'TRAPS; PLAN 15', 'say 1 if die "q";', out='', exit=255, err=r'Possible precedence issue with control flow operator \(die\)'),
    c('T303-brackets', 'TRAPS; PLAN 15', 'die ("a") . "b";', out='', exit=255, err=r'(?s)Possible precedence.*\na at claim\.pl line 2\.\n$'),
    c('T303-quiet', 'TRAPS; PLAN 15', 'my $x = (die "x") || 1;', out='', exit=255, err=r'^x at claim\.pl line 2\.\n$'),
    c('T303-until', 'TRAPS; PLAN 15', 'until (die "x") { }', out='', exit=255, err=r'^x at claim\.pl line 2\.\n$'),
    c('T303-right', 'TRAPS; PLAN 15', 'my $u; my $v = 1 + ($u // die "undef\\n");', out='', exit=255, err=r'^undef\n$'),
    c('T304', 'TRAPS; PLAN 15', 'sub f($n) { try { return "r$n" if $n; die "d\\n" } catch ($e) { return "c$e" } return "end" } say f(1); print f(0);', out='r1\ncd\n'),
    c('T304-loop', 'TRAPS; PLAN 15', 'for my $i (1 .. 3) { try { next if $i == 2; last if $i == 3; say $i } catch ($e) { } } say "done";', out='1\ndone\n'),
    c('T304-label', 'TRAPS; PLAN 15', 'L: for my $i (1 .. 3) { for my $j (1 .. 3) { try { next L if $j == 2; say "$i$j" } catch ($e) { } } } say "out";', out='11\n21\n31\nout\n'),
    c('T304-catch', 'TRAPS; PLAN 15', 'for my $i (1 .. 3) { try { die "x\\n" } catch ($e) { last if $i == 2; say $i } } say "done";', out='1\ndone\n'),
    c('T305', 'TRAPS; PLAN 15', 'try { try { die "in\\n" } catch ($e) { die "mid: $e" } } catch ($e) { print "out: $e" } try { die "x" } catch ($e) { try { die $e } catch ($f) { print $f } }', out='out: mid: in\nx at claim.pl line 2.\n'),
    c('T305-bare', 'TRAPS; PLAN 15', 'try { die "x\\n" } catch ($e) { die }', out='', exit=255, err=r'^Died at claim\.pl line 2\.\n$'),
    c('T306', 'TRAPS; PLAN 15', 'try { my $x = 1 / 0 } catch ($e) { print "caught: $e" }', out='caught: Illegal division by zero at claim.pl line 2.\n'),
    c('T307-latin1', 'TRAPS; PLAN 15', 'die "caf\\x{e9}";', out='', exit=255, outbytes=b'', err=r'^caf\ufffd at claim'),
    c('T307-wide', 'TRAPS; PLAN 15', 'die "\\x{263a}";', out='', exit=255, err=r'Wide character in die'),
    c('T307-open', 'TRAPS; PLAN 15', "use open ':std', ':encoding(UTF-8)'; die \"\\x{263a}\";", out='', exit=255, err='^\u263a at claim\\.pl line 2\\.\\n$'),
    c('T307-nonchar', 'TRAPS; PLAN 15', "use open ':std', ':encoding(UTF-8)'; die \"\\x{fdd0}\";", out='', exit=255, err=r'Unicode non-character U\+FDD0'),
    c('T307-warn', 'TRAPS; PLAN 15', 'warn "\\x{263a}";', out='', err=r'Wide character in warn'),
    c('T308', 'TRAPS; PLAN 15', 'my @a = (5, 3, 8, 1, 9, 2, 7, 4, 6, 0); for my $k (1 .. 20) { my @b = @a; my $n = 0; try { @b = sort { die "x\\n" if ++$n == $k; $a <=> $b } @b } catch ($e) { } print "@b" eq "@a" ? "" : "moved $k\\n"; } say "kept";', out='kept\n'),
    c('T308-map', 'TRAPS; PLAN 15', 'my @a = (3, 1, 2); my $n = 0; try { @a = map { die "x\\n" if ++$n == 2; $_ * 2 } @a } catch ($e) { } say "@a";', out='3 1 2\n'),
    c('T309', 'TRAPS; PLAN 15', 'my %h; sub d() { die "x\\n" } try { $h{x} .= d() } catch ($e) { } say exists $h{x} ? "made" : "not"; my @a; try { $a[3] += d() } catch ($e) { } say scalar(@a);', out='made\n4\n'),
    c('T309-nothing', 'TRAPS; PLAN 15', 'sub d() { die "x\\n" } my @a = (1, 2); try { push @a, 3, d() } catch ($e) { } my ($x, $y) = (1, 2); try { ($x, $y) = (5, d()) } catch ($e) { } my %h = (a => 1); try { %h = (b => 2, c => d()) } catch ($e) { } my @s = (1, 2, 3); try { splice(@s, 1, 1, d()) } catch ($e) { } try { @s = (7, d()) } catch ($e) { } say scalar(@a), " $x $y ", join(",", sort keys %h), " @s";', out='2 1 2 a 1 2 3\n'),
    c('T310', 'TRAPS; PLAN 15', 'my $e = 1; try { die "a\\n" } catch ($e) { my $e = 2; say $e } try { die "b\\n" } catch ($e) { $e = "c"; say $e } say $e;', out='2\nc\n1\n'),
    c('T310-underscore', 'TRAPS; PLAN 15', 'try { die "a\\n" } catch ($_) { }', compiles=False, err=r'Can\'t use global \$_ in "my"'),
    c('T311', 'TRAPS; PLAN 15', '# line 0\ndie "x";', out='', exit=255, err=r'^x\.\n$'),
    c('T311-quoted', 'TRAPS; PLAN 15', '#line 7 "a b.pl"\ndie "x";', out='', exit=255, err=r'^x at a b\.pl line 7\.\n$'),
    c('T311-bare-file', 'TRAPS; PLAN 15', '# line 100 other.pl\ndie "x";', out='', exit=255, err=r'^x at other\.pl line 100\.\n$'),
    c('T311-tabs', 'TRAPS; PLAN 15', '#\tline\t100\ndie "x";', out='', exit=255, err=r'^x at claim\.pl line 100\.\n$'),
    c('T311-not', 'TRAPS; PLAN 15', '  # line 100\n# line 100x\n# LINE 100\nsay 1; # line 100\ndie "x";', out='1\n', exit=255, err=r'^x at claim\.pl line 6\.\n$'),
    c('T311-string', 'TRAPS; PLAN 15', 'my $s = "\n# line 100\n"; die "x";', out='', exit=255, err=r'^x at claim\.pl line 4\.\n$'),
    c('T312', 'TRAPS; PLAN 15', 'try { die "x\\n" } catch ($e) { print "[$@]" } say "[$@]";', out='[][]\n'),
    c('T313-finally', 'TRAPS; PLAN 15', 'try { die "x\\n" } catch ($e) { say "c" } finally { say "f" }', out='c\nf\n', err=r'try/catch/finally is experimental'),
    c('T313-defer', 'TRAPS; PLAN 15', '{ defer { say "d" } say "b" }', compiles=False, err=r'syntax error'),
    c('T314', 'TRAPS; PLAN 15', 'my $r = warn "w\\n"; say $r; warn; warn ""; warn "a", "b"; say "on";', out='1\non\n', err=r"^w\nWarning: something's wrong at claim\.pl line 2\.\nWarning: something's wrong at claim\.pl line 2\.\nab at claim\.pl line 2\.\n$"),
    c('T314-undef', 'TRAPS; PLAN 15', 'my $u; warn $u; say 1;', out='1\n', err=r'Use of uninitialized value \$u in warn'),
    c('T314-stderr', 'TRAPS; PLAN 15', 'print STDERR "x\\n"; say STDERR "y"; say "out"; my @a = (1, 2); say STDERR @a;', out='out\n', err=r'^x\ny\n12\n$'),
    c('T315', 'TRAPS; PLAN 15', '... if 1;', compiles=False, err=r'syntax error'),
    c('T315-value', 'TRAPS; PLAN 15', 'my $x = ...;', compiles=False, err=r'syntax error'),
    c('T315-alone', 'TRAPS; PLAN 15', 'sub f() { ... } say "a"; f();', out='a\n', exit=255, err=r'^Unimplemented at claim\.pl line 2\.\n$'),
    c('T53-15', 'TRAPS T53; PLAN 15', 'try { die "x" } catch { say "c" }', compiles=False, err=r'catch block requires a \(VAR\)'),
    c('T65-15', 'TRAPS T65; PLAN 15', 'sub f() { try { my $x = 42 } catch ($e) { } } say "[", f(), "]"; sub g() { try { die "x\\n" } catch ($e) { my $y = "c" } } say "[", g(), "]";', out='[42]\n[c]\n'),
    c('15-no-try-value', 'PLAN 15', 'my $x = try { 1 } catch ($e) { 2 };', compiles=False, err=r'syntax error'),
    c('15-try-no-catch', 'PLAN 15', 'try { die "x" } say "after";', compiles=False, err=r'syntax error'),
    c('15-two-catches', 'PLAN 15', 'try { die "a\\n" } catch ($e) { say 1 } catch ($f) { say 2 }', compiles=False, err=r'syntax error'),
    c('15-label', 'PLAN 15', 'L: try { die "a\\n" } catch ($e) { say 1 }', out='1\n'),
    c('15-empty', 'PLAN 15', 'try { } catch ($e) { say 1 } try { die "x\\n" } catch ($e) { } say "on";', out='on\n'),
    c('15-or-die', 'PLAN 15', 'my $x = 0; $x or die "zero\\n";', out='', exit=255, err=r'^zero\n$'),
    c('15-in-sort', 'PLAN 15', 'my @a = (3, 1, 2); try { my @s = sort { die "s\\n" if $a == 2; $a <=> $b } @a } catch ($e) { print "c $e" } my @c = sort { $a <=> $b } @a; say "@c";', out='c s\n1 2 3\n'),
    c('15-frozen', 'PLAN 15', 'my @a = (1, 2, 3); try { for my $x (@a) { die "f\\n" if $x == 2 } } catch ($e) { push @a, 4; print $e } try { my @m = map { die "m\\n" if $_ == 2; $_ } @a } catch ($e) { push @a, 5; print $e } say "@a";', out='f\nm\n1 2 3 4 5\n'),
    c('15-deep', 'PLAN 15', 'sub f($n) { die "deep\\n" if $n == 0; return f($n - 1) } try { f(50) } catch ($e) { print $e } say "ok";', out='deep\nok\n'),
]

# ---- step 15, what its review found (PLAN 15; TRAPS T316 to T320)
CLAIMS += [
    c('T316', 'TRAPS; PLAN 15', 'my $i = 0;\ntry {\n  while ($i < 2 || die "w") {\n    $i++;\n    next if $i == 2;\n    say "body";\n  }\n} catch ($e) { print "caught: $e" }\nmy $j = 0;\ntry {\n  until ($j >= 1 && die "u") {\n    $j++;\n    if ($j) {\n      say "in";\n    }\n  }\n} catch ($e) { print "caught: $e" }', out='body\ncaught: w at claim.pl line 4.\nin\ncaught: u at claim.pl line 14.\n'),
    c('T316-body', 'TRAPS; PLAN 15', 'my $i = 0;\nwhile ($i < 2 || die "w") {\n  $i++;\n  say "body";\n  say "more";\n}', outre='(body\nmore\n){2}', exit=255, err=r'^w at claim\.pl line 6\.\n$'),
    c('T317', 'TRAPS; PLAN 15', 'my ($x, $y);\ntry {\n(\n $x,\n $y)\n = (1, die "b");\n} catch ($e) { print $e }\nmy %h = (k => 1);\ntry {\n$h{k} =\n  die "a";\n} catch ($e) { print $e }\ntry {\nmy $v = 1 +\n  $h{k} +\n  die "c";\n} catch ($e) { print $e }', out='b at claim.pl line 5.\na at claim.pl line 12.\nc at claim.pl line 17.\n'),
    c('T317-array', 'TRAPS; PLAN 15', 'my @a;\ntry {\n@a\n = (1, die "b");\n} catch ($e) { print $e }\nmy %h;\ntry {\n%h\n = (1, die "c");\n} catch ($e) { print $e }', out='b at claim.pl line 5.\nc at claim.pl line 9.\n'),
    c('T318', 'TRAPS; PLAN 15', 'sub f($x,\n      $y = die "default") {\n  return $x;\n}\ntry {\n  f(\n    2);\n} catch ($e) { print $e }', out='default at claim.pl line 3.\n'),
    c('T319', 'TRAPS; PLAN 15', 'my $s = "1e-310"; my $v = $s + 0;\ntry { die "a" } catch ($e) {}\nsay "out";\ndie "x\\n";', out='out\n', exit=34, err=r'^x\n$'),
    c('T319-pow', 'TRAPS; PLAN 15', 'my $n = 10; my $v = $n ** -400; die "x\\n";', out='', exit=34, err=r'^x\n$'),
    c('T319-truth', 'TRAPS; PLAN 15', 'my $s = "1e-310"; say "ok" if $s; die "x\\n";', out='ok\n', exit=255, err=r'^x\n$'),
    c('T320', 'TRAPS; PLAN 15', 'say STDERR ("x"), "y";', out='', err=r'^xy\n$'),
    c('15-not-die', 'PLAN 15', 'my $x = !die("x");', out='', exit=255, err=r'^x at claim\.pl line 2\.\n$'),
    c('15-list', 'PLAN 15', 'my @a = (1, 2, 3); try { die map { $_ * 2 } @a } catch ($e) { print $e } try { die reverse @a } catch ($e) { print $e } my $x = 0; try { my $v = $x || die "a", "b" } catch ($e) { print $e }', out='246 at claim.pl line 2.\n321 at claim.pl line 2.\nab at claim.pl line 2.\n'),
    c('15-defined-or', 'PLAN 15', 'sub boom() { die "x\\n" } my %i; try { $i{k} //= boom() } catch ($e) { } my @e; try { $e[2] ||= boom() } catch ($e) { } say exists $i{k} ? "made" : "not", scalar(@e);', out='made3\n'),
]

# ---- step 13c, references to scalars (PLAN 13, "13c, as built"; TRAPS
# T346 to T350)
CLAIMS += [
    c('13c-ref', 'PLAN 13c; TRAPS T242', 'my $x = 1; my $y = \\$x; say ref \\$x; say ref \\$y; say ref $y; my $u; say ref \\$u; $x = [1]; say ref $y;', out='SCALAR\nREF\nSCALAR\nSCALAR\nREF\n'),
    c('13c-made', 'PLAN 13c; TRAPS T248', 'my $r; $$r = 5; say ref $r, " ", $$r; my $s; $s->$*++; say $$s; my %h; $h{a}->$* = 5; say ref $h{a}; my @a; ${ $a[0] } .= "x"; say ${ $a[0] };', out='SCALAR 5\n1\nSCALAR\nx\n'),
    c('13c-read-undef', 'PLAN 13c; D107', 'my $r; my $v = $r->$*;', out='', exit=255, err=r'^Can\'t use an undefined value as a SCALAR reference at claim\.pl line 2\.\n$'),
    c('13c-not-scalar', 'PLAN 13c; D107', 'my $r = [1]; say $$r;', out='', exit=255, err=r'^Not a SCALAR reference at claim\.pl line 2\.\n$'),
    c('13c-string-ref', 'PLAN 13c; T234', 'my $r = ""; ${ $r } = 1;', out='', exit=255, err=r'Can\'t use string \(""\) as a SCALAR ref'),
    c('13c-call-head', 'PLAN 13c; T252', 'my ($r, $s); ($r || $s)->$* = 5;', out='', exit=255, err=r'Can\'t use an undefined value as a SCALAR reference'),
    c('13c-identity', 'PLAN 13c; D112', 'my $x = 1; say \\$x == \\$x ? "same" : "diff"; my $r = \\$x; say $r == [1] ? "s" : "d";', out='same\nd\n'),
    c('13c-new-each-time', 'PLAN 13c; TRAPS T240', 'my @r; for (1..3) { my $x = $_; push @r, \\$x } say join ",", map { $_->$* } @r; my @w; my @q = (1, 2); while (my $e = shift @q) { push @w, \\$e } say join ",", map { $_->$* } @w; my @c; for (my $i = 0; $i < 3; $i++) { push @c, \\$i } say join ",", map { $_->$* } @c;', out='1,2,3\n1,2\n3,3,3\n'),
    c('13c-sub-cells', 'PLAN 13c', 'sub f($n) { my $x = $n; return \\$x } my $p = f(1); my $q = f(2); say $p->$*, $q->$*, $p == $q ? "s" : "d"; sub g($p) { $p = 7; return \\$p } my $x = 1; my $r = g($x); say $x, $r->$*;', out='12d\n17\n'),
    c('13c-lost-assignment', 'PLAN 13c; TRAPS T129, T259', 'my $x = "a"; my $r = \\$x; my ($y, $z) = ("b", "c"); my $t = "t"; $t .= ($$r = $y . $z); say $t, "|", $x; $t .= ($r->$* = "$y$z"); say $t;', out='tbc|bc\ntbcbc\n'),
    c('13c-arrow-after', 'PLAN 13c', 'my $x = [7]; my $r = \\$x; say $r->$*->[0]; say ${$r}->[0];', out='7\n7\n'),
    c('13c-subscript-after-postfix', 'PLAN 13c', 'my $x = [7]; my $r = \\$x; say $r->$*[0];', compiles=False, err=r'syntax error'),
    c('13c-orders', 'PLAN 13c; TRAPS T344', 'my $r; ${ $r } = defined($r) ? "made" : "not"; my $s; ${ $s } .= defined($s) ? "made" : "not"; my $t; ${ $t } //= defined($t) ? "made" : "not"; say $$r, $$s, $$t;', out='notmademade\n'),
    c('13c-cycle', 'PLAN 13c', 'my $r; $$r = $r; say ref $r; say $$r == $r ? "cycle" : "no";', out='REF\ncycle\n'),
    c('13c-thrown', 'PLAN 13c; D142', 'my $x = 1; try { die \\$x } catch ($e) { say ref $e, $e->$* }', out='SCALAR1\n'),
    c('13c-thrown-uncaught', 'PLAN 13c; D142', 'my $x = 1; die \\$x;', out='', exit=255, err=r'^SCALAR\(0x[0-9a-f]+\)$'),
    c('13c-reference-to-element', 'PLAN 13c; D110', 'my @a = (1); my $r = \\$a[0]; say ref $r; my $s = \\my $x; say ref $s;', out='SCALAR\nSCALAR\n'),
    c('13c-file-cell', 'PLAN 13c; TRAPS T255', 'my $early = early(); $early->$* = 7; my $late; say $late; sub early() { return \\$late }', out='7\n'),
    c('13c-assignment-is-the-scalar', 'PLAN 13c', 'my $x = 1; my $r = \\$x; say(($r->$* = 5), ($x = 7));', out='77\n'),
    c('13c-list-assignment-in-a-sub', 'PLAN 13c', 'my $x = 1; my $r = \\$x; sub swap() { (${ $r }, my $z) = (5, 6); return 1; } say(${ $r }, swap());', out='51\n'),
    c('13c-makes-what-the-scalar-is', 'PLAN 13c', 'my $x; my $r = \\$x; $x->[0] = $r->$*; say ref $x->[0], $x->[0] == $x ? " itself" : "";', out='ARRAY itself\n'),
    c('13c-step-then-repeat', 'PLAN 13c', 'my $c = 3; my $rc = \\$c; say($rc->$*++ x 2, " ", $c); my $l = 0; my $rl = \\$l; ($rl->$*) = (7, 8); say $l;', out='33 4\n7\n'),
    c('T346', 'TRAPS; PLAN 13c', 'my $x = 1; my $r = \\$x; say $$r + ($x = 5); $x = 1; sub h($v, $w) { return "$v$w" } say h($$r, ($x = 5)); $x = 1; say $$r . "a" . ($x = 5); $x = 1; say $x + ($$r = 5);', out='10\n55\n5a5\n10\n'),
    c('T347', 'TRAPS; PLAN 13c', 'my $x = 1; my $r = \\$x; for my $v ($$r) { $$r = 9; say $v } $x = 1; for my $v ($x) { $$r = 9; say $v } $x = 1; for my $v ($$r) { $x = 9; say $v }', out='9\n9\n9\n'),
    c('T348', 'TRAPS; PLAN 13c', 'my $x; my @a = (\\$x); my $i = 5; ${ $a[$i = 0] } = $i . "v"; say $x;', out='0v\n'),
    c('T349', 'TRAPS; PLAN 13c', 'my $r; ($$r, my $x) = ($r, 1); say ref $$r;', out='REF\n'),
    c('T350', 'TRAPS; PLAN 13c', 'my $r; my $d = defined $$r; say defined $r ? "made" : "not"; my $s; for my $v ($$s) { } say defined $s ? "made" : "not"; my $t; my @l = map { 1 } $$t; say defined $t ? "made" : "not"; my $u; sub f($v) { return } f($$u); say defined $u ? "made" : "not";', out='made\nmade\nmade\nmade\n'),
]

# ---- found on Stevan's Mac (TRAPS T351): a reference as a count is its
# address, which no test may ask perl to build
CLAIMS += [
    c('T351', 'TRAPS', 'my $r = [1]; say(0 + $r > 1_000_000 ? "big" : "small"); my $x = "" x $r; say length $x; my @l = ($r .. 1); say scalar @l;', out='big\n0\n0\n'),
    c('T351-mac', 'TRAPS', 'my $x = "" x 5000000000; my @m = (5000000000 .. 1); say length($x), scalar(@m);', out='00\n'),
]

# ---- step 17, what perl 5.42's class has of roles, the bootstrap and
# representations (PLAN 17, "Roles, from the start")
CLAIMS += [
    c('17-role', 'PLAN 17', CLASS + 'role Eq { }', compiles=False, err='syntax error'),
    c('17-does', 'PLAN 17', CLASS + 'class P :does(Eq) { }', compiles=False, err='Unrecognized class attribute does'),
    c('17-reftype', 'PLAN 17', CLASS + 'class P { field $x = 1; field @l; } say builtin::reftype(P->new);', out='OBJECT\n'),
    c('17-not-hash', 'PLAN 17', CLASS + 'class P { field $x = 1; } my $o = P->new; my $v = $o->{x};', exit=255, err=r'^Not a HASH reference at '),
    c('17-bless', 'PLAN 17', CLASS + 'class P { } my $o = P->new; bless $o, "Q";', exit=255, err=r"^Can't bless an object reference at "),
    c('17-new', 'PLAN 17', CLASS + 'class P { sub new { return "mine" } } say P->new;', out='mine\n', err=r'Subroutine new redefined'),
    c('17-method-count', 'PLAN 17', CLASS + 'class P { method m($x) { $x } } try { P->new->m() } catch ($e) { print $e } try { P->new->m(1, 2) } catch ($e) { print $e }', out="Too few arguments for subroutine 'P::m' (got 0; expected 1) at claim.pl line 3.\nToo many arguments for subroutine 'P::m' (got 2; expected 1) at claim.pl line 3.\n"),
]

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

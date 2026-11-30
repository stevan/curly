#!/usr/bin/env python3
"""The merge of step 21 into main (2026-11-28): programs on the places
where step 21's input, files and handles meet what main had and the branch
never saw (17a's classes, 16d, 22, D245 to D247), each run under perl and
the compiler by step 21b's reader's `both.py` (fresh directories with the
same files, stdout, stderr, the exit status and the files left compared,
a collection at every allocation and poison on).

    python3 docs/briefs/merge-21/cases.py        # from the root
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'step21b-review', 'reader'))
from both import both

C = "use experimental 'class';\n"
CASES = [
# ---- (a) the watermark: method calls, new, readers, ADJUST, defaults
C + "class L { method log($m) { open(my $fh, '>>', 'log.txt') or die \"no\\n\"; print $fh \"$m\\n\"; } }\nmy $l = L->new;\nfor my $i (1 .. 4) { $l->log($i); }\nsay 'done';",
C + "class L { method go { for my $i (1 .. 3) { open(my $fh, '>>', 'log.txt') or die \"no\\n\"; print $fh \"$i\\n\"; } return 1; } }\nsay L->new->go;",
C + "class L { field $n :param; ADJUST { open(my $fh, '>>', 'log.txt') or die \"no\\n\"; print $fh \"$n\\n\"; } }\nL->new(n => $_) for 1 .. 3;\nsay 'ok';",
C + "sub w($x) { open(my $fh, '>>', 'log.txt') or die \"no\\n\"; print $fh \"$x\\n\"; return $x }\nclass P { field $a = main::w(1); field $b = main::w(2); method sum { $a + $b } }\nsay P->new->sum; say P->new->sum;",
C + "class P { field $fh :param :reader; method put($s) { print $fh $s; } }\nopen(my $o, '>', 'out.txt') or die \"no\\n\";\nmy $p = P->new(fh => $o);\n$p->put(\"a\\n\"); $p->put(\"b\\n\"); close($o); say 'end';",
C + "class P { field $fh; method open_it { open($fh, '>', 'out.txt') or die \"no\\n\"; } method put($s) { print $fh $s } }\nmy $p = P->new; $p->open_it; $p->put(\"x\\n\"); say 'end';",
C + "class P { field $out :param; method out { $out } method hi { print { $self->out } \"hi\\n\"; } }\nopen(my $o, '>', 'o.txt') or die \"no\\n\";\nP->new(out => $o)->hi; close($o); open(my $i, '<', 'o.txt') or die; print <$i>;",
C + "class P { field $fh :param; method lines { my @l = <$fh>; return scalar(@l) } }\nopen(my $i, '<', 'in.txt') or die \"no\\n\";\nsay P->new(fh => $i)->lines;",
C + "class P { method first($fh) { my $l = <$fh>; chomp($l); return $l } }\nopen(my $i, '<', 'in.txt') or die \"no\\n\";\nmy $p = P->new; say $p->first($i); say $p->first($i);",
C + "class R { field @lines; method load($n) { open(my $fh, '<', $n) or die \"no: $!\\n\"; while (my $l = <$fh>) { chomp($l); push @lines, $l } close($fh); return scalar(@lines) } }\nsay R->new->load('in.txt');",
C + "class R { method load($n) { open(my $fh, '<', $n) or return 'missing'; return 'there' } }\nsay R->new->load('in.txt'); say R->new->load('nope.txt');",
C + "class R { method why($n) { if (open(my $fh, '<', $n)) { return 'ok' } my $e = \"$!\"; return $e } }\nsay R->new->why('nope.txt');",
C + "class R { method why($n) { open(my $fh, '<', $n) or die \"cannot: $!\\n\"; } }\nR->new->why('nope.txt');",
C + "class R { method why($n) { open(my $fh, '<', $n) or die \"cannot\"; } }\nR->new->why('nope.txt');",
C + "class R { method rd { open(my $fh, '<', 'in.txt') or die; my $l = <$fh>; die \"bad line\"; } }\nR->new->rd;",
C + "class R { method rd { open(my $fh, '<', 'in.txt') or die; my $l = <$fh>; close($fh); die \"bad line\"; } }\nR->new->rd;",
C + "class R { method rd { open(my $fh, '<', 'in.txt') or die; my $l = <$fh>; die \"bad line\\n\"; } }\ntry { R->new->rd } catch ($e) { print \"caught $e\" }\nsay 'after';",
C + "class P { field $fh :param; }\nopen(my $o, '<', 'in.txt') or die;\nmy $p = P->new(fh => $o); say ref($o);",
C + "class P {}\nopen(my $o, '<', 'in.txt') or die;\nmy $p = P->new; say $o == $p ? 'same' : 'differ';",
C + "class P {}\nmy $p = P->new; print $p \"x\\n\";",
C + "class P {}\nmy $p = P->new; my $l = <$p>;",
C + "class P {}\nmy $p = P->new; open($p, '<', 'in.txt') or die; say ref($p);",
C + "class P { field $x :param; }\nmy $p = P->new(x => 1); open(my $fh, '<', $p) or die \"no\\n\";",
C + "class P { method name { 'in.txt' } }\nmy $p = P->new; open(my $fh, '<', $p->name) or die \"no\\n\"; print <$fh>;",
C + "my $w;\nclass P { method m { $w = undef; return 's' } }\nopen($w, '>', 'o.txt') or die;\nprint $w P->new->m, \"t\\n\";\nsay 'end';",
C + "class P { field $fh; method set($h) { $fh = $h } method m { return 's' } }\nopen(my $w, '>', 'o.txt') or die;\nprint $w P->new->m, \"t\\n\"; close($w); say -s 'o.txt' ? 1 : 0;",
C + "class P { field $fh :reader; ADJUST { open($fh, '>', 'a.txt') or die \"no\\n\" } }\nmy $p = P->new; print { $p->fh } \"x\\n\"; say 'end';",
C + "class P { field @h; method add($n) { open(my $fh, '<', $n) or die; push @h, $fh; return scalar(@h) } }\nmy $p = P->new; $p->add('in.txt'); say $p->add('nonl.txt');",
C + "class P { method count { my $n = 0; $n++ while <STDIN>; $n } }\nsay P->new->count;",
C + "class P { method count { my $n = 0; while (my $l = <STDIN>) { $n++ } $n } }\nsay P->new->count;",
C + "class P { field $n :param; method go { exit $n } }\nsay 'a'; P->new(n => 3)->go; say 'b';",
C + "class P { method arg { scalar(@ARGV) } method home { exists $ENV{PATH} ? 'y' : 'n' } }\nsay P->new->arg; say P->new->home;",
C + "class P { method put { printf STDERR \"%d\\n\", 5; printf STDOUT \"%s\\n\", 'o'; } }\nP->new->put;",
C + "class P { method m { eof(STDIN) ? 'end' : 'more' } }\nsay P->new->m;",
C + "my $f = sub ($n) { open(my $fh, '>>', 'log.txt') or die; print $fh \"$n\\n\"; };\nclass P { field $cb :param; method go { $cb->($_) for 1 .. 3; 1 } }\nsay P->new(cb => $f)->go;",
# ---- (d) errno and step 22's functions
"my $x = sqrt(2); die \"x\\n\";",
"my $x = log(2); die \"x\\n\";",
"my $x = exp(-1000); die \"x\\n\";",
"my $x = exp(1); my $y = sin(1) + cos(1) + atan2(1, 2); die \"x\\n\";",
"my $x = 2 ** 0.5; die \"x\\n\";",
"my $x = int(7.5) + abs(-3) + hex('ff') + oct('17'); die \"x\\n\";",
"srand(3); my $x = rand(); die \"x\\n\";",
"my $t = time; die \"x\\n\";",
"my $x = 6 & 3 | 1 ^ 2; my $y = 1 << 3; die \"x\\n\";",
"open(my $fh, '<', 'in.txt') or die; my $x = sqrt(2); die \"x\\n\";",
"open(my $fh, '<', 'nope.txt'); my $x = log(2); die \"x\\n\";",
"open(my $fh, '<', 'nope.txt'); my $x = exp(1); die \"x\\n\";",
"my $l = <STDIN>; my $x = sqrt(9); die \"x\\n\";",
"open(my $fh, '<', 'nope.txt'); my $x = sqrt(2); say \"$!\";",
"open(my $fh, '<', 'nope.txt'); my $x = log(2); say \"$!\";",
"open(my $fh, '<', 'nope.txt'); my $x = exp(-1000); say \"$!\";",
"open(my $fh, '<', 'nope.txt'); my $x = exp(-1000); die \"x\\n\";",
"my @l = <STDIN>; my $x = sqrt(2) + log(3) + exp(1) + sin(1); die \"x\\n\";",
"open(my $fh, '<', 'in.txt') or die; my @l = <$fh>; my $x = log(3); die \"x\\n\";",
"open(my $fh, '<', 'nope.txt'); my $x = 2 ** -1080; say \"$!\";",
"open(my $fh, '>', 'w.txt') or die; print $fh hex('1f'), \"\\n\"; close($fh); my $x = sqrt(16); die \"x\\n\";",
# ---- (e) 16d with handles
"open(my $fh, '<', 'in.txt') or die \"no\\n\";\nsay 'ok';",
"sub f($n) { open(my $fh, '<', $n) or return 'none'; return 'some' }\nsay f('in.txt'); say f('zz');",
"for my $n ('in.txt', 'zz', 'nonl.txt') { open(my $fh, '<', $n) or next; my @l = <$fh>; say scalar(@l); }",
"for my $n ('in.txt', 'zz', 'nonl.txt') { open(my $fh, '<', $n) or last; say $n; }",
"open(my $fh, '<', 'in.txt') and say 'opened';",
"open(my $fh, '<', 'zz') and die \"x\\n\"; say 'on';",
"open(my $fh, '<', 'in.txt') or die \"no\\n\"; close($fh) or die \"close\\n\"; say 'ok';",
"open(my $fh, '<', 'in.txt') or die \"no\\n\"; my $l = <$fh> or die \"empty\\n\"; print $l;",
"open(my $fh, '<', 'zero.txt') or die; my $l = <$fh>; $l = <$fh> or die \"zero\\n\"; print $l;",
"open(my $fh, '<', 'in.txt') or die; my $n = 0; my $l; do { $n++ } while ($l = <$fh>); say $n;",
"open(my $fh, '<', 'zero.txt') or die; my $n = 0; my $l; do { $n++ } while ($l = <$fh>); say $n;",
"open(my $fh, '<', 'zero.txt') or die; my $n = 0; my $l; do { $n++ } until (!defined($l = <$fh>)); say $n;",
"my $n = 0; my $l; do { $n++ } while ($l = <STDIN>); say $n;",
"open(my $fh, '<', 'in.txt') or die; my @s = sort(<$fh>); print @s;",
"open(my $fh, '<', 'in.txt') or die; print sort { $b cmp $a } <$fh>;",
"open(my $fh, '<', 'in.txt') or die; say scalar reverse <$fh>;",
"open(my $fh, '<', 'in.txt') or die; my $c = scalar <$fh>; print $c;",
"open(my $fh, '>', 'u.txt') or die; undef $fh; open(my $g, '<', 'u.txt') or die; say 'ok';",
"open(my $fh, '>', 'u.txt') or die; print $fh 'a'; undef $fh; open(my $g, '>', 'u.txt') or die; say 'ok';",
"open(my $fh, '<', 'in.txt') or die; my $l = <$fh>; chomp($l); say uc($l), ucfirst(\"\\U$l\\E-x\"), quotemeta('a.b');",
"open(my $fh, '<', 'in.txt') or die; my $l = <$fh>; substr($l, 0, 1, 'Z'); print $l;",
"open(my $fh, '<', 'in.txt') or die; my @l = <$fh>; $#l = 0; print @l;",
"open(my $fh, '>', 'o.txt') or die; printf $fh \"%05d|%s\\n\", 42, __LINE__; close($fh); open($fh, '<', 'o.txt') or die; print <$fh>;",
"open(my $fh, '<', 'in.txt') or die; for my $i (0 .. 2) { my $l = <$fh>; print $l } say 'end';",
"say int(-7 / 2), ' ', 7 & 3; print STDOUT 1 << 2, \"\\n\"; printf STDERR \"%x\\n\", 255;",
"my @n = map { $_ * 2 } <STDIN>; say scalar(@n);",
# ---- D245 to D247 beside handles
"sub f() { open(my $fh, '<', 'in.txt') or die; return sort <$fh>; }\nf(); say 'end';",
"sub f() { open(my $fh, '<', 'in.txt') or die; return reverse <$fh>; }\nf(); say 'end';",
"my $v = 1; my @l = ($v ? (<STDIN>) x 1 : 0); say scalar(@l);",
"my $v; sub f() { $v = undef; return 'k' } open(my $fh, '<', 'in.txt') or die; $v->{f()} = <$fh>; say 'x';",
# ---- (d) errno at run time: an underflow, perl's errno and $!
"my $v = 2; open(my $fh, '<', 'nope.txt'); my $x = $v ** -1080; say \"$!\";",
"my $w = -1000; open(my $fh, '<', 'nope.txt'); my $x = exp($w); say \"$!\";",
"my $w = -1000; open(my $fh, '<', 'nope.txt'); my $x = exp($w); my $e = $!; say $e;",
"my $w = -1000; my $x = exp($w); open(my $fh, '<', 'nope.txt'); say \"$!\";",
"my $w = -1000; my $x = exp($w); open(my $fh, '<', 'in.txt') or die; die \"x\\n\";",
"my $w = 1e-300; open(my $fh, '<', 'nope.txt'); my $x = $w * $w; say \"$!\";",
"my $w = 1e-300; open(my $fh, '<', 'nope.txt'); my $x = sqrt($w*1e-10); say \"$!\";",
"my $w = 1e-310; open(my $fh, '<', 'nope.txt'); my $x = log($w); say \"$!\";",
"my $w = 1e-310; open(my $fh, '<', 'nope.txt'); my $x = sin($w); say \"$!\";",
"my $w = 1e-310; my $x = log($w); die \"x\\n\";",
"my $w = 1e-310; my $x = sqrt($w); die \"x\\n\";",
"my $w = 1e-310; my $x = atan2($w, 1); die \"x\\n\";",
"my $w = 1e-310; my $x = sin($w) + cos($w); die \"x\\n\";",
"my $w = 1e-310; my $x = $w / 3; die \"x\\n\";",
"my $w = 700; my $x = exp($w); die \"x\\n\";",
"my $w = 1e-200; my $x = exp(log($w) * 2); die \"x\\n\";",
"my $w = -745; my $x = exp($w); die \"x\\n\";",
"my $w = '1e-310'; my $x = $w + 0; die \"x\\n\";",
"my $w = 4; my $x = int($w ** 0.5) + abs(-$w) + hex('1f'); die \"x\\n\";",
"my $w = 0.5; my $x = atan2(1e-320, $w); die \"x\\n\";",
# ---- (c) open on a field, D287 through a method
C + "class P { field $fh; method name { $fh = undef; 'in.txt' } method go { open($fh, '<', $self->name) or die; return 1 } }\nsay P->new->go;",
C + "class P { field $fh; method drop { $fh = undef; 's' } method go { open($fh, '>', 'o.txt') or die; print $fh $self->drop, \"t\\n\"; return 1 } }\nsay P->new->go;",
C + "class P { field $fh :param; method drop { $fh = undef; 's' } method go { print $fh $self->drop, \"t\\n\"; return 1 } }\nopen(my $o, '>', 'o.txt') or die; say P->new(fh => $o)->go;",
C + "class P { field $fh; method go { open($fh, '<', 'in.txt') or die; my @l = <$fh>; open($fh, '<', 'nonl.txt') or die; push @l, <$fh>; return scalar(@l) } }\nsay P->new->go;",
C + "class P { field %h; method go { open($h{x}, '<', 'in.txt') or die; 1 } }\nsay P->new->go;",
C + "class P { field $fh :reader; method go { open($fh, '<', 'in.txt') or die; my $l = <$fh>; return $l } }\nmy $p = P->new; print $p->go; my $h = $p->fh; print <$h>;",
C + "class P { field $fh; method go { for my $i (1..3) { open($fh, '>>', 'log.txt') or die; print $fh \"$i\\n\"; } 1 } }\nsay P->new->go;",
C + "class P { field @l; method go { open(my $fh, '<', 'in.txt') or die; for my $x (@l) { } @l = <$fh>; return scalar(@l) } }\nsay P->new->go;",
C + "class P { field @l = (1); method go { open(my $fh, '<', 'in.txt') or die; for my $x (@l) { push @l, <$fh>; } return 1 } }\nsay P->new->go;",
# ---- a call for nothing that gives back a line (T720: D245's genVoid and T521)
"sub plain() { return <STDIN> } plain(); my $l = <STDIN>; print $l;",
"my @a = (1); sub f() { return (@a, <STDIN>) } f(); my $l = <STDIN>; print $l;",
"sub f() { return (<STDIN>, sort <STDIN>) } f(); my $l = <STDIN>; print defined($l) ? $l : \"undef\\n\";",
"open(my $fh, '<', 'in.txt') or die; sub f($h) { return <$h> } f($fh); my $l = <$fh>; print $l;",
"open(my $fh, '<', 'in.txt') or die; sub f($h) { return (1, <$h>) } f($fh); my $l = <$fh>; print $l;",
"open(my $fh, '<', 'in.txt') or die; my $g = sub ($h) { <$h> }; $g->($fh); my $l = <$fh>; print $l;",
C + "class P { method r($h) { return <$h> } } open(my $fh, '<', 'in.txt') or die; P->new->r($fh); my $l = <$fh>; print $l;",
"sub f() { return <STDIN> } my @x = (f()); say scalar(@x);",
"sub f() { return <STDIN> } my $x = f(); print $x;",
]
STDIN = {'count': b'a\nb\n0'}

def main():
    tally = {}
    wrongs = []
    for k, p in enumerate(CASES):
        v, P, C_, src = both(p, stdin=b'one\ntwo\n0')
        tally[v] = tally.get(v, 0) + 1
        if v in ('WRONG', 'COMPILER'):
            wrongs.append((k, src, P, C_))
        if '-v' in sys.argv:
            print(f'### {k} {v}\n{p}\n  perl: {P[:3] if v != "refused" else P[:3]}\n  ours: {C_[:3] if v not in ("refused", "COMPILER") else C_[1].decode()[-200:]}')
    print(len(CASES), 'programs:', ', '.join(f'{n} {v}' for v, n in sorted(tally.items())))
    for k, src, P, C_ in wrongs:
        print('#####', k, src, '\n  perl:', P, '\n  ours:', C_)
    return 1 if wrongs else 0

if __name__ == '__main__':
    sys.exit(main())

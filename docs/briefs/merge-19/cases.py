#!/usr/bin/env python3
"""The merge of step 19 into main (2026-11-28): programs on the places
where step 19's matching meets what main had and the branch never saw
(17a's classes, 21's input and files, 16d, 22's operators, D245 to D247),
each run under perl and the compiler by step 21b's reader's `both.py`
(fresh directories with the same files, stdout, stderr, the exit status
and the files left compared, a collection at every allocation and poison
on, stdin `one=1\\ntwo=2\\n0`).

    python3 docs/briefs/merge-19/cases.py [-v]        # from the root
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'step21b-review', 'reader'))
from both import both

C = "use experimental 'class';\n"
CASES = [
# ---- the lexer: m, s, y, tr, q as keys, names of methods and fields
"my %h = (m => 1, s => 2, y => 3, tr => 4, q => 5); say $h{m} + $h{s} + $h{y} + $h{tr} + $h{q};",
"my %h; $h{m} = 1; $h{s} = 2; $h{y}++; say join(',', map { \"$_=$h{$_}\" } sort keys %h);",
C + "class P { method m { 'em' } method s($x) { \"s$x\" } method y { 'why' } method tr { 'tee' } }\nmy $p = P->new; say $p->m, $p->s(1), $p->y, $p->tr;",
C + "class P { field $m :param :reader; field $s :reader = 'x'; }\nmy $p = P->new(m => 'a'); say $p->m, $p->s;",
C + "class P { method m { 'em' } method go { $self->m =~ /e/ ? 'yes' : 'no' } }\nsay P->new->go;",
C + "class P { method m { 4 } }\nmy $p = P->new; say $p->m / 2;",
C + "class P { my method s { 's' } method go { $self->&s() } }\nsay P->new->go;",
C + "class P { method q { 'cue' } }\nsay P->new->q;",
"my $x = 6; my $y = 2; say $x / $y; say $x/$y; my $z = $x / $y / 3; say $z;",
"sub m2() { 4 } say m2() / 2;",
"my $t = time; say $t / 2 > 0 ? 'pos' : 'neg';",
"my @a = (1, 2); say scalar(@a) / 2;",
"my $s = 'a/b'; say $s =~ m{/} ? 'slash' : 'none';",
"my $s = 'x'; my $r = { m => 1 }; say $r->{m};",
# ---- =~ beside ~, !~ beside ! and ~, and the bit operators
"my $s = 'abc'; my $x = ~5 & 7; say $x; say $s =~ /b/ ? 1 : 0;",
"my $s = 'abc'; say $s !~ /z/ ? 'not' : 'is';",
"my $s = 'abc'; say !($s =~ /z/) ? 'not' : 'is';",
"my $s = 'abc'; my $n = ($s =~ /b/) | 2; say $n;",
"my $s = 'abc'; my $n = ($s =~ /b/) & 1; say $n;",
"my $s = 'abc'; say $s =~ /b/ & 1;",
"my $s = 'abc'; say 1 << $s =~ /b/;",
"my $s = 'abc'; say $s =~ /b/ << 1;",
"my $s = 'abc'; say ~$s =~ /b/;",
"my $s = 'abc'; say $s =~ /a/ ^ $s =~ /z/;",
"my $s = '0x1f'; my ($h) = $s =~ /^0x([0-9a-f]+)$/; say hex($h), ' ', oct('0x' . $h);",
"my $s = 'n=42'; my ($n) = $s =~ /(\\d+)/; say $n * 2, ' ', int($n / 5), ' ', abs(-$n), ' ', $n & 15;",
"my $s = 'abc'; my $x = $s =~ /b/; $x |= 2; say $x;",
"my $s = 'abc'; say sqrt($s =~ /b/ ? 16 : 9);",
# ---- isa beside =~
C + "class P {} my $o = P->new; say $o isa P ? 'P' : 'no';\nmy $s = 'P'; say $s =~ /^P$/ ? 1 : 0;",
C + "class P {} my $o = P->new; say(($o isa P) =~ /1/ ? 'one' : 'other');",
C + "class P {} my $o = P->new; say $o isa P =~ /1/;",
C + "class P {} my $s = 'x'; say $s =~ /x/ isa P;",
# ---- a match on an object, a reference, a handle
C + "class P {} my $o = P->new; say $o =~ /P/ ? 1 : 0;",
"my $r = [1]; say $r =~ /ARRAY/ ? 1 : 0;",
"open(my $fh, '<', 'in.txt') or die; say $fh =~ /GLOB/ ? 1 : 0;",
"my $f = sub { 1 }; say $f =~ /CODE/ ? 1 : 0;",
"my $u; say $u =~ /x/ ? 1 : 0;",
# ---- in a method, on a field, in ADJUST, in a field's default
C + "class P { field $name :param; method short { my ($f) = $name =~ /^(\\w)/; $f } }\nsay P->new(name => 'bob')->short;",
C + "class P { field @w; ADJUST { @w = 'a1 b22 c333' =~ /(\\d+)/g; } method n { scalar(@w) } method all { join('-', @w) } }\nmy $p = P->new; say $p->n, ' ', $p->all;",
C + "class P { field $s :param; field $ok = $s =~ /^\\d+$/ ? 1 : 0; method ok { $ok } }\nsay P->new(s => '12')->ok, P->new(s => 'x')->ok;",
C + "class P { field $s :param; method count { my @m = $s =~ /a/g; return scalar(@m) } }\nmy $p = P->new(s => 'banana'); say $p->count; say $p->count; say P->new(s => 'aa')->count;",
C + "class P { method words($t) { return $t =~ /(\\w+)/g } }\nmy @w = P->new->words('hi there you'); say scalar(@w), \" @w\";",
C + "class P { method words($t) { return $t =~ /(\\w+)/g } }\nmy $n = P->new->words('hi there you'); say $n;",
C + "class P { method pair($t) { my ($k, $v) = $t =~ /(\\w+)=(\\w+)/; return \"$v:$k\" } }\nsay P->new->pair('a=b');",
C + "class P { field $re_ok = 0; method test($s) { $re_ok++ if $s =~ /x/; return $re_ok } }\nmy $p = P->new; $p->test('x'); $p->test('y'); say $p->test('xx');",
# ---- /g per call site in closures and subs
"my $s = 'aaa'; my $f = sub { my @l = $s =~ /a/g; scalar(@l) }; say $f->(), $f->(), $f->();",
"sub c($t) { my @l = $t =~ /(.)/g; return scalar(@l) } say c('abc'), c('ab'), c('abcd');",
"my @subs = map { my $c = $_; sub ($t) { my @m = $t =~ /$c/; scalar(@m) } } ('a');",
"my $s = 'aaa'; sub f() { return $s =~ /a/g } f(); my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'aaa'; sub f() { return ($s =~ /(a)(a)/) } f(); my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'abab'; sub f() { my @x = $s =~ /a/g; return @x } f(); say scalar(my @y = f());",
"my $s = 'abc'; sub f() { $s =~ /b/ } f(); say f() ? 'y' : 'n';",
"my $s = 'abab'; sub f() { $s =~ /(a)(b)/ } f(); my @l = f(); say scalar(@l);",
# ---- with 21's input and files
"my $n = 0; while (my $l = <STDIN>) { $n++ if $l =~ /=/; } say $n;",
"my %kv; while (my $l = <STDIN>) { chomp($l); my ($k, $v) = $l =~ /^(\\w+)=(\\d+)$/; next unless defined $k; $kv{$k} = $v; } say join(',', map { \"$_:$kv{$_}\" } sort keys %kv);",
"my @hits = grep { $_ =~ /o/ } <STDIN>; print @hits;",
"open(my $fh, '<', 'in.txt') or die \"no\\n\"; my @l = grep { $_ =~ /^[ab]/ } <$fh>; print scalar(@l), \"\\n\";",
"open(my $fh, '<', 'in.txt') or die; while (my $l = <$fh>) { print \"[$1]\\n\" if 0; my ($c) = $l =~ /^(\\w)/; say uc($c); }",
"open(my $o, '>', 'out.txt') or die; for my $w ('ab', 'cd', 'ae') { print $o \"$w\\n\" if $w =~ /a/; } close($o); open(my $i, '<', 'out.txt') or die; print <$i>;",
"say scalar(@ARGV) =~ /^0$/ ? 'none' : 'some';",
"say $ENV{PATH} =~ m{/usr/bin} ? 'usr' : 'no';",
"my $l = <STDIN>; exit($l =~ /one/ ? 3 : 4);",
"my $l = <STDIN>; $l =~ /one/ or die \"no one\\n\"; say 'yes';",
"my $l = <STDIN>; $l =~ /zzz/ or die \"no zzz\\n\"; say 'yes';",
"my $l = <STDIN>; printf STDERR \"%s\\n\", $l =~ /one/ ? 'e' : 'n'; printf STDOUT \"%d\\n\", $l =~ /one/;",
"open(my $fh, '<', 'nope.txt') or say \"$!\" =~ /No such/ ? 'missing' : 'other';",
"open(my $fh, '<', 'nope.txt'); my $e = \"$!\"; say $e =~ /such/ ? 1 : 0;",
"open(my $fh, '<', 'in.txt') or die; my $l = <$fh>; die \"bad\" unless $l =~ /zz/;",
"my $n = 0; my $l; do { $n++ } while (($l = <STDIN>) && $l =~ /=/); say $n;",
# ---- 16d beside a match: escapes, case, sort, do-while, undef, scalar reverse
"my $s = 'A.B'; say $s =~ /\\Q.\\E/ ? 1 : 0;",
"my $s = 'AB'; say $s =~ /\\Ua/ ? 1 : 0;",
"my $s = 'Hello'; say ucfirst(lc($s)) =~ /^H/ ? 1 : 0; say \"\\U$s\" =~ /HELLO/ ? 1 : 0;",
"my $s = 'a.b'; my $q = quotemeta($s); say $q =~ /\\\\/ ? 'escaped' : 'plain';",
"my @l = sort { ($a =~ /(\\d+)/)[0] <=> ($b =~ /(\\d+)/)[0] } ('x10', 'x9', 'x100'); say \"@l\";",
"my @l = sort(grep { $_ =~ /a/ } ('ba', 'ab', 'cc')); say \"@l\";",
"my $s = 'abc'; my $n = 0; do { $n++ } while ($n < 3 && $s =~ /b/); say $n;",
"my $s = 'abc'; undef $s; say defined($s) ? 1 : 0;",
"my $s = 'abc'; say scalar reverse($s) =~ /^c/ ? 1 : 0;",
"my $s = 'hello'; substr($s, 0, 1, 'J'); say $s =~ /^J/ ? 1 : 0;",
"my @a = ('a1', 'b2'); $#a = 0; say scalar(@a), ($a[0] =~ /1/ ? 'y' : 'n');",
"say __LINE__ =~ /^\\d+$/ ? 'line' : 'no';",
# ---- D245 to D247 beside a match
"my $s = 'aXbXc'; sub f() { return reverse($s =~ /(\\w)/g) } f(); say 'end';",
"my $s = 'abc'; my $v = 1; my @l = ($v ? ($s =~ /(b)/) x 1 : 0); say scalar(@l);",
"my $v; sub f() { $v = undef; return 'k' } $v->{f()} = 'x' =~ /x/; say 'ok';",
"my $s = 'abc'; sub f() { return sort($s =~ /(.)/g) } f(); say 'end';",
# ---- a call for nothing that gives back a match under /g (T721)
"my $s = 'aaa'; $s =~ /a/g or die; my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'aaa'; my $f = sub { $s =~ /a/g }; $f->(); my @l = $s =~ /a/g; say scalar(@l);",
C + "class P { field $s = 'aaa'; method m { $s =~ /a/g } method n { my @l = $s =~ /a/g; scalar(@l) } } my $p = P->new; $p->m; say $p->n;",
"my $s = 'aaa'; sub f() { return ($s =~ /a/g, 1) } f(); my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'aaa'; sub f($c) { return $c ? ($s =~ /a/g) : () } f(1); my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'aaa'; sub f() { my @x = $s =~ /a/g; return @x } f(); my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'aaa'; my @m = map { $s =~ /a/g } (1); my @l = $s =~ /a/g; say scalar(@l), scalar(@m);",
"my $s = 'aaa'; sub f() { return $s =~ /a/g } my @r = (f()); my @l = $s =~ /a/g; say scalar(@l), scalar(@r);",
"my $s = 'aaa'; sub f() { return $s =~ /a/g } sub g() { f(); return 1 } g(); my @l = $s =~ /a/g; say scalar(@l);",
"my $s = 'aaa'; sub f() { return $s =~ /a/g } sub g() { return f() } g(); my @l = $s =~ /a/g; say scalar(@l);",
]

def main():
    tally = {}
    bad = []
    for k, p in enumerate(CASES):
        v, P, C_, src = both(p, stdin=b'one=1\ntwo=2\n0')
        tally[v] = tally.get(v, 0) + 1
        if v in ('WRONG', 'COMPILER'):
            bad.append((k, src, P, C_))
        if '-v' in sys.argv:
            print(f'### {k} {v}\n{p}\n  perl: {P[:3]}\n  ours: {C_[:3] if v not in ("refused", "COMPILER") else C_[1].decode()[-220:]}')
    print(len(CASES), 'programs:', ', '.join(f'{n} {v}' for v, n in sorted(tally.items())))
    for k, src, P, C_ in bad:
        print('#####', k, src, '\n  perl:', P, '\n  ours:', C_)
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())

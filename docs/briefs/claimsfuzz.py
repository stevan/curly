# The fuzzer's statements about perl (docs/briefs/fuzz/), as claims.py's
# rows: the WRONGs it found, T600 on. claims.py reads it.
#
#     python3 docs/briefs/claims.py T600 T601
def c(id, where, code, **said):
    return (id, where, code, said)

FUZZ = [
    # ---- T600: a range given back to a call for nothing is a flip-flop
    c('T600', 'TRAPS; D245', 'sub a() { say "a"; 0 } sub b() { say "b"; 3 } sub f() { return (a() .. b()); } f(); say "end";', out='a\nend\n'),
    c('T600-list', 'TRAPS; D245', 'sub a() { say "a"; 0 } sub b() { say "b"; 3 } sub f() { return (a() .. b()); } my @l = f(); say scalar(@l);', out='a\nb\n4\n'),
    c('T600-constant', 'TRAPS; D245', 'my $n = 2; sub f() { return (0 .. $n); } f(); say "end";', out='end\n', err=r'Use of uninitialized value \$\. in range \(or flip\)'),
    c('T600-last', 'TRAPS; D245', 'my $n = 2; sub f() { (1 .. $n) } f(); say "end";', out='end\n', err=r'in range \(or flip\)'),
    c('T600-anon', 'TRAPS; D245', 'my $n = 2; my $f = sub { return (1 .. $n) }; $f->(); say "end";', out='end\n', err=r'in range \(or flip\)'),
    c('T600-repeat', 'TRAPS; D245', 'sub f() { return (sort { $a <=> $b } (2, 1)) x 2; } f(); say "end";', out='end\n', err=r'Use of uninitialized value in repeat \(x\)'),
    c('T600-reverse', 'TRAPS; D245', 'my @a = (1, undef); sub f() { return reverse(@a); } f(); say "end";', out='end\n', err='Use of uninitialized value'),
    c('T600-reverse-list', 'TRAPS; D245', 'my @a = (1, 2); sub f() { return reverse(@a); } my @b = f(); say "@b";', out='2 1\n'),
    # ---- T602: an index that frees the container it indexes
    c('T602', 'TRAPS; D246', 'my $v; sub f() { $v = undef; return "k" } $v->{f()} = 5; say "end";', exit=255, err='Modification of a read-only value attempted'),
    c('T602-read', 'TRAPS; D246', 'my $v = [1, 2]; sub f() { $v = [7, 8]; return 0 } say $v->[f()];', out='\n', err='Use of uninitialized value in say'),
    c('T602-direct', 'TRAPS; D246', 'my $v = [1, 2]; say $v->[($v = [7, 8]) ? 0 : 1];', out='\n', err='Use of uninitialized value in say'),
    c('T602-element', 'TRAPS; D246', 'my @a = ([1]); sub f() { @a = ([5]); return 0 } say $a[0][f()];', out='\n', err='Use of uninitialized value in say'),
    c('T602-held', 'TRAPS; D246', 'my %h; my $r = \\%h; sub f() { $r = {}; return "k" } $r->{f()} = 1; say join(",", keys %h);', out='k\n'),
    c('T602-second-hop', 'TRAPS; D246', 'my $r = [[1]]; sub f() { $r->[0] = [5]; return 0 } say $r->[0][f()];', out='\n', err='Use of uninitialized value in say'),
    c('T602-named', 'TRAPS; D246', 'my @a = (1, 2); sub f() { @a = (5, 6); return 0 } say $a[f()];', out='5\n'),
    # ---- T603: perl 5.42 loses its place after a list repeated by 1
    c('T603', 'TRAPS; D247', 'my $v = 1; my @l = ($v ? (7) x 1 : 0); say scalar(@l), " @l";', out='70 \n'),
    c('T603-and', 'TRAPS; D247', 'my $v = 1; my @l = ($v && (7) x 1); say scalar(@l), " @l";', out='70 \n'),
    c('T603-or', 'TRAPS; D247', 'my $z = 0; my @l = ($z || (7, 8) x 1); say scalar(@l), " @l";', out='780 \n'),
    c('T603-folded', 'TRAPS; D247', 'my $v = 1; my @l = ($v ? (7) x (2 - 1) : 0); say scalar(@l), " @l";', out='70 \n'),
    c('T603-two', 'TRAPS; D247', 'my $v = 1; my @l = ($v ? (7) x 2 : 0); say scalar(@l), " @l";', out='2 7 7\n'),
    c('T603-float', 'TRAPS; D247', 'my $v = 1; my @l = ($v ? (7) x 1.0 : 0); say scalar(@l), " @l";', out='1 7\n'),
    c('T603-string', 'TRAPS; D247', 'my $v = 1; my @l = ($v ? (7) x "1" : 0); say scalar(@l), " @l";', out='1 7\n'),
    c('T603-alone', 'TRAPS; D247', 'my @l = ((7) x 1); say scalar(@l), " @l";', out='1 7\n'),
    # ---- T780: [ ] and { } read their items late, as a list does
    c('T780', 'TRAPS; D320', 'my $x = 3; my $r = [($x //= 1), ($x = 5)]; say "@{$r}";', out='5 5\n'),
    c('T780-hash', 'TRAPS; D320', 'my $x = 3; my $r = {a => $x, b => ($x = 5)}; say $r->{a};', out='5\n'),
    c('T780-call', 'TRAPS; D320', 'my $y = 2; sub f() { $y = 7; return 1 } my $s = [$y, f()]; say $s->[0];', out='7\n'),
    c('T780-early', 'TRAPS; D320', 'my $x = 3; my $r = [$x + 0, ($x = 5)]; say "@{$r}";', out='3 5\n'),
    # ---- T781: an empty method with no signature gives back the object
    c('T781', 'TRAPS; D321', 'use experimental "class"; class A { method add { } } my $o = A->new; my @l = $o->add; say scalar(@l), " ", ref($l[0]);', out='1 A\n'),
    c('T781-scalar', 'TRAPS; D321', 'use experimental "class"; class A { method add { } } my $s = A->new->add; say defined($s) ? "def" : "undef";', out='undef\n'),
    c('T781-signature', 'TRAPS; D321', 'use experimental "class"; class A { method add() { } } my @l = A->new->add; say scalar(@l);', out='0\n'),
    # ---- T601: a sort given back to a call for nothing is skipped
    c('T601', 'TRAPS; D245', 'sub f() { return sort { say "cmp"; $a <=> $b } (2, 1); } f(); say "end";', out='end\n'),
    c('T601-list-worked-out', 'TRAPS; D245', 'sub p($x) { say "p$x"; $x } sub f() { return sort { say "cmp"; $a <=> $b } (p(2), p(1)); } f(); say "end";', out='p2\np1\nend\n'),
    c('T601-last', 'TRAPS; D245', 'sub f() { sort { say "cmp"; $a <=> $b } (2, 1) } f(); say "end";', out='end\n'),
    c('T601-branch', 'TRAPS; D245', 'sub f() { return 1 ? (sort { say "cmp"; $a <=> $b } (2, 1)) : 0; } f(); say "end";', out='end\n'),
    c('T601-right', 'TRAPS; D245', 'sub f($c) { return $c || sort { say "cmp"; $a <=> $b } (2, 1); } f(0); say "end";', out='end\n'),
    c('T601-item', 'TRAPS; D245', 'sub f() { return (1, sort { say "cmp"; $a <=> $b } (2, 1)); } f(); say "end";', out='end\n'),
    c('T601-plus', 'TRAPS; D245', 'sub f() { return +(sort { say "cmp"; $a <=> $b } (2, 1)); } f(); say "end";', out='end\n'),
    c('T601-for', 'TRAPS; D245', 'sub f() { return sort { say "cmp"; $a <=> $b } (2, 1); } f() for 1 .. 2; say "end";', out='end\n'),
    c('T601-list', 'TRAPS; D245', 'sub f() { return sort { say "cmp"; $a <=> $b } (2, 1); } my @x = f(); say "@x";', out='cmp\n1 2\n'),
    c('T601-inside', 'TRAPS; D245', 'sub f() { return join(",", sort { say "cmp"; $a <=> $b } (2, 1)); } f(); say "end";', out='cmp\nend\n'),
    c('T601-call', 'TRAPS; D245', 'sub g() { return sort { say "c"; $a <=> $b } (2, 1) } sub f() { return (g(), 1) } f(); say "end";', out='end\n'),
    c('T601-call-range', 'TRAPS; D245', 'sub g() { return (1 .. 2) } sub f() { return (g(), 1) } f(); say "end";', out='end\n', err=r'in range \(or flip\)'),
    c('T601-map', 'TRAPS; D245', 'sub f() { return map { say "m"; 1 } (2, 1); } f(); say "end";', out='m\nm\nend\n'),
    # ---- T782 to T784: a match or a readline is a list among a call's
    # arguments and as a slice's one index (the review of 2026-11-29, D322)
    c('T782', 'TRAPS; D322', 'sub f($p, $q, @r) { return "$p $q @r" } my $x = 1; say f($x, ($x = 5), "ab" =~ /(a)(b)/);', out='5 5 a b\n'),
    c('T782-sub', 'TRAPS; D322', 'my $x = 1; sub g() { $x = 7; 0 } sub f($p, $q, @r) { return "$p $q @r" } say f($x, g(), "ab" =~ /(a)(b)/);', out='7 0 a b\n'),
    c('T782-method', 'TRAPS; D322', 'use experimental "class"; class C { method m($p, $q, @r) { return "$p $q @r" } } my $o = C->new; my $x = 1; say $o->m($x, ($x = 5), "ab" =~ /(a)(b)/);', out='5 5 a b\n'),
    c('T782-ref', 'TRAPS; D322', 'my $f = sub ($p, $q, @r) { return "$p $q @r" }; my $x = 1; say $f->($x, ($x = 5), "ab" =~ /(a)(b)/);', out='5 5 a b\n'),
    c('T782-readline', 'TRAPS; D322', 'sub f($p, $q, @r) { return "$p $q @r" } my $x = 1; say f($x, ($x = 5), <STDIN>);', stdin=b'a', out='5 5 a\n'),
    c('T782-places', 'TRAPS; D322', 'sub f($p, $q) { return "$p $q" } my $x = 1; say f($x, ($x = 5));', out='5 5\n'),
    c('T783', 'TRAPS; D322', 'my $v = (5,6,7)["2 0" =~ /(\\d)/g]; say $v;', out='5\n'),
    c('T784', 'TRAPS; D322', 'my $v = (5,6)[<STDIN>]; say "[$v]";', stdin=b'1\n0\n', out='[5]\n'),
    # ---- T791: .= of a long string, found by the benchmarks (D325); the
    # claim is what perl prints, and the trap is how long the language took
    c('T791', 'TRAPS; D325', 'my $s = ""; $s .= "x$_," for 1 .. 1_000_000; say length $s;', out='7888896\n'),
    # ---- T792: shift of a long queue (D327)
    c('T792', 'TRAPS; D327', 'my @q = (1 .. 1_000_000); my $s = 0; while (@q) { $s += shift @q } say $s;', out='500000500000\n'),
]

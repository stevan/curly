# A generator: expressions over an object's fields, the file's variables and a method's own, in
# which one part reads and another changes, through every way a class has of changing (D172).
#   SEEDS=LO-HI N=per-seed python3 drive.py gen9.py
import os, random
READ = ['$x', '$x', '$g', '$a[0]', '$a[-1]', '$a[1]', '$h{k}', '"$x"', '"@a"', '"$a[0]$h{k}"', 'scalar(@a)', '$#a', '$l', '$self->x', '$o2->x', '$ga[0]', '$r->[0]', '$sr->$*', 'join(",", @a)', 'join(",", map { "$_$h{$_}" } sort keys %h)', '$self->first', '$self->cnt', '"$r->[0]"', '"$r->@*"', '${ $sr }', '@a[0, 1]', '@h{"k", "j"}', '(@a)[0]', '$self->me->x', 'lc($x)', '($x)', '+$x', '$la[0]', '"@la"', '$self->a', '($self->a)[0]', '$lh{k}']
CHG = ['$self->bump', '$self->bump()', '$self->set_x("W")->x', '$c->()', 'main::gbump()', '($x = "A")', '($x .= "B")', '(push @a, "p")', 'shift(@a)', 'pop(@a)', '($a[0] = "E")', '(delete $h{k})', '($h{k} = "H")', 'P->new(o => $self)->x', '__CLASS__->new(o => $self)->x', '($l = "L")', '$o2->bump', 'splice(@a, 0, 1)', '($r->[0] = "R")', '($sr->$* = "S")', '$self->&priv', '$self->&priv()', '$self->SUPER::bump', '$self->me->bump', 'main::obump($self)', 'main::obump($o2)', '$self->clo->()', '$self->set_x($x . "w")->x', '($g = "G")', '($la[0] = "M")', '(push @la, "q")', '($lh{k} = "N")', '$lc->()', '$self->rx->$*', '(${ $self->rx } = "X")', '(push $self->ra->@*, "y")', '$self->unsh', '$self->clear', '(@a ? shift(@a) : "z")', '($x ? ($x = "T") : "t")']
def atom(rnd, d):
    if d <= 0 or rnd.random() < 0.45: return rnd.choice(READ if rnd.random() < 0.6 else CHG)
    return comb(rnd, d - 1)
def comb(rnd, d):
    A = atom(rnd, d); B = atom(rnd, d); C = atom(rnd, d)
    return rnd.choice([f'{A} . {B}', f'{A} . "-" . {B}', f'{A} . {B} . {C}', f'[{A}, {B}]->[0]', f'[{A}, {B}]->[1]', f'{{ k1 => {A}, k2 => {B} }}->{{k1}}', f'({A}, {B})[0]', f'({A}, {B}, {C})[1]', f'join("|", {A}, {B})', f'join("|", {A}, {B}, {C})', f'main::two({A}, {B})', f'$self->two({A}, {B})', f'sprintf("%s|%s", {A}, {B})', f'({A} eq {B} ? "e" : "n")', f'({A} // "u") . {B}', f'({A} ? {B} : {C})', f'lc({A}) . {B}', f'({A} || {B})', f'({A} && {B})', f'$h{{{A}}} // {B}', f'[{A}]->[0] . {B}', f'"<" . {A} . ">" . {B}', f'({A}) x 2, {B}', f'substr({A} . "zz", 0, 2) . {B}', f'join({A}, {B}, "p")', f'scalar(reverse({A} . {B}))', f'$self->set_x({A})->two($x, {B})', f'P->new(x => {A}, o => undef)->two({B}, $x)', f'$o2->two({A}, {B})', f'[{A}, [{B}, {C}]]->[1][0]', f'{{ {A} => {B} }}->{{{C}}} // "u"', f'main::two({A}, {B}, {C})', f'main::three([{A}, {B}], {C})', f'(sort({A}, {B}))[0]', f'(map {{ $_ . "m" }} {A}, {B})[0]', f'(grep {{ 1 }} {A}, {B})[0]', f'(reverse({A}, {B}))[0]', f'({A} =~ /(.)/)[0] . {B}', f'({A} . {B} =~ /x/ ? "y" : "n")', f'uc({A}) . lc({B})', f'length({A}) . {B}'])
def stmt(rnd):
    E = comb(rnd, 2)
    return rnd.choice([f'return {E};', f'my @t = ({E}); return "@t";', f'my $t = {E}; return $t;', f'$l = {E}; return $l;', f'$x = {E}; return $x;', f'$a[1] = {E}; return "@a";', f'$h{{j}} = {E}; return $h{{j}};', f'push @a, {E}; return "@a";', f'my %t = (p => {E}); return join(",", map {{ "$_$t{{$_}}" }} sort keys %t);', f'print {E}, "\\n"; return "p";', f'for my $v ({E}) {{ print $v, ";"; }} return "f";', f'$x .= {E}; return $x;', f'$a[0] .= {E}; return "@a";', f'$l .= {E}; return $l;', f'$h{{{comb(rnd, 1)}}} = {comb(rnd, 1)}; return "s";', f'$a[length({comb(rnd, 1)}) % 3] = {comb(rnd, 1)}; return "s";', f'my ($p, $q) = ({E}, "z"); return "$p$q";', f'($x, $l) = ({comb(rnd, 1)}, {comb(rnd, 1)}); return "$x$l";', f'return ({E}, {comb(rnd, 1)});', f'die {E}, "\\n";', f'my $t = [{E}]; return "$t->@*";', f'my $t = {{ p => {E} }}; return $t->{{p}};', f'return $self->two({E}, $x);', f'if ({E}) {{ return $x . $l; }} return "else";', f'return join ",", map {{ $_ . $x }} {E};', f'@a = ({E}, @a); return "@a";', f'%h = (%h, n => {E}); return $h{{n}};', f'@la = ({E}, @la); return "@la";'])
PROG = '''my $g = 'g'; my @ga = ('ga', 'gb'); sub gbump() { $g .= '!'; unshift @ga, 'gu'; return 'gb' } sub obump($o) { return $o->bump } sub two($p, $q, @r) { return "<$p|$q>" } sub three($r, $s) { return "$r->@*/$s" }
class P0 { method bump { $self->bump2 } }
class P :isa(P0) { field $x :param :reader :writer = 'x'; field @a :reader = ('a', 'b', 'c'); field %h = (k => 'v', j => 'w'); field $o :param = 0; field $c; field $r = \\@a; field $sr = \\$x; field $o2;
 ADJUST { $c = sub { $x .= '?'; push @a, 'cl'; $h{k} = 'C'; return 'c' }; if (!defined($o)) { } elsif ($o) { $o->bump2 } else { $o2 = P->new(o => undef, x => 'o2') } }
 method bump2 { $x .= '!'; push @a, 'bp'; $h{k} = 'K'; return 'b' } method me { $self } method two($p, $q, @r) { return "{$p|$q}" } method first { $a[0] } method cnt { scalar(@a) }
 method st { join(' ', $x, "@a", map { "$_$h{$_}" } sort keys %h) } method clo { return sub { $x .= '~'; shift @a; return 'f' } } method rx { \\$x } method ra { \\@a } method unsh { unshift @a, 'u'; 'un' } method clear { @a = (); %h = (); 'cl' }
 my method priv { $x .= '^'; $h{z} = 'Z'; pop @a; return 'pv' }
 method run { my $l = 'l'; my @la = ('la', 'lb'); my %lh = (k => 'lv'); my $lc = sub { $l .= '+'; push @la, 'lc'; $lh{k} = 'LC'; $x .= '+'; return 'lcl' }; BODY }
 method o2st { defined($o2) ? $o2->st : '' } }
my $o = P->new; my @r; try { @r = $o->run; } catch ($e) { @r = ('died', $e); } say join('|', map { $_ // 'undef' } @r); say $o->st; say $o->o2st; say "$g @ga";'''
lo, hi = [int(v) for v in os.environ.get('SEEDS', '0-0').split('-')]
CASES = []
for seed in range(lo, hi + 1):
    rnd = random.Random(seed)
    for i in range(int(os.environ.get('N', '100'))):
        CASES.append(PROG.replace('BODY', stmt(rnd)))

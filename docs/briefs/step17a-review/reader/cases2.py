# isa beside every operator; a method call before every operator; class names and arrows.
H = "class A { field $x :param :reader = 3; method m { 2 } method l { (4, 5) } method s { 'abc' } method me { $self } }\nclass B :isa(A) { }\nmy $o = B->new; my $p = A->new(x => 0); my $u; my $n = 1; my @l = (1, 2); my %h = (a => 1);\n"
BIN = ['+', '-', '*', '/', '%', '**', '.', 'x', '<<', '>>', '&', '|', '^', '<', '>', '<=', '>=', '==', '!=', '<=>', 'eq', 'ne', 'lt', 'gt', 'le', 'ge', 'cmp', '&&', '||', '//', 'and', 'or', 'xor', '=~', '!~', '..', 'isa', '?', ',', '=>', '=', '+=', '.=', '||=', '->']
UN = ['!', '-', '+', '~', 'not', 'defined', 'ref', 'blessed', 'reftype', 'length', 'int', 'abs', 'lc', 'uc', 'scalar', 'exists', '\\', 'ord', 'hex', 'sqrt', 'return', 'my $z =', 'say', 'print', 'die', 'warn', 'chr', 'quotemeta']
CASES = []
for op in BIN:
    for l, r in [('$o isa A', '1'), ('1', '$o isa A'), ('$o isa A', '$n'), ('$n', '$u isa B'), ('$o isa A', '$p isa B'), ('$o isa A', 'A'), ('$o', 'A isa A')]:
        if op == '?': e = f'{l} ? {r} : 7'
        else: e = f'{l} {op} {r}'
        CASES.append(H + f'my $r = ({e}); say defined($r) ? "[$r]" : "u";')
        CASES.append(H + f'say "<", {e}, ">";')
    CASES.append(H + f'if ($o isa A {op} 1) {{ say "t" }} else {{ say "f" }}')
    CASES.append(H + f'say "t" if $n {op} $p isa B;')
for u in UN:
    for t in ['$o isa A', '$u isa A', '$p isa B', '($o) isa A', '$o isa A;', '$o->me isa A', '$o->x isa A', '@l isa A', '$l[0] isa A', 'A->new isa A', '$o isa A::']:
        t2 = t.rstrip(';')
        CASES.append(H + f'my $r = ({u} {t2}); say defined($r) ? "[$r]" : "u";')
        if t.endswith(';'): CASES.append(H + f'{u} {t} say "end";')
for t in ['$o isa A isa A', '$o isa "A"', "$o isa 'A'", '$o isa $n', '$o isa A::B', '$o isa B::', '$o isa main::A', '$o isa ::A', '$o isa a', '$o isa UNIVERSAL', '$o isa Object', '$o isa (A)', '$o isa A()', '$o isa A->new', '$o isa __CLASS__', '$o isa ref($p)', '$o isa B ? "y" : "n"', '$o isaA', '$o isa\nA', '$o isa # c\n A', 'isa $o', '$o isa', '"B" isa A', 'B isa A', 'B->new isa A', '[] isa A', '{} isa A', 'sub { 1 } isa A', '\\$o isa A', '$o->isa("A")', 'A->isa("A")', '$o isa A || 0', '!($o isa A)', 'not $o isa A', '$o isa A and 1', '1 + ($o isa A)', '$o isa A ? $p isa A ? 1 : 2 : 3', '$o isa A == $p isa A', '$o isa A eq $p isa B', '$o isa A <=> $p isa B', '$o isa A != 1', '$o isa A x 2', '$o isa A . "s"', '$o isa A, 2', '$o isa A => 2', '(1, $o isa A)[1]', '$h{$o isa A}', '$l[$o isa A]', '$o isa A .. 2', '$o isa A =~ /1/', '$o =~ /x/ isa A', '$o isa A  ->new', '$o isa A if 1', 'my $z = $o isa A', '$u = $o isa A', '$n += $o isa A', '$o isa A ? 1 : 0 isa B', '-1 isa A', '$o isa A < 1 isa A', '$n == $o isa A', '$n < ($o isa A)', '$o isa A::B::C', "$o isa A'B", '$o isa q(A)', '$o isa Carp', '$o isa main', '$o isa STDIN', '$o isa A{', '$o isa A[0]', '$o isa B && $o isa A && !($p isa B)']:
    CASES.append(H + f'say "<", ({t}), ">";')
    CASES.append(H + f'my $r = {t}; say defined($r) ? "[$r]" : "u";')
# a method call with no brackets before every operator, blank or none
for op in BIN + ['/ 2 + 4 /', '/2', '? 1 : 2', '[0]', '{a}', '(1)', ' (1)', '<3', '%3', '%h', '&1', '*2', '-1', ' -1', '- 1', '<$n', 'x2', 'x 2', 'x=2', '++', '--', '->[0]', '->()', '->@*', '=1', '!', '@l', '$n', '"s"', 'm', 'if 1', 'for 1', 'unless 0', '// 1', '//1', '~~ 1', '<=> 1', '!~ /3/', '=~ /3/', '=~ m{3}', '<< 1', '<<"E"', '<<E', '.5', '. 5', '.. 5', '... 5', '::x', "'x", '->x', '->m', '->me->x', '->me->me->m', '->l', '->s']:
    for m in ['x', 'm', 's', 'me']:
        for sp in ['', ' ']:
            if op in BIN and op not in ('?', '->', '=', '+=', '.=', '||=') : e = f'$o->{m}{sp}{op} 2'
            elif op == '?': continue
            else: e = f'$o->{m}{sp}{op}'
            if '<<"E"' in op or '<<E' in op: CASES.append(H + f'say {e};\nE\n')
            else: CASES.append(H + f'say {e};')
for cn in ['A::', "'A'", '"A"', 'A ', ' A', 'main::A', '::A', 'A::->', '$n', '$o', 'ref($o)', '__CLASS__', '(A)', 'B', 'C', 'a', 'A::B', 'q(A)', '__PACKAGE__', 'main', 'A()', 'A::()', '+A', 'A . ""', 'Object', 'Class', 'Role', 'UNIVERSAL', 'STDIN', 'CORE']:
    for tail in ['->new', '->new()', '->new ()', '-> new', '->\nnew', '->new->x', '->new(x => 1)->x', '->new(x => 1) ->x', '->new(x => 1)-> x', '->new x => 1', '->x', '->m', '->can("x")', '->isa("A")', '->DOES("A")', '->VERSION', '::new()', '::m()', '->SUPER::new', '->new::', '->A::new', '->B::new']:
        CASES.append(H + f'my $q = {cn}{tail}; say ref($q) || $q;')
for t in ['new A', 'new A()', 'new A(x => 1)', 'new B x => 1', 'm $o', 'x $o', 'A->new->$n', '$o->$n', '$o->$n()', 'my $c = "x"; say $o->$c', '$o->"x"', '$o->{x}', '$o->[0]', '$o->()', '$o->@*', '$o->%*', '$o->$*', '$$o', '@$o', '%$o', '$o->x()', '$o->x( )', '$o->x(1)', '$o->m(1, 2)', '$o->m(@l)', '$o->l', 'scalar($o->l)', 'my ($f) = $o->l; say $f', 'my $f = $o->l; say $f', 'my @f = $o->l; say "@f"', '($o->l)[1]', '$o->l->[1]', '[$o->l]->[1]', 'scalar(() = $o->l)', '$o -> x', '$o\n->x', '$o->\nx', '$o -> x ()', '$o->x->y', '$o->nope', '$u->x', '$n->x', '"A"->x', '[]->x', '{}->x', 'sub { 1 }->x', '(\\$n)->x', '$l[0]->x', '$h{a}->x', '$o->me()->me()->x()', '$o->A::x', '$o->B::x', '$o->SUPER::x', '$o->main::x', '$o->::x', '$o->x::', '$o->can("x")', '$o->can("x")->($o)', '$o->DOES("A")', '$o->VERSION', '$o->DESTROY', '$o->import', '$o->new', '$o->new(x => 1)', 'ref($o)->new', '$o->&x', '$o->&m()', '$o->& m', 'A::x($o)', 'A::m($o)', 'B::m($o)', '&A::m($o)', '&{"A::m"}($o)', 'A->can("m")->($o)', '\\&A::m', 'defined &A::m', 'exists &A::m', 'A::->m', 'A->m', '$o->x = 5', '$o->x++', '$o->x += 1', '($o->x) = 5', 'my $z = \\$o->x; say $$z', '\\($o->x)', 'local $o->x', '$o->x . $o->m . $o->s', '$o->x + $o->m * $o->x ** $o->m', '$o->x ? $o->m : $o->s', '$o->x && $o->m || $o->s', '"@{[ $o->x ]}"', '"${\\ $o->x }"', '"$o->x"', '"@{[ $n ]}"', '"$n->x"', '"A->new"', 'ref($o), ref($p), ref($u), ref($n)', 'ref $o', 'ref $o eq "B"', 'ref($o) eq "B"', 'blessed($o), reftype($o)', 'blessed $o', 'reftype $o', 'blessed($n) // "u"', 'reftype([]), reftype({}), reftype(\\$n), reftype(sub { 1 }), reftype($n) // "u"', 'blessed([]) // "u"', 'builtin::blessed($o)', 'builtin::reftype($o)', 'Scalar::Util::blessed($o)']:
    CASES.append(H + (t if 'say' in t else f'say {t}') + ';')

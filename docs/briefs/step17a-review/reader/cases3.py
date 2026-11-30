# Fields as containers, and the order things are read in beside what a method changes (D172, D175).
CASES = []
def add(*a): CASES.extend(a)
# 1. order templates, in a method on fields, with every kind of "changer"
CH = {
 'meth': ('method bump { $x = $x . "!"; push @a, 9; $h{k} = "K"; return "b" }', '$self->bump'),
 'methp': ('method bump() { $x = $x . "!"; push @a, 9; $h{k} = "K"; "b" }', '$self->bump()'),
 'priv': ('my method bump { $x = $x . "!"; push @a, 9; $h{k} = "K"; return "b" }', '$self->&bump'),
 'privp': ('my method bump { $x = $x . "!"; push @a, 9; $h{k} = "K"; return "b" }', '$self->&bump()'),
 'writer': ('', '$self->set_x("W")->x'),
 'writer2': ('', '($self->set_x("W") ? "w" : "v")'),
 'super': ('method bump { $self->SUPER::bump }', '$self->bump'),
 'super2': ('', '$self->SUPER::bump'),
 'clo': ('field $c; ADJUST { $c = sub { $x = $x . "!"; push @a, 9; $h{k} = "K"; return "b" } }', '$c->()'),
 'new': ('', 'ref(__CLASS__->new(o => $self))'),
 'new3': ('', 'ref(P->new(o => $self))'),
 'new2': ('', 'ref(K->new(o => $self))'),
 'other': ('', '$self->me->bump2'),
 'sub': ('', 'main::bump($self)'),
 'ref': ('method rx { \\$x } method ra { \\@a } method rh { \\%h }', '(${ $self->rx } = "R")'),
 'refa': ('method rx { \\$x } method ra { \\@a } method rh { \\%h }', '(push $self->ra->@*, 9)'),
 'refh': ('method rx { \\$x } method ra { \\@a } method rh { \\%h }', '($self->rh->{k} = "K")'),
 'reader': ('', '$self->x'),
 'areader': ('', '$self->a'),
}
TPL = [
 '$x . "-" . CH', 'CH . "-" . $x', '$x . CH', '"$x" . CH', '"$x-@a-$h{k}" . CH', '$x + CH', '$x x 1 . CH',
 'my @l = ($x, CH); say "@l"; ""', 'my @l = (@a, CH); say "@l"; ""', 'my @l = ($a[0], CH, $a[-1]); say "@l"; ""', 'my @l = ($h{k}, CH); say "@l"; ""', 'my @l = (%h, CH); say scalar(@l); ""',
 'my @l = (CH, $x, @a, $h{k}); say "@l"; ""', 'join(",", $x, CH, $x)', 'join($x, CH, "p", "q")', 'main::two($x, CH)', 'main::two($a[0], CH)', 'main::two(scalar(@a), CH)', 'main::two($#a, CH)',
 '$self->two($x, CH)', '$self->two(@a, CH)', '$self->two($h{k}, CH)', '$a[0] . CH . $a[-1]', '$h{k} . CH', 'scalar(@a) . CH', '$#a . CH', '$a[$#a] . CH', '$x . $x . CH . $x',
 '($x = "n") . CH', '($x .= "n") . CH', '$h{$x} = CH; join(",", map { "$_=$h{$_}" } sort keys %h)', '$a[scalar(@a)] = CH; "@a"', '$x .= CH; $x', '$x = $x . CH; $x', '$x = CH . $x; $x',
 '$a[0] .= CH; "@a"', '$h{k} .= CH; $h{k}', '@a = (@a, CH); "@a"', '%h = (%h, z => CH); join(",", map { "$_=$h{$_}" } sort keys %h)', 'push @a, CH; "@a"', 'push @a, $x, CH; "@a"',
 'sprintf("%s %s", $x, CH)', 'sprintf("%s %s %s", $a[0], CH, scalar(@a))', '[$x, CH]->[0]', '{ p => $x, q => CH }->{p}', '($x, CH)[0]', '(CH, $x)[1]', '(@a, CH)[-2]',
 '$x eq CH ? "e" : "n" . $x', '($x // "u") . CH', '($x || "f") . CH', '($x && $x) . CH', '(1 ? $x : "") . CH', '(my $t = $x) . CH', '+$x . CH', '($x) . CH',
 'my ($p, $q) = ($x, CH); "$p $q"', '($x, my $q) = (CH, $x); "$x $q"', 'my %n = (p => $x, q => CH); $n{p}', 'for my $i ($x, CH) { print $i, ";" } ""', 'for my $i (@a, CH) { print $i, ";"; last if $i eq "b" } ""',
 'join(",", map { $_ } $x, CH)', 'join(",", sort $x, CH)', 'join(",", grep { 1 } $x, CH)', 'join(",", reverse $x, CH)', 'lc($x) . CH', 'length($x) . CH', '$x =~ /!/ ? "y" . CH : "n" . CH', 'my @m = ($x =~ /(.)/, CH); "@m"',
 'substr($x, 0, 1) . CH', 'die $x . CH . "\\n"', 'die $x, CH, "\\n"', 'warn $x, CH, "\\n"; ""', 'print $x, CH, "\\n"; ""', 'say $x, CH; ""', 'printf("%s%s\\n", $x, CH); ""', 'print STDOUT $x, CH, "\\n"; ""',
 'return ($x, CH)', 'return $x . CH', '$x', 'my $r = \\$x; $$r . CH', 'my $r = \\@a; $r->[0] . CH . $r->[-1]', 'my $r = \\@a; "$r->@*" . CH', '$self->x . CH', '$self->x . "-" . CH . "-" . $self->x', 'my @l = ($self->x, CH); "@l"', 'my @l = ($self->a, CH); "@l"',
 '$self->two($self->x, CH)', '$o->x . CH', '$o->two($x, CH)', 'my @l = ($o->a, CH, $o->a); "@l"', '$x++ . CH', '++$x . CH' , '$n++ . CH', '$a[0]++ . CH', '-$n . CH', '$n + CH', '$n . CH',
]
for k, (decl, call) in CH.items():
    for t in TPL:
        body = t.replace('CH', call)
        if not body.endswith('""') and 'return' not in body and not body.endswith('$x') and ';' not in body: body = 'return ' + body
        add("sub bump($o) { $o->bump2; return 'b' } sub two($p, $q, @r) { return \"<$p|$q>\" }\n"
            "class P0 { method bump { $self->bump2 } }\n"
            "class P :isa(P0) { field $x :param :reader :writer = 'x'; field @a :reader = (1, 2); field %h = (k => 'v'); field $n = 5; field $o :param = undef;\n"
            " method bump2 { $x = $x . '!'; push @a, 9; $h{k} = 'K'; $n = 7; return 'b' } method me { $self } method two($p, $q, @r) { return \"<$p|$q>\" } method st { \"$x @a $h{k} $n\" } ADJUST { $o->bump2 if defined $o }\n"
            " " + decl + "\n method run { " + body + " } }\n"
            "class K { field $o :param; ADJUST { $o->bump2 } }\n"
            "my $o = P->new; my @r = $o->run; say \"@r\"; say $o->st;")

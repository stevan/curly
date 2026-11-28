# The collector with objects: made in expressions, held only in temporaries across calls, `new`,
# defaults and ADJUST (T700's watermark); depth; cycles under a small cap; handles in fields.
import random
CASES = []
H = ("sub mk($n) { return N->new(v => 's' . $n, kids => [ map { N->new(v => \"k$_\") } 1 .. $n ]) }\n"
     "sub junk() { my @j = map { 'j' . $_ x 3 } 1 .. 20; return scalar(@j) }\n"
     "class N { field $v :param :reader = 'd' . 'v'; field $kids :param :reader = []; field @own = ('o' . 'w', 'n' . 'x'); field %idx = ('a' . 'b' => 'c' . 'd'); field $made = main::junk(); field $twin :param :reader = undef;\n"
     " ADJUST { main::junk(); push @own, $v . '!'; $idx{$v} = [ $v . '?' ]; }\n"
     " method cat($o, @r) { main::junk(); return join('+', $v, $o->v, map { $_->v } @r) }\n"
     " method deep($n) { return $n == 0 ? $v : N->new(v => $v . $n)->deep($n - 1) . '<' . $v }\n"
     " method own { main::junk(); return @own } method idx($k) { $idx{$k}[0] } method me { main::junk(); $self } method pair { return (N->new(v => $v . 'L'), N->new(v => $v . 'R')) }\n"
     " method wrap { N->new(v => '[' . $v . ']', twin => $self) } method all { join(',', $v, map { $_->all } $kids->@*) } method clo { my $n = N->new(v => $v . 'c'); return sub ($x) { main::junk(); $n->v . $x . $v } } }\n"
     "class M :isa(N) { field $extra :reader = N->new(v => 'ex' . 'tra'); field @more = map { N->new(v => 'm' . $_) } 1 .. 3; ADJUST { $extra = $extra->wrap; } method more { join '', map { $_->v } @more } }\n")
E = ['N->new->v', 'N->new(v => "a" . "b")->v', 'N->new(v => "p" . "q")->cat(N->new(v => "r" . "s"))', 'N->new(v => "p" . "q")->cat(N->new(v => "r" . "s"), N->new, mk(2), mk(1)->kids->[0])', 'mk(3)->all', 'mk(2)->me->me->wrap->twin->all', 'mk(2)->wrap->wrap->wrap->v', 'N->new(v => "z" . "z")->deep(6)', 'join("|", N->new(v => "o" . "o")->own)', 'N->new(v => "i" . "i")->idx("i" . "i")', 'join("", map { $_->v } N->new(v => "pp")->pair)', '(N->new(v => "q" . "1")->pair)[1]->pair->v' , '(N->new(v => "q" . "1")->pair)[1]->wrap->twin->v', 'N->new(v => "c" . "1")->clo->("x" . "y")', 'M->new(v => "m" . "0")->extra->v', 'M->new->extra->twin->cat(M->new, M->new->extra)', 'M->new(kids => [mk(1), mk(2)])->all', 'M->new->more . M->new->wrap->twin->more', 'N->new(v => N->new(v => N->new(v => "in" . "ner")->v . "1")->v . "2")->v', 'N->new(kids => [ N->new(v => "x" . "1"), N->new(kids => [ N->new(v => "y" . "2") ]) ])->all', 'N->new(twin => N->new(twin => N->new(v => "t" . "3")))->twin->twin->v', 'join(",", map { N->new(v => "m" . $_)->wrap->v } 1 .. 4)', 'join(",", map { $_->v } sort { $a->v cmp $b->v } map { N->new(v => "s" . (9 - $_)) } 1 .. 5)', 'join(",", map { $_->v } grep { $_->me->v ne "g2" } map { N->new(v => "g" . $_) } 1 .. 3)', 'sprintf("%s/%s/%s", N->new(v => "f" . "1")->v, N->new->cat(N->new), mk(1)->all)', '[ N->new(v => "ar" . "r") ]->[0]->me->v', '{ k => N->new(v => "ha" . "sh") }->{k}->wrap->twin->v', 'sub { N->new(v => $_[0] // "anon" . "x") }->()->v' , 'sub ($o) { $o->me->v }->(N->new(v => "ar" . "g"))', 'N->new(v => "a" . "1")->cat(N->new(v => "a" . "2")->me, N->new(v => "a" . "3")->wrap->twin, (N->new(v => "a" . "4")->pair)[0])', '(N->new(v => "t" . "1") isa N) . (M->new isa N) . (N->new isa M ? "y" : "n")', 'ref(N->new) . ref(M->new->extra) . ref(M->new->me)', 'N->new(v => "e" . "q") == N->new(v => "e" . "q") ? "same" : "diff"', 'my $o = N->new(v => "h" . "eld"); my $w = $o->wrap; $o = undef; main::junk(); $w->twin->v', 'my @o = map { N->new(v => "l" . $_) } 1 .. 5; @o = @o[1, 3]; main::junk(); join ",", map { $_->wrap->twin->v } @o', 'my %o = map { ("k$_" => N->new(v => "h" . $_)) } 1 .. 4; delete $o{k2}; main::junk(); join ",", map { $o{$_}->v } sort keys %o', 'my $o = N->new(v => "cy" . "c"); my $w = N->new(v => "w" . "w", twin => $o); my $z = N->new(v => "z" . "z", twin => $w); $o = undef; $w = undef; main::junk(); $z->twin->twin->v', 'my $f = N->new(v => "f" . "n")->clo; main::junk(); $f->("1") . $f->("2")', 'my @f = map { N->new(v => "f" . $_)->clo } 1 .. 3; main::junk(); join ",", map { $_->("x") } @f', 'my $r; try { die N->new(v => "th" . "rown") } catch ($e) { main::junk(); $r = $e->wrap->twin->v } $r', 'my $r; try { N->new(v => "a")->cat(N->new(v => die N->new(v => "in" . "arg"))) } catch ($e) { main::junk(); $r = $e->v } $r', 'my $r = N->new(v => "x" . "1"); $r = $r->wrap for 1 .. 5; $r->v . $r->twin->twin->v']
for e in E:
    body = e if e.startswith('my ') else 'my $r = ' + e + '; $r'
    last = body.rsplit(';', 1)[-1] if ';' in body else body
    if body.startswith('my $r; try'): last = ' $r'; body = body[:-3] + ';'
    CASES.append(H + (body.rsplit(';', 1)[0] if ';' in body else '') + '; say ' + last + '; say N->new->v;')
    CASES.append(H + 'sub run() { ' + body + ' } say run(); say run();')
    CASES.append(H + 'class R { field $got = do_it(); method got { $got } sub do_it { 1 } }' if False else H + 'class R { field $o :param = undef; method run { ' + body + ' } } say R->new->run; say R->new(o => N->new)->run;')
random.seed(17)
for i in range(120):
    k = random.sample(E[:32], 3)
    CASES.append(H + 'my @r = (' + ', '.join(k) + '); say "@r"; say join("/", ' + ', '.join(reversed(k)) + ');')
D = [
 "no warnings 'recursion';\nclass D { field $n :param; method down { $n == 0 ? 0 : 1 + D->new(n => $n - 1)->down } }\nsay D->new(n => 2000)->down;",
 "no warnings 'recursion';\nclass D { field $n :param; field $kid = $n > 0 ? D->new(n => $n - 1) : undef; method depth { defined($kid) ? 1 + $kid->depth : 0 } }\nsay D->new(n => 800)->depth;",
 "no warnings 'recursion';\nclass D { field $n :param; field $kid; ADJUST { $kid = D->new(n => $n - 1) if $n > 0 } method depth { defined($kid) ? 1 + $kid->depth : 0 } }\nsay D->new(n => 800)->depth;",
 "no warnings 'recursion';\nclass D { method down($n) { $n == 0 ? 0 : 1 + $self->down($n - 1) } }\nsay D->new->down(3000);",
 "no warnings 'recursion';\nclass D { method down($n) { $n == 0 ? 0 : 1 + $self->down($n - 1) } }\nsay D->new->down(100000);",
 "no warnings 'recursion';\nclass D { field $n :param; field $kid = D->new(n => $n + 1); }\nsay 'go'; D->new(n => 0); say 'end';",
 "no warnings 'recursion';\nclass D { field $n :param; ADJUST { D->new(n => $n + 1) } }\nsay 'go'; D->new(n => 0); say 'end';",
 "no warnings 'recursion';\nclass D { my method down($n) { $n == 0 ? 0 : 1 + $self->&down($n - 1) } method go($n) { $self->&down($n) } }\nsay D->new->go(3000);",
 "no warnings 'recursion';\nclass D { method a($n) { $n == 0 ? 0 : 1 + $self->b($n - 1) } method b($n) { $n == 0 ? 0 : 1 + $self->a($n - 1) } } class E :isa(D) { method a($n) { $self->SUPER::a($n) } }\nsay E->new->a(1500);",
]
CASES.extend(D)
CY = [
 "class C { field $o :param :reader :writer = undef; field @pad = (1 .. 50); }\nfor my $i (1 .. 3000) { my $a1 = C->new; my $b1 = C->new(o => $a1); $a1->set_o($b1); } say 'end';",
 "class C { field $o :reader :writer; field $s = 'x' x 1000; ADJUST { $o = $self } }\nfor my $i (1 .. 5000) { C->new; } say 'end';",
 "class C { field $f; field $s = 'x' x 1000; ADJUST { $f = sub { $self } } method f { $f->() } }\nmy $n = 0; for my $i (1 .. 5000) { $n++ if C->new->f isa C; } say $n;",
 "class C { field @kids; field $up :param = undef; field $s = 'x' x 500; method add { push @kids, C->new(up => $self); $self } method n { scalar(@kids) } }\nmy $t = 0; for my $i (1 .. 2000) { $t += C->new->add->add->add->n; } say $t;",
 "class C { field %h; field $s = 'x' x 500; ADJUST { $h{self} = $self; $h{r} = \\%h; } }\nfor my $i (1 .. 4000) { C->new; } say 'end';",
 "class C { field $x = 'x' x 500; method r { \\$x } }\nmy $keep; for my $i (1 .. 4000) { my $r = C->new->r; $keep = $r if $i == 7; } say length($$keep);",
]
for c in CY: CASES.append({'p': c, 'env': {'CURLY_HEAP_CAP': str(8 << 20)}})
FH = [
 "class L { field $fh; field $n :param; ADJUST { open($fh, '>>', 'log.txt') or die \"no\\n\"; } method w($s) { print $fh $s; $self } method done { close($fh); } }\nfor my $i (1 .. 5) { L->new(n => $i)->w(\"l$i\\n\")->done; } open(my $r, '<', 'log.txt') or die \"n\\n\"; print <$r>;",
 "class L { field $fh; field $n :param; ADJUST { open($fh, '>>', 'log.txt') or die \"no\\n\"; } method w($s) { print $fh $s; $self } }\nfor my $i (1 .. 5) { L->new(n => $i)->w(\"l$i\\n\"); } say 'end';",
 "class L { field $fh; ADJUST { open($fh, '>', 'log.txt') or die \"no\\n\"; } method w($s) { print $fh $s; $self } }\nL->new->w(\"a\\n\"); open(my $r, '<', 'log.txt') or die \"n\\n\"; print <$r>;",
 "class L { field $fh; ADJUST { open($fh, '>', 'log.txt') or die \"no\\n\"; } method w($s) { print $fh $s; $self } }\nsub once() { L->new->w(\"a\\n\"); return 1 } once(); open(my $r, '<', 'log.txt') or die \"n\\n\"; print <$r>;",
 "class L { field $fh :reader; ADJUST { open($fh, '<', 'in.txt') or die \"no\\n\"; } method line { my $l = <$fh>; $l } method rest { my @l = <$fh>; @l } method end { eof($fh) ? 1 : 0 } }\nmy $o = L->new; print $o->line; print $o->rest; say $o->end; my $h = $o->fh; say ref($h); say defined(<$h>) ? 1 : 0;",
 "class L { field $fh :reader; ADJUST { open($fh, '<', 'in.txt') or die \"no\\n\"; } method line { my $l = <$fh>; $l } }\nmy $o = L->new; print $o->line; die \"bad line\";",
 "class L { field $fh :reader; ADJUST { open($fh, '<', 'in.txt') or die \"no\\n\"; } method line { my $l = <$fh>; $l } }\nL->new->line; die \"bad line\";",
 "class L { field $fh :reader; ADJUST { open($fh, '<', 'in.txt') or die \"no\\n\"; } method line { my $l = <$fh>; $l } method chk { die \"bad\" if 1 } }\nmy $o = L->new; print $o->line; $o->chk;",
 "class L { field $fh :reader; ADJUST { open($fh, '<', 'in.txt') or die \"no\\n\"; } }\nmy $o = L->new; my $h = $o->fh; while (my $l = <$h>) { print $l } print { L->new->fh } 'x';",
 "class L { field $out :param; method w(@l) { print { $out } @l; print $out @l; say $out 's'; printf $out '%s', 'p'; } }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; L->new(out => $w)->w('a', 'b'); close($w); open(my $r, '<', 'o.txt') or die \"n\\n\"; print <$r>;",
 "class L { field $out :param :reader; }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; my $o = L->new(out => $w); print { $o->out } 'a'; print {$o->out} 'b', \"\\n\"; say { $o->out } 'c'; printf { $o->out } '%s', 'd'; close($o->out); open(my $r, '<', 'o.txt') or die \"n\\n\"; print <$r>;",
 "class L { field $out :param :reader; }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; my $o = L->new(out => $w); print $o->out 'a'; say 'end';",
 "class L { field $out :param :reader; }\nopen(my $w, '<', 'in.txt') or die \"n\\n\"; my $o = L->new(out => $w); my $l = <$o->out>; say 'end';",
 "class L { field $out :param :reader :writer; method drop { $out = undef; 'dropped' } }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; my $o = L->new(out => $w); $w = undef; print { $o->out } $o->drop, \"t\\n\"; say 'end';",
 "class L { field $out :param :reader :writer; method drop { $out = undef; 'dropped' } }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; my $o = L->new(out => $w); print $w $o->drop, \"t\\n\"; close($w); open(my $r, '<', 'o.txt') or die \"n\\n\"; print <$r>;",
 "class L { field $out :param :reader :writer; method swap { open($out, '>', 'p.txt') or die \"n\\n\"; 'swapped' } }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; my $o = L->new(out => $w); print $w $o->swap, \"t\\n\"; close($w); for my $f ('o.txt', 'p.txt') { open(my $r, '<', $f) or die \"n\\n\"; print \"$f:\", <$r>; }",
 "class L { method kill($r) { $$r = undef; 'k' } }\nopen(my $w, '>', 'o.txt') or die \"n\\n\"; print $w L->new->kill(\\$w), \"t\\n\"; say 'end';",
 "class L { method nm($r) { $$r = undef; 'in.txt' } }\nmy $fh; open($fh, '<', 'zero.txt') or die \"n\\n\"; open($fh, '<', L->new->nm(\\$fh)) or die \"n\\n\"; my $l = <$fh>; print $l;",
 "class L { field $n = 0; method line($h) { my $l = <$h>; $n++; $l } method n { $n } }\nopen(my $r, '<', 'in.txt') or die \"n\\n\"; my $o = L->new; my @l = ($o->line($r), $o->line($r)); print @l; say $o->n; while (defined(my $l = $o->line($r))) { print $l } say $o->n;",
 "class L { method all { return <STDIN> } method one { my $l = <STDIN>; $l } }\nmy $o = L->new; print $o->one; $o->all; print $o->one // \"eof\\n\";",
 "class L { method all { return <STDIN> } method one { my $l = <STDIN>; $l } }\nmy $o = L->new; my $x = $o->all; print $x; my @r = $o->all; print scalar(@r), \"\\n\";",
 "class L { method all { <STDIN> } }\nmy $o = L->new; $o->all; my $x = <STDIN>; print $x // \"eof\\n\"; print $o->all;",
 "class L { field @lines = <STDIN>; field $first = <STDIN>; method n { scalar(@lines) . (defined($first) ? 'd' : 'u') } }\nsay L->new->n;",
 "class L { field $first = <STDIN>; field @lines = <STDIN>; method n { scalar(@lines) . $first } }\nprint L->new->n;",
 "class L { field $l :param; method l { $l } }\nprint L->new(l => <STDIN>)->l;",
 "class L { field $l :param; method l { $l } }\nprint L->new(l => scalar(<STDIN>))->l; print L->new('l', <STDIN>)->l;",
 "class L { field $e = exit 3; }\nsay 'a'; L->new; say 'b';",
 "class L { method bye { exit 4 } }\nsay 'a'; try { L->new->bye } catch ($e) { say 'c' } say 'b';",
 "class L { ADJUST { exit 5 } }\nsay 'a'; L->new; say 'b';",
]
for c in FH: CASES.append({'p': c, 'stdin': b'one\ntwo\nthree\n'})

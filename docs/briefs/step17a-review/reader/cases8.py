# More: scopes of fields against the file's variables, words of the class feature with and without
# the pragma, subscripts after calls, the lines a die names, arguments of new that are the variable itself.
CASES = []
A = CASES.append
NOP = "use v5.42;\n"
S = [
 "my $x = 'file'; class A { field $x = 'fa'; method ax { $x } } class B :isa(A) { method bx { $x } }\nsay B->new->bx, B->new->ax, $x;",
 "my $x = 'file'; class A { field $x = $x . '!'; method m { $x } }\nsay A->new->m, $x;",
 "my $x = 'file'; class A { field $y = $x; field $x = 'f'; method m { \"$y$x\" } }\nsay A->new->m;",
 "my $x = 'file'; class A { method m { $x } field $x = 'field'; method n { $x } }\nsay A->new->m, A->new->n;",
 "class A { method m { my $y = 'my'; $y } field $y = 'field'; method n { $y } }\nsay A->new->m, A->new->n;",
 "class A { method m($y) { $y } field $y = 'field'; method n { $y } }\nsay A->new->m('p'), A->new->n;",
 "class A { method m { return $x } field $x; }\nsay 'c';",
 "class A { ADJUST { $x = 1 } field $x; }\nsay 'c';",
 "class A { field $x = 1; } my $x = 'file'; class B { method m { $x } }\nsay B->new->m;",
 "class A { field $x = 1; method m { $x } }\nmy $x = 'file'; say A->new->m, $x;",
 "class A { field $x = 1; method m { $x } }\nsay $x;",
 "my @a = (1); my %h = (k => 1); class A { field @a = (@a, 2); field %h = (%h, j => 2); method m { scalar(@a) . scalar(keys %h) } }\nsay A->new->m, scalar(@a);",
 "class A { field $x = 1; field @x = (2, 3); field %x = (k => 4); method m { \"$x $x[0] $x{k} @x\" } }\nsay A->new->m;",
 "class A { field $v :param; method m { my $f = sub ($v) { $v }; $f->(3) } }\nsay A->new(v => 1)->m;",
 "class A { field $v :param; method m { for my $v (1, 2) { print $v } $v } }\nsay A->new(v => 9)->m;",
 "class A { field $v :param; method m { my @l = map { my $v = $_; $v } 1, 2; \"@l$v\" } }\nsay A->new(v => 9)->m;",
 "class A { field $v :param; method m { { my $v = 5; print $v } $v } }\nsay A->new(v => 9)->m;",
 "my $self = 'file'; class A { method m { ref($self) } } say A->new->m, $self;",
 "my $self = 'file'; class A { field $s = $self; method m { $s } } say A->new->m;",
 "class A { method m { 1 } } my $self = A->new; say $self->m; sub f($self) { $self->m } say f($self);",
 "class A { method m { my $o = $self; my $f = sub ($self) { $self }; $f->(7) } } say A->new->m;",
 "class A { method m { my $f = sub { my $self = 7; $self }; $f->() } } say A->new->m;",
 "class A { method m { for my $self (1) { } 2 } } say A->new->m;",
 "class A { field $o :param = undef; method m { defined($o) ? $o->m + 1 : 0 } method o { $o } }\nmy $c = A->new(o => A->new(o => A->new)); say $c->m; say $c->o->o->m; say defined($c->o->o->o) ? 1 : 0;",
 "class A { field $n :param :reader; method lt($o) { $n < $o->n } method add($o) { A->new(n => $n + $o->n) } }\nmy @s = sort { $a->lt($b) ? -1 : $b->lt($a) ? 1 : 0 } map { A->new(n => $_) } 3, 1, 2; say join ',', map { $_->n } @s; say $s[0]->add($s[1])->add($s[2])->n;",
 "class Counter { field $n = 0; method inc { $n++; $self } method n { $n } }\nmy $c = Counter->new; $c->inc->inc->inc; say $c->n; my $d = Counter->new; say $d->n; $d->inc for 1 .. 5; say $d->n, $c->n;",
 "class Stack { field @s; method push($v) { push @s, $v; $self } method pop { pop @s } method peek { $s[-1] } method size { scalar @s } method empty { !@s } }\nmy $s = Stack->new; $s->push(1)->push(2); say $s->pop, $s->size, $s->peek, $s->empty ? 'e' : 'n'; $s->pop; say $s->empty ? 'e' : 'n'; say defined($s->pop) ? 1 : 0;",
 "class A { field $x :param; method x { $x } method eq($o) { $x eq $o->x } }\nsay A->new(x => 'a')->eq(A->new(x => 'a')) ? 'y' : 'n';",
]
for s in S: A(s)
# the words of the feature, with the pragma and without
W = ["sub class() { 'c' } say class();", "sub method() { 'm' } say method();", "sub field() { 'f' } say field();", "sub ADJUST() { 'a' } say ADJUST();", "sub class($n) { $n } say class(1);", "sub method($n) { $n } say method(1);", "sub field($n) { $n } say field(1);",
     "my %h = (class => 1, method => 2, field => 3, ADJUST => 4, __CLASS__ => 5, isa => 6); say join ',', map { $h{$_} } sort keys %h; say $h{class}, $h{method}, $h{field}, $h{ADJUST}, $h{isa};", "my $class = 1; my $method = 2; my $field = 3; my @ADJUST = (4); my %isa = (k => 5); say \"$class$method$field@ADJUST$isa{k}\";",
     "say 'class', \"method\", q(field);", "my @l = qw(class method field ADJUST isa); say \"@l\";", "method m { 1 }", "field $x;", "ADJUST { }", "say __CLASS__;", "sub f() { __CLASS__ } say f();", "my $f = sub { __CLASS__ }; say $f->();", "say $self;", "my $o = [1]; say $o isa ARRAY ? 1 : 0;", "my $o = [1]; say $o isa Foo ? 1 : 0;", "say 1 isa 2;", "my $isa = 1; say $isa;", "sub isa($x) { $x } say isa(3);",
     "class A { } say ref(A->new);", "class A { } say A->new isa A ? 1 : 0;", "say 'ok'; class A;", "CLASS: for my $i (1 .. 2) { next CLASS; } say 'ok';", "ADJUST: for my $i (1 .. 2) { last ADJUST; } say 'ok';", "say A::;", "say A::B::;", "my $c = A; say $c;", "my %h = (A => 1); say $h{A};", "say ref(A);", "say A . 'x';", "say A->new->m(A => 2);", "say A;", "say A => 1;", "my @l = (A => A->new); say $l[0], ref($l[1]);", "say main::;", "say __PACKAGE__;", "say __PACKAGE__->can('f') ? 1 : 0;", "say class => 1;", "my $o = A->new; say method => 1;", "say field => 1;"]
PRE = "class A { method m($k, $v) { \"$k$v\" } }\n"
for w in W:
    A({'p': w, 'pre': NOP}); A(w)
    if 'class A' not in w and 'sub ' not in w: A(PRE + w)
A({'p': "class A { } say 'ok';", 'pre': NOP}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse feature 'class';\nno warnings 'experimental::class';\n"}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse feature 'class';\n"})
A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse experimental qw(class);\n"}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse experimental \"class\";\n"}); A({'p': "class A { } say 'ok';", 'pre': "use experimental 'class';\nuse v5.42;\n"}); A({'p': "use experimental 'class'; class A { } say 'ok';", 'pre': "use v5.42;\nsay 1;\n"})
A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse experimental 'class';\nuse experimental 'class';\n"}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse experimental 'class', 'builtin';\n"}); A({'p': "say 'ok';", 'pre': "use v5.42;\nno experimental 'class';\n"}); A({'p': "{ use experimental 'class'; } class A { } say 'ok';", 'pre': NOP}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse utf8;\nuse experimental 'class';\nuse open ':std', ':encoding(UTF-8)';\n"})
A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nno warnings 'recursion';\nuse experimental 'class';\n"}); A({'p': "class A { } say 'ok';", 'pre': "use v5.40;\nuse experimental 'class';\n"}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse experimental 'class' ;\n"}); A({'p': "class A { } say 'ok';", 'pre': "use v5.42;\nuse experimental('class');\n"})
# subscripts and calls after a call; a call's value in every place
H = "class A { field $x :param :reader = 3; method arr { [1, [2, 3]] } method hsh { +{ k => { j => 'v' } } } method code { sub ($n = 0) { $n + 1 } } method me { $self } method l { (4, 5, 6) } method obj { A->new(x => 9) } method und { undef } method str { 'A' } }\nmy $o = A->new; my $n = 1; my @l; my %h;\n"
for e in ['$o->arr->[0]', '$o->arr->[1][0]', '$o->arr->[1]->[1]', '$o->arr()[0]', '$o->arr()->[0]', '$o->arr[0]', '$o->arr ->[0]', '$o->arr->@*', 'scalar($o->arr->@*)', '$o->arr->$#*', '"@{ $o->arr->[1] }"', '@{ $o->arr }[0]', '${ $o->arr }[0]', '$o->arr->@[0, 0]', '$o->hsh->{k}{j}', '$o->hsh(){k}', '$o->hsh{k}', '$o->hsh->{k}->{j}', 'join ",", keys $o->hsh->%*', 'join ",", sort keys %{ $o->hsh }', '$o->code->()', '$o->code->(4)', '$o->code()(4)', '$o->code->(4)(5)', '$o->code(4)', '&{ $o->code }(4)', '$o->me->me->code->($o->me->x)', '$o->l[0]', '($o->l)[0]', '($o->l)[-1]', '($o->l)[1, 2]', 'scalar(my @t = $o->l)', 'my ($p, $q) = $o->l; $p + $q', 'my ($p) = $o->l; $p', 'my $c = () = $o->l; $c', '[$o->l]->[2]', '{ $o->l, 7 }->{6}', '$o->obj->x', '$o->obj->obj->me->x', 'A->new->obj->x', 'A->new(x => 1)->x', 'A->new()->x()', 'A->new[0]', 'A->new()[0]', 'A->new(){x}', 'A->new->()', 'A->new->[0]', 'A->new->{x}', '$o->und->x', '$o->und // "u"', 'defined $o->und ? 1 : 0', 'defined($o->und) ? 1 : 0', '$o->str->new', '$o->str->x', 'ref $o->me', 'ref($o->me)', 'length $o->str', 'uc $o->str', 'lc($o->str) . "s"', '!$o->x', '!$o->und', '-$o->x', '- $o->x', '+$o->x', '\\$o->x', '~$o->x', 'not $o->x', 'defined $o->x', 'scalar $o->x', 'scalar($o->x)', 'int $o->x / 2', 'int($o->x / 2)', 'abs $o->x - 5', 'sqrt $o->x + 1', 'hex $o->x', 'ord $o->str', 'chr $o->x + 62', 'exists $o->hsh->{k} ? 1 : 0', 'delete $o->hsh->{k}', 'exists $o->x', 'delete $o->x', 'keys $o->x', 'push $o->arr->@*, 1', 'pop $o->arr->@*', 'push $o->l, 1', 'shift $o->arr', 'join "-", $o->l', 'join $o->str, $o->l', 'reverse $o->l', 'join ",", reverse $o->l', 'join ",", sort $o->l', 'join ",", sort { $b <=> $a } $o->l', 'join ",", map { $_ * 2 } $o->l', 'join ",", grep { $_ > 4 } $o->l', 'sort $o->l', 'scalar reverse $o->str', 'sprintf "%s-%s-%s", $o->l', 'sprintf("%d%s", $o->x, $o->str)', 'substr $o->str, 0, 1', 'substr($o->str, 0, $o->x)', 'index($o->str, $o->str)', '$l[$o->x] = 1; scalar(@l)', '$h{$o->str} = 1; join ",", keys %h', '$h{$o->x}{$o->str} = 1; join ",", keys %h', '@l[$o->l] = (1) x 3; scalar(@l)', '@h{$o->l} = $o->l; join ",", sort keys %h', '$l[$o->x][$o->x] = 1; scalar(@l)', 'my @t = (1) x $o->x; "@t"', 'my @t = (0) x 3; $t[$o->x - 3] = 5; "@t"', '"a" x $o->x', '1 .. $o->x', 'join ",", 1 .. $o->x', 'join ",", $o->x .. 5', 'for my $i (1 .. $o->x) { print $i } ""', 'for my $i ($o->l) { print $i } ""', 'for ($o->l) { print } ""', 'print for $o->l; ""', 'while ($o->und) { } "w"', 'until ($o->x) { } "u"', 'if ($o->x) { print "t" } ""', 'unless ($o->und) { print "t" } ""', 'print "t" if $o->x; ""', 'print "t" unless $o->und; ""', '$o->x ? "t" : "f"', '$o->x == 3 ? "t" : "f"', '$o->x <=> 2', '$o->str eq "A" ? 1 : 0', '$o->str =~ /A/ ? 1 : 0', '$o->str =~ /(.)/', 'my ($m) = $o->str =~ /(.)/; $m', '$o->str !~ /B/ ? 1 : 0', '$o->l =~ /6/ ? 1 : 0', '$o->x =~ /3/ && "m"', '$n = $o->x; $n', '$n += $o->x; $n', '$n .= $o->str; $n', '$n ||= $o->x; $n', '$n //= $o->x; $n', '@l = $o->l; "@l"', '@l = ($o->l, $o->l); scalar(@l)', '%h = $o->l; 1', '%h = ($o->l, 1); join ",", sort keys %h', 'my ($p, @r) = $o->l; "@r"', '($n, $l[0]) = $o->l; "$n$l[0]"', 'return $o->l', 'return ($o->l)[1]', 'return scalar($o->l)', 'return $o->x, $o->x', 'die $o->str . "\\n"', 'die $o->l, "\\n"', 'warn $o->str, "\\n"; ""', 'print $o->str, "\\n"; ""', 'print $o->l; ""', 'print($o->l); ""', 'say $o->l; ""', 'say($o->x); ""', 'printf "%s\\n", $o->x; ""', 'printf("%s%s%s\\n", $o->l); ""', 'print STDOUT $o->x, "\\n"; ""', 'print STDERR $o->x, "\\n"; ""', 'print {*STDOUT} $o->x; ""', 'exit $o->x', 'exit($o->x - 3)', '$o->x or die "no\\n"; "ok"', '$o->und or return "ret"; "ok"', '$o->und and die "no\\n"; "ok"', 'my $v = $o->und or die "no\\n"; "ok"', 'my $v = $o->x or die "no\\n"; $v', 'do { $n++ } while ($n < $o->x); $n', 'do { $n++ } until $n > $o->x; $n', 'chomp(my $v = $o->str); $v', 'my $v = $o->str; chop $v; length($v)', 'undef $o; defined($o) ? 1 : 0', '$#{ $o->arr }', '$o->arr->$#*', 'scalar @{ $o->arr }', 'scalar $o->arr->@*', 'try { $o->und->x } catch ($e) { print "c" } ""', 'try { die $o } catch ($e) { print $e->x } ""', 'try { die $o->obj } catch ($e) { print $e isa A ? $e->x : "n" } ""', 'my $f = \\&A::x; 1', 'my $f = $o->can("x"); 1', '$o->$n', 'my $m = "x"; $o->$m', 'my $m = sub ($s) { $s->x }; $o->$m', 'my $m = sub ($s) { $s->x }; $m->($o)', 'my $cl = "A"; $cl->new->x', 'my $cl = "A"; ref($cl->new)', '(ref $o)->new->x', 'ref($o)->new->x', '__PACKAGE__->new']:
    body = e if e.startswith(('return', 'die', 'exit')) else (e.rsplit(';', 1)[0] + '; return ' + e.rsplit(';', 1)[1] if ';' in e else 'return ' + e)
    A(H + 'sub run($o, $n, @l) { my %h; ' + body + ' } my @r = run($o, $n); say scalar(@r), ":", join("|", map { $_ // "u" } @r);')
# lines
L = [
 "class A {\n  field $x :param;\n  method m {\n    die 'in m' if $x;\n    warn 'w';\n    return __LINE__;\n  }\n  ADJUST {\n    warn 'adj';\n  }\n}\nmy $o = A->new(x => 0);\nsay $o->m;\n$o = A->new(\n  x => 1);\n$o->m;",
 "class A {\n  field $x = die 'in default';\n}\nsay 'a';\nA->new;",
 "class A {\n  field $x :param\n    = die 'in default';\n}\nsay 'a';\nA->new;",
 "class A {\n  field $x :param;\n}\nsay 'a';\nA->new(\n  x => die 'in arg');",
 "class A {\n  field $x :param;\n  ADJUST {\n    die 'in adjust'\n      if $x;\n  }\n}\nsay 'a';\nA->new(x => 1);",
 "class A {\n  method m($v = die 'in sig') { 1 }\n}\nsay 'a';\nA->new->m;",
 "class A {\n  method m { $self->n }\n  method n { die 'deep' }\n}\nsay 'a';\ntry { A->new->m } catch ($e) { print $e }\nA->new\n  ->m;",
 "class A {\n  method m { die { code => 5 } }\n  method n { die [1, 2] }\n  method o { die A->new }\n  method p { die }\n  method q { die \"nl\\n\" }\n method r { die 'a', 'b' } method s { die 5 } }\nfor my $m (1 .. 7) { try { my $o = A->new; $o->m if $m == 1; $o->n if $m == 2; $o->o if $m == 3; $o->p if $m == 4; $o->q if $m == 5; $o->r if $m == 6; $o->s if $m == 7; } catch ($e) { print ref($e) || $e, \"\\n\" } }",
 "class A { method m { say __LINE__, __FILE__ =~ /p\\.pl$/ ? 'f' : 'n', __CLASS__ } }\nA->new->m;",
 "class A { method m { warn \"w\\n\"; print STDERR \"e\\n\"; say STDERR 's'; printf STDERR '%s', \"p\\n\"; 1 } }\nA->new->m;",
 "class A { method m($r) { my $l = <STDIN>; die 'after read' } }\nA->new->m(1);",
 "class A { method m { 1 } }\nmy $o = A->new; my $l = <STDIN>; $o->nope if 0; die 'x', $o->m;",
]
for l in L: A({'p': l, 'stdin': b'a\nb\n'})
# an argument of new that is the variable itself, read at its field's turn
NV = "my $v = 'old'; my @a = ('old'); my %h = (k => 'old'); my $r = \\$v; sub ch() { $v = 'new'; return 1 }\nclass A { field $w = main::ch(); field $got :param :reader; }\n"
for e in ['$v', '($v)', '+$v', '(1 ? $v : 0)', '$v // 0', '$v || 0', '$v && $v', '$v . ""', '"$v"', '$v x 1', 'my $z = $v', '$$r', '$r->$*', '${ $r }', '${$r}', 'lc $v', '($v, 1)[0]', '[$v]->[0]', 'sub { $v }->()', 'do_it()', 'scalar($v)', '($v = $v)', '$v .= ""', '(my $q = $v)', '$v =~ /old/ ? "o" : "n"', 'join("", $v)', 'substr($v, 0)', '++$v', '$v++', 'ref(\\$v)', '\\$v']:
    A(NV + "sub do_it() { $v } my $o = A->new(got => " + e + "); my $g = $o->got; say ref($g) ? ${ $g } : $g;")
    A(NV + "sub do_it() { $v } my $o = A->new('got', " + e + "); my $g = $o->got; say ref($g) ? ${ $g } : $g;")
    A(NV + "sub do_it() { $v } my @p = (got => " + e + "); my $o = A->new(@p); my $g = $o->got; say ref($g) ? ${ $g } : $g;")
    A(NV + "sub do_it() { $v } class M { method mk($g) { A->new(got => $g) } method mk2 { A->new(got => " + e.replace('do_it', 'main::do_it') + ") } } my $o = M->new->mk(" + e + "); my $g = $o->got; say ref($g) ? ${ $g } : $g; $v = 'old'; $g = M->new->mk2->got; say ref($g) ? ${ $g } : $g;")

#!/usr/bin/env python3
"""Writes the tests of the independent review of step 17a, 7000 on, from
tables written by hand, as `docs/briefs/step16d-review/reader/tests.py`
writes that review's: a `same` test's program (its .expected is perl's,
from `make oracle`), a fault test's with the text of the line it faults on,
what it printed before, and the message; a refusal's with the text its
message points at (the column is counted here) and the message. Nothing
here asks the compiler. A program has `use experimental 'class';` after
`use v5.42;` when its body has a class in it.

    python3 docs/briefs/step17a-review/reader/tests.py
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

LATER = "a later part of {} can change {}, which an earlier part names: perl reads it after the change; take the value into a my first"
OWN = "->&{0} in the my method {0} itself: perl does not see a my method in its own body, and dies \"Undefined subroutine\" when the call is made (D300, T730); a method that calls itself is a method"
UNDER = "{}: perl keeps the name {} in main, whatever the class, so the class never has the method and the call dies (T732)"
EMPTY = "{} is an empty method with no signature, called where a list is wanted: perl gives the object and the arguments back; write return in it"
GUESS = "'{{' first in {}: perl guesses whether it is a block, and compiles a new hash there only when it begins with a word or a string and a comma (T736); write +{{ ... }}"
CH = "my $v = 'old';\nsub ch() {\n    $v = 'new';\n    return 1;\n}\nsub two($p, $q) {\n    return \"$p$q\";\n}\n"

# (number, name, kind, why, body, ...): for a fault (at, printed, message),
# for a refusal (at, message, nth).
TESTS = [
    (7000, 'review-what-stays', 'same', 'What the review of step 17a left in: a my method called from one below it, from an ADJUST and from a closure; an empty method called for nothing, for one value, and with a signature for a list; [ ] and { } whose later items change nothing an earlier one names; substr among arguments beside what does not change its string; a brace first in a key or in the brackets of sort and say where the guess of perl makes it a hash.',
     "class A {\n    field $x :param :reader = 'x';\n    field $log = '';\n    my method tag($n) { return \"<$n>\" }\n    my method twice($n) { return $self->&tag($n) . $self->&tag($n) }\n    ADJUST { $log = $self->&twice('a') }\n    method log { $log }\n    method hook { }\n    method hook0() { }\n    method hook1 { return }\n    method later { my $f = sub ($n) { $self->&twice($n) }; return $f->('c') }\n    method bump { $x .= '!'; return 'b' }\n    method pair { my $r = [$self->bump, $x]; return \"$r->@*\" }\n    method hash { my $h = { a => $self->bump, b => $x }; return \"$h->{a}$h->{b}\" }\n}\n"
     "my $o = A->new;\nsay $o->log, $o->later;\n$o->hook;\n$o->hook(1, 2);\nmy $s = $o->hook;\nsay defined($s) ? 'defined' : 'undef';\nmy @l = $o->hook0;\nsay scalar(@l);\n@l = $o->hook1;\nsay scalar(@l);\nsay 'true' if $o->hook;\nsay $o->pair;\nsay $o->hash;\n"
     "my $v = 'old';\nsub ch() {\n    $v = 'new';\n    return 1;\n}\nsub two($p, $q) {\n    return \"$p$q\";\n}\nsay two(ch(), substr($v, 0, 2));\n$v = 'old';\nsay two(substr($v . '', 0, 2), ch());\n$v = 'old';\nsay two(substr($v, 0, 2), 1);\nmy $w = 'www';\nsay two(substr($w, 0, 2), ch());\nsay sprintf('%s%s', substr($w, 1), ch());\nmy @m = map { $_ . 'm' } substr($w, 0, 1), ch();\nsay \"@m\";\nmy %k = (1 => 'one', 2 => 'two');\nsay $k{{ k => 1 }->{k}}, $k{{ 'k', 2 }->{k}}, $k{{}->{k} // 1}, $k{+{ $w => 2 }->{www}};\nmy @s = sort(({ k => 'z' }->{k}), 'b');\nsay \"@s\";\nsay(({ K => 7 })->{K});"),
    (7001, 'review-my-method-calls-itself', 'refused', 'perl compiles it and dies when the call is made: Undefined subroutine &D::down called (T730).',
     "class D {\n    my method down($n) { return $n == 0 ? 0 : 1 + $self->&down($n - 1) }\n    method go($n) { return $self->&down($n) }\n}\nsay D->new->go(2);", 'down($n - 1)', OWN.format('down'), 1),
    (7002, 'review-my-method-in-its-own-closure', 'refused', 'perl runs it while the closure is not called, and dies when it is: Undefined subroutine &D::down called (T730).',
     "class D {\n    my method down($n) {\n        my $f = sub { return $self->&down(0) };\n        return $n == 0 ? 0 : $f->();\n    }\n    method go($n) { return $self->&down($n) }\n}\nsay D->new->go(0);", 'down(0)', OWN.format('down'), 1),
    (7003, 'fault-review-empty-method-list', 'fault', 'perl prints 1 and A: an empty method with no signature gives the object back where a list is wanted (T731).',
     "class A {\n    method hook { }\n}\nmy $o = A->new;\nsay 'before';\nmy @l = $o->hook;\nsay scalar(@l);\nsay ref($l[0]);", 'method hook', 'before\n', EMPTY.format('A->hook')),
    (7004, 'fault-review-empty-method-arguments', 'fault', 'perl prints 3: the object and both arguments (T731).',
     "class A {\n    method hook { }\n    method all { return $self->hook(1, 2) }\n}\nmy $o = A->new;\nmy $s = $o->hook(1, 2);\nsay defined($s) ? 'defined' : 'undef';\nmy @l = $o->all;\nsay scalar(@l);", 'method hook', 'undef\n', EMPTY.format('A->hook')),
    (7005, 'fault-review-empty-my-method-list', 'fault', 'perl prints 1: a my method too (T731).',
     "class A {\n    my method hook { }\n    method count { my @l = $self->&hook; return scalar(@l) }\n}\nsay A->new->count;", 'my method hook', '', EMPTY.format('A->&hook')),
    (7006, 'review-method-underscore', 'refused', "perl compiles it and dies when the call is made: Can't locate object method \"_\" via package \"A\" (T732).",
     "class A {\n    method _ { return 1 }\n}\nsay A->new->_;", '_', UNDER.format('method _', '_'), 1),
    (7007, 'review-reader-underscore', 'refused', "perl compiles it and dies when the call is made: Can't locate object method \"_\" via package \"A\" (T732).",
     "class A {\n    field $x :reader(_) = 1;\n}\nsay A->new->_;", '_) = 1', UNDER.format('the reader _', '_'), 1),
    (7008, 'review-writer-underscore', 'refused', "perl compiles it and dies when the call is made: Can't locate object method \"_\" via package \"A\" (T732).",
     "class A {\n    field $x :writer(_) = 1;\n    method x { return $x }\n}\nsay A->new->_(4)->x;", '_) = 1', UNDER.format('the writer _', '_'), 1),
    (7009, 'review-my-method-underscore', 'refused', "perl does not compile it: Can't use global &_ in \"my\" (T732).",
     "class A {\n    my method _ { return 2 }\n    method m { return $self->&_ }\n}\nsay A->new->m;", '_', UNDER.format('my method _', '_'), 1),
    (7031, 'review-method-sig', 'refused', "perl compiles it and dies when the call is made: Can't locate object method \"SIG\" via package \"A\" (T732).",
     "class A {\n    method SIG { return 1 }\n}\nsay A->new->SIG;", 'SIG', UNDER.format('method SIG', 'SIG'), 1),
    (7010, 'review-sub-of-another-package', 'refused', 'perl runs it and prints ok: the sub is A::f, which nothing here could call (T734). The compiler wrote C that did not compile.',
     "class A { }\nsub A::f() {\n    return 1;\n}\nsay 'ok';", 'A::f', 'sub A::f: a sub of another package is not in the language (D19): a sub has a plain name, and a class has methods', 1),
    (7011, 'review-anon-array-later-call', 'refused', 'perl prints x!: the items of [ ] are copied when the array is made, after the call (T733).',
     "my $x = 'x';\nsub bump() {\n    $x .= '!';\n    return 'b';\n}\nmy $r = [$x, bump()];\nsay $r->[0];", 'bump()', LATER.format('this [ ... ]', '$x'), 2),
    (7012, 'review-anon-array-later-assignment', 'refused', 'perl prints y (T733).',
     "my $x = 'x';\nmy $r = [$x, ($x = 'y')];\nsay $r->[0];", "= 'y')", LATER.format('this [ ... ]', '$x'), 1),
    (7013, 'review-anon-hash-later-call', 'refused', 'perl prints x! (T733).',
     "my $x = 'x';\nsub bump() {\n    $x .= '!';\n    return 'b';\n}\nmy $r = { p => $x, q => bump() };\nsay $r->{p};", 'bump()', LATER.format('this { ... }', '$x'), 2),
    (7014, 'review-anon-array-element', 'refused', 'perl prints 5 (T733).',
     "my @a = (1);\nsub bump() {\n    $a[0] = 5;\n    return 'b';\n}\nmy $r = [@a, bump()];\nsay $r->[0];", 'bump()', LATER.format('this [ ... ]', '@a'), 2),
    (7015, 'review-anon-array-method', 'refused', 'perl prints x!: a field before a method that changes it (T733, D172).',
     "class A {\n    field $x = 'x';\n    method bump { $x .= '!'; return 'b' }\n    method run { return [$x, $self->bump]->[0] }\n}\nsay A->new->run;", 'bump]', LATER.format('this [ ... ]', '$x'), 1),
    (7016, 'review-anon-hash-new', 'refused', 'perl prints x!: a field before a new whose ADJUST changes it (T733, D178).',
     "class A {\n    field $x :reader = 'x';\n    field $o :param = undef;\n    ADJUST { $o->bump if defined $o }\n    method bump { $x .= '!'; return 'b' }\n    method run { return { p => $x, q => A->new(o => $self) }->{p} }\n}\nsay A->new->run;", 'A->new(o', LATER.format('this { ... }', '$x'), 1),
    (7017, 'review-substr-argument', 'refused', 'perl prints ne1: substr among arguments is the piece of the string itself, read when the sub copies it (T735).',
     CH + "say two(substr($v, 0, 2), ch());", 'ch());', LATER.format('the arguments of two', '$v'), 1),
    (7018, 'review-substr-argument-of-a-method', 'refused', 'perl prints nenew (T735).',
     "my $v = 'old';\nclass A {\n    method two($p, $q) { return \"$p$q\" }\n}\nsay A->new->two(substr($v, 0, 2), ($v = 'new'));", "= 'new')", LATER.format('the call of the method two', '$v'), 1),
    (7019, 'review-substr-argument-of-new', 'refused', "perl prints new: the argument is read at its field's turn, after the default above it (T735, T427).",
     "my $v = 'old';\nsub ch() {\n    $v = 'new';\n    return 1;\n}\nclass A {\n    field $w = main::ch();\n    field $got :param :reader;\n}\nsay A->new(got => substr($v, 0))->got;", 'A->new', LATER.format('the arguments of A->new', '$v'), 1),
    (7020, 'review-substr-argument-through-a-reference', 'refused', 'perl prints ne1 (T735).',
     CH + "my $f = \\&two;\nsay $f->(substr($v, 0, 2), ch());", 'ch());', LATER.format('a call through a reference', '$v'), 1),
    (7021, 'review-substr-in-a-ternary-argument', 'refused', 'perl prints ne1: through ? : and || too (T735).',
     CH + "say two((1 ? substr($v, 0, 2) : 'x'), ch());", 'ch());', LATER.format('the arguments of two', '$v'), 1),
    (7022, 'review-substr-in-a-loop-list', 'refused', 'perl prints ne1: the loop walks the piece of the string itself (T735).',
     CH + "for my $x (substr($v, 0, 2), ch()) {\n    print $x;\n}\nsay '';", 'ch())', LATER.format("the loop's list", '$v'), 1),
    (7023, 'review-substr-in-a-map-list', 'refused', 'perl prints ne,1 (T735).',
     CH + "say join ',', map { $_ } substr($v, 0, 2), ch();", 'ch();', LATER.format("map's list", '$v'), 1),
    (7024, 'review-substr-handed-on-by-grep', 'refused', 'perl prints ne 1: grep hands the piece on (T735).',
     CH + "my @l = ((grep { 1 } substr($v, 0, 2)), ch());\nsay \"@l\";", 'ch());', LATER.format('this list', '$v'), 1),
    (7025, 'review-substr-in-sprintf', 'refused', 'perl prints ne1: sprintf may assign to its arguments (%n), so they are places (T735).',
     CH + "say sprintf('%s%s', substr($v, 0, 2), ch());", 'ch());', LATER.format('sprintf', '$v'), 1),
    (7026, 'review-substr-in-printf', 'refused', 'perl prints ne1 (T735).',
     CH + "printf(\"%s%s\\n\", substr($v, 0, 2), ch());", 'ch());', LATER.format("printf's list", '$v'), 1),
    (7027, 'review-brace-first-in-a-key', 'refused', 'perl does not compile it: syntax error near "{{ " (T736).',
     "my $x = 'k';\nmy %h = (1 => 'v');\nsay $h{{ $x => 1 }->{k}};", '{ $x', GUESS.format("a hash's key"), 1),
    (7028, 'review-brace-first-in-sort-brackets', 'refused', 'perl does not compile it: syntax error near "sort(({ " (T736).',
     "my $x = 'k';\nmy @s = sort(({ $x => 1 }->{k}), 'b');\nsay \"@s\";", '{ $x', GUESS.format('the brackets of sort'), 1),
    (7029, 'review-brace-first-in-say-brackets', 'refused', 'perl does not compile it: syntax error near "say(({ " (T736).',
     "my $x = 'k';\nsay(({ $x => 1 }->{k}));", '{ $x', GUESS.format('the brackets of say'), 1),
    (7030, 'review-brace-first-in-a-key-through-a-reference', 'refused', 'perl does not compile it: syntax error near "{{ " (T736).',
     "my $x = 'k';\nmy $r = { 1 => 'v' };\nsay $r->{{ $x => 1 }->{k}};", '{ $x', GUESS.format("a hash's key"), 1),
]


def write():
    for number, name, kind, why, body, *rest in TESTS:
        path = f't/{number}-{name}'
        full = os.path.join(ROOT, path)
        pragma = "use experimental 'class';\n" if 'class ' in body else ''
        if kind == 'same':
            open(full + '.pl', 'w', encoding='utf-8').write(f'# {why}\nuse v5.42;\n{pragma}{body}\n')
            continue
        program = f'# kind: {kind}\n# {why}\nuse v5.42;\n{pragma}{body}\n'
        open(full + '.pl', 'w', encoding='utf-8').write(program)
        at = rest[0]
        k = program.index('use v5.42;')
        for _ in range(rest[2] if kind == 'refused' else 1):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        if kind == 'fault':
            printed, message = rest[1], rest[2]
            open(full + '.expected', 'w', encoding='utf-8').write(f'{printed}fault: {message} at {path}.pl line {line}.\nexit: 1\n')
        else:
            col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
            open(full + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {rest[1]}\nexit: 1\n')


if __name__ == '__main__':
    write()
    print(len(TESTS), 'tests written')

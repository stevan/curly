#!/usr/bin/env python3
# Writes step 18a's golden tests from a table written by hand: each a main
# file and its modules, which go in a directory of the test's own,
# t/NNNN-mod-NAME.lib, named by the test's `# inc:` header. A `same`, `dies`
# or `warns` test's .expected is perl's (`make oracle`); a `refused` test's
# is worked out here, from the text the message points at (its column is
# counted from the file's own text) and the message, and a `fault` test's
# is written by hand in the table. Nothing here asks the compiler.
# What perl does with each refused program is its comment, from the probes
# and the review of 18a (TRAPS T847 to T875, `briefs/step18a-review/`);
# `--perl` prints each again, under $CURLY_PERL.
#
#     python3 docs/briefs/step18-tests.py 6700
import os
import shutil
import subprocess
import sys

T = []
def t(name, kind, why, main, mods=None, incs=None, headers=(), expected=None, roles=False):
    T.append(dict(name=name, kind=kind, why=why, main=main, mods=mods or {}, incs=incs, headers=headers, expected=expected, roles=roles))
def r(name, why, main, at, message, mods=None, where=None, nth=1, incs=None, extra=None):
    """A refusal: `where` the module's path under the test's directory, or
    the main file; `at` the text the message points at, the nth of it;
    `extra`, files that are not modules (a .pmc, a directory's mark)."""
    T.append(dict(name=name, kind='refused', why=why, main=main, mods=mods or {}, incs=incs, headers=(), at=at, message=message, where=where, nth=nth, extra=extra or {}))

V = 'use v5.42;\n'
C = "use v5.42;\nuse experimental 'class';\n"
OPEN = "use open ':std', ':encoding(UTF-8)';\n"

# ---- the order of running (T848), and once by name
t('order', 'same', 'T848: each module\'s statements once, depth first, before the main file\'s first.',
  V + 'use Geo::Point;\nuse Util;\nsay "main starts";\nsay Util::twice(5);\nmy $p = Geo::Point->new(x => 3);\nsay $p->dbl;\nsay Util::count();\nsay $p->pk;\nsay __PACKAGE__;\nsay __FILE__;\n',
  {'Util.pm': V + 'package Util;\nsay "loading Util";\nmy $count = 0;\nsub twice($x) {\n    $count++;\n    return $x * 2;\n}\nsub count() {\n    return $count;\n}\n',
   'Geo/Point.pm': C + 'use Util;\nsay "loading Geo::Point";\nclass Geo::Point {\n    field $x :param :reader;\n    method dbl {\n        return Util::twice($x);\n    }\n    method pk {\n        return __PACKAGE__;\n    }\n}\nsay __FILE__, " ", __LINE__;\n1;\n'})
t('diamond', 'same', 'A diamond: D is run once, before B and C, which are before A.',
  V + 'use A;\nsay "main";\nsay A::names();\n',
  {'A.pm': V + 'package A;\nuse B;\nuse C;\nsay "A";\nsub names() {\n    return B::name() . C::name();\n}\n',
   'B.pm': V + 'package B;\nuse D;\nsay "B";\nsub name() {\n    return "b" . D::step();\n}\n',
   'C.pm': V + 'package C;\nuse D;\nsay "C";\nsub name() {\n    return "c" . D::step();\n}\n',
   'D.pm': V + 'package D;\nsay "D";\nmy $n = 0;\nsub step() {\n    $n = $n + 1;\n    return $n;\n}\n'})
t('twice', 'same', 'T857: a module used twice is loaded once.',
  V + 'use M;\nuse M;\nsay M::f();\n', {'M.pm': V + 'package M;\nsay "M once";\nsub f() {\n    return "f";\n}\n'})
t('two-dirs', 'same', 'T857: the first -I directory that has the file.',
  V + 'use M;\nuse N;\nsay M::f(), N::f();\nsay __FILE__;\n',
  {'a/M.pm': V + 'package M;\nsub f() {\n    return "a ";\n}\nsay __FILE__;\n', 'b/M.pm': V + 'package M;\nsub f() {\n    return "b ";\n}\nsay __FILE__;\n',
   'b/N.pm': V + 'package N;\nsub f() {\n    return "n";\n}\nsay __FILE__;\n'}, incs=['a', 'b'])
t('own-below', 'same', 'A module\'s statements call its own subs and classes, written below them; a sub reads a my not yet run.',
  C + 'use Early;\nsay Early::k();\n',
  {'Early.pm': C + 'package Early;\nsay defined(k()) ? "set" : "undef";\nmy $k = 7;\nsay k();\nsay Thing->new->name;\nsub k() {\n    return $k;\n}\nclass Thing {\n    method name {\n        return "thing";\n    }\n}\n'})

# ---- packages (T853, T854, T865)
t('lexicals', 'same', 'T853: a my at a file\'s top level is the file\'s.',
  V + 'use A;\nuse B;\nmy $x = "main";\nsay $x, " ", A::show(), " ", B::show();\nA::set("a2");\nsay $x, " ", A::show(), " ", B::show();\n',
  {'A.pm': V + 'package A;\nmy $x = "a";\nmy @list = (1, 2);\nsub show() {\n    return $x . scalar(@list);\n}\nsub set($v) {\n    $x = $v;\n    push @list, 3;\n    return;\n}\n',
   'B.pm': V + 'package B;\nmy $x = "b";\nmy @list = (1);\nsub show() {\n    return $x . scalar(@list);\n}\n'})
t('package-line', 'same', 'T854, T865: a main file with a package line; a bare call is the package\'s.',
  C + 'package App;\nsub f() {\n    return "f of " . __PACKAGE__;\n}\nsub g($n) {\n    return $n < 1 ? f() : g($n - 1);\n}\nclass Kk {\n    method m {\n        return App::f() . " in " . __PACKAGE__;\n    }\n}\nsay f();\nsay App::f();\nsay g(3);\nsay Kk->new->m;\nmy $r = \\&f;\nmy $s = \\&App::f;\nsay $r == $s ? "one sub" : "two";\nsay $r->();\nsay __PACKAGE__;\n')
t('package-blocks', 'same', 'T854: package NAME { subs } in any file; a bare call there is that package\'s; a name of two parts.',
  V + 'my $calls = 0;\nsub f() {\n    return "main f";\n}\npackage Q {\n    sub f() {\n        $calls++;\n        return "Q f";\n    }\n    sub g() {\n        return f() . "!";\n    }\n}\npackage R::S {\n    sub f() {\n        return "R::S f " . __PACKAGE__;\n    }\n}\nsay f();\nsay main::f();\nsay Q::f();\nsay Q::g();\nsay R::S::f();\nsay $calls;\nsay __PACKAGE__;\nmy @subs = (\\&f, \\&Q::f, \\&R::S::f);\nsay join ", ", map { $_->() } @subs;\n')
t('package-block-in-module', 'same', 'A module with its package line and a block of another package; the main file names both.',
  V + 'use Shape;\nsay Shape::area(2, 3);\nsay Shape::Util::double(4);\n',
  {'Shape.pm': V + 'package Shape;\nsub area($w, $h) {\n    return Shape::Util::double($w * $h) / 2;\n}\npackage Shape::Util {\n    sub double($n) {\n        return $n * 2;\n    }\n}\n'})
t('package-word', 'same', 'T875: __PACKAGE__ before => and alone in a subscript is the string; in a string it is not read.',
  V + 'package App;\nmy %h = (__PACKAGE__ => 1, App => 2);\nsay join ",", sort keys %h;\nsay $h{__PACKAGE__};\nsay $h{+__PACKAGE__};\nsay "__PACKAGE__";\nsay __PACKAGE__ . "::x";\nsay length __PACKAGE__;\n')

# ---- classes and roles across files (T859, T864)
t('classes', 'same', 'Classes across files: a parent in another file, a class method, isa, a field\'s default that reads its file\'s my.',
  C + 'use Animal;\nuse Dog;\nmy $d = Dog->new(name => "Rex");\nsay $d->speak;\nsay $d isa Animal ? "isa Animal" : "not";\nsay Dog->kind;\nsay ref $d;\nsay Animal->new(name => "It")->speak;\nsay Animal::Count::made();\n',
  {'Animal.pm': C + 'my $made = 0;\npackage Animal::Count {\n    sub made() {\n        return $made;\n    }\n}\nclass Animal::Base {\n    field $id = ++$made;\n    method id {\n        return $id;\n    }\n}\nclass Animal :isa(Animal::Base) {\n    field $name :param :reader;\n    method speak {\n        return $name . " makes a sound (" . $self->id . ")";\n    }\n    sub kind($class) {\n        return "animal " . $class;\n    }\n}\n',
   'Dog.pm': C + 'use Animal;\nclass Dog :isa(Animal) {\n    method speak {\n        return $self->name . " barks (" . $self->id . ")";\n    }\n}\n'})
t('roles', 'same', 'T864: a role\'s method in a class of another file keeps its own file\'s variables, package, names and lines.',
  C + 'use Counted;\nmy $count = 5;\nclass Thing :does(Counted) {\n    method mine {\n        return $count;\n    }\n}\nmy $t = Thing->new;\nsay $t->tick;\nsay $t->tick;\nsay $t->mine;\nsay $t->where;\nsay $t->help;\nsay $t->start;\nsay $t does Counted ? "does" : "does not";\n',
  {'Helper.pm': V + 'package Helper;\nsub name() {\n    return "helper of " . __PACKAGE__;\n}\n',
   'Counted.pm': C + 'use Helper;\nmy $count = 100;\nrole Counted {\n    field $start = $count;\n    method tick {\n        $count = $count + 1;\n        return $count;\n    }\n    method where {\n        return __PACKAGE__ . " " . __FILE__ . " " . __LINE__;\n    }\n    method help {\n        return Helper::name();\n    }\n    method start {\n        return $start;\n    }\n}\n'}, roles=True)
t('role-dies', 'dies', 'T864: a die in a role\'s method names the role\'s file.',
  C + 'use Boom;\nclass Thing :does(Boom) { }\nsay "before";\nThing->new->boom;\n',
  {'Boom.pm': C + 'role Boom {\n    method boom {\n        die "boom";\n    }\n}\n'}, roles=True)

# ---- what a module's statements may do (T855, T856, T870, T871, T872)
t('die-nested', 'dies', 'T855: a die out of a module\'s statements, and two lines for each use on the way in.',
  V + 'use Out;\nsay "never";\n', {'Out.pm': V + 'package Out;\nuse In;\nsay "nor this";\n', 'In.pm': V + 'package In;\nsay "In body";\ndie "boom" if 1;\n'})
t('die-newline', 'dies', 'T855: the same with a newline at the message\'s end.',
  V + 'use Out;\n', {'Out.pm': V + 'package Out;\nuse In;\n', 'In.pm': V + 'package In;\ndie "boom\\n";\n'})
t('die-stdin', 'dies', 'T870: once a line of STDIN was read, every line of the tail names it.',
  V + 'use Mid;\n', {'Mid.pm': V + 'package Mid;\nuse Reads;\n', 'Reads.pm': V + 'package Reads;\nmy $line = <STDIN>;\ndie "boom";\n'}, headers=('stdin: a\\nb\\n',))
t('die-stdin-newline', 'dies', 'T870: and when the message ends in a newline, the tail names it still.',
  V + 'use Reads;\n', {'Reads.pm': V + 'package Reads;\nmy $line = <STDIN>;\nmy $more = <STDIN>;\ndie "bad input\\n";\n'}, headers=('stdin: a\\nb\\n',))
t('die-use-lines', 'dies', 'T870: the tail names the line of the use\'s semicolon.',
  V + 'use\n  Empty\n\n  ;\nsay "never";\n', {'Empty.pm': V + 'die "empty";\n'})
t('die-second-path', 'dies', 'The tail is the first use\'s that reaches the module, depth first.',
  V + 'use A;\nuse B;\n', {'A.pm': V + 'package A;\nuse B;\n', 'B.pm': V + 'package B;\ndie "b";\n'})
t('die-in-sub', 'dies', 'A die in a module\'s sub, called from the main file\'s statements, has no tail; and one caught as a module loads has none.',
  V + 'use M;\nsay "main";\nM::f();\n', {'M.pm': V + 'package M;\ntry {\n    die "caught\\n";\n}\ncatch ($e) {\n    print "M: $e";\n}\nsub f() {\n    die "from f";\n}\n'})
t('die-called-module', 'dies', 'A die in a sub of an inner module, called from an outer one\'s statements: the outer use\'s tail.',
  V + 'use Outer;\n', {'Outer.pm': V + 'package Outer;\nuse Inner;\nsay "outer";\nInner::f();\n', 'Inner.pm': V + 'package Inner;\nsub f() {\n    die "inner f";\n}\n'})
t('warn-file-line', 'warns', 'T856: a warn at a module\'s top level names the module\'s file.',
  V + 'use In;\nwarn "main";\n', {'In.pm': V + 'package In;\nwarn "w";\nsay __FILE__, " ", __LINE__;\nsub w() {\n    warn "in w";\n    return;\n}\nw();\n'})
t('exit', 'same', 'T856: exit in a module\'s statements exits.',
  V + 'use In;\nsay "never";\n', {'In.pm': V + 'package In;\nsay "In";\nexit 3;\n'})
t('one', 'same', 'T871: a module\'s last 1; does nothing; a module of statements and classes has no package line.',
  C + 'use One;\nuse Plain;\nsay One::f();\nsay Plain::Thing->new->name;\n',
  {'One.pm': V + 'package One;\nsub f() {\n    return "one";\n}\n1;\n', 'Plain.pm': C + 'say "Plain";\nclass Plain::Thing {\n    method name {\n        return "thing";\n    }\n}\n\n1;\n'})
t('handles-let-go', 'same', 'T872: a module\'s variables that no sub names end with its statements, and a handle one held is closed: what it wrote is there to read.',
  V + 'use Setup;\nopen(my $fh, "<", "made.txt");\nmy $l = <$fh>;\nclose($fh);\nprint $l;\nsay Setup::kept();\n',
  {'Setup.pm': V + 'package Setup;\nopen(my $in, "<", "in.txt");\nmy $first = <$in>;\nclose($in);\nopen(my $out, ">", "made.txt");\nprint {$out} "written by Setup\\n";\nmy $kept = "kept: $first";\nsub kept() {\n    return $kept;\n}\n'},
  headers=('file: in.txt=one\\ntwo\\n',))
t('use-open', 'same', 'D345, T862: use open in every file, above its first use of a module.',
  V + 'use utf8;\n' + OPEN + 'use Loud;\nsay "main: é";\n', {'Loud.pm': V + 'use utf8;\n' + OPEN + 'package Loud;\nsay "Loud: é";\n'})
t('fault-in-module', 'fault', 'A fault in a module\'s statements names the module\'s file, and has no tail.',
  V + 'use Bad;\nsay "never";\n', {'Bad.pm': V + 'package Bad;\nsay "Bad";\nmy @a = (1, 2);\nmy $r = \\@a;\nsay $r + 1;\n'},
  expected='Bad\nfault: a reference where a number is wanted at t/{n}-mod-fault-in-module.lib/Bad.pm line 6.\nexit: 1\n')
t('fault-in-sub', 'fault', 'A fault in a module\'s sub, called from the main file, names the module\'s file and line.',
  V + 'use Bad;\nsay "main";\nsay Bad::f([1]);\n', {'Bad.pm': V + 'package Bad;\nsub f($r) {\n    return $r + 1;\n}\n'},
  expected='main\nfault: a reference where a number is wanted at t/{n}-mod-fault-in-sub.lib/Bad.pm line 4.\nexit: 1\n')

# ---- refused: the use line (D344, T849, T851)
MOD = {'M.pm': V + 'package M;\nsub f() {\n    return 1;\n}\n'}
r('use-below', 'perl loads M before the first statement (T849).', V + 'say "first";\nuse M;\n', 'use M', 'use M below a statement: perl loads the module before the first statement of the file wherever the line stands (T849); it goes at the top, with the pragmas (D344)', MOD)
r('use-in-block', 'perl loads M though the block never runs (T849).', V + 'if (0) {\n    use M;\n}\n', 'use M', 'use M in a block: perl loads the module as it compiles the line, whether or not the block ever runs (T849); it stands at the top of the file (D344)', MOD)
r('use-list', 'perl calls M->import with the list: nothing here, M having none.', V + 'use M qw(f);\n', 'qw', "use M and 'qw(f)': a list of imports, an empty one or a version is not in the language (D344; imports are step 18d): use M;", MOD)
r('use-empty-list', 'perl loads M and imports nothing.', V + 'use M ();\n', '(', "use M and '(': a list of imports, an empty one or a version is not in the language (D344; imports are step 18d): use M;", MOD)
r('use-version', 'perl dies (T851): M does not define $M::VERSION--version check failed.', V + 'use M 1.0;\n', '1.0', 'use M and 1.0: a list of imports, an empty one or a version is not in the language (D344; imports are step 18d): use M;', MOD)
r('use-missing', "perl dies (T847): Can't locate Nope.pm in @INC.", V + 'use M;\nuse Nope;\n', 'Nope', "'use Nope' is not in the language: no Nope.pm under -I t/{n}-mod-use-missing.lib; a module is a file of the program's own (D344), and perl's are not in the language", MOD)
r('use-no-inc', "perl dies (T847): Can't locate M.pm in @INC, which has no '.'.", V + 'use M;\n', 'M', "'use M' is not in the language: no M.pm under any -I directory, none being given; a module is a file of the program's own (D344), and perl's are not in the language", incs=[])
r('use-warned', 'The oracle\'s own module, which its marked run loads.', V + 'use Warned;\n', 'Warned', "use Warned: the name is the oracle's own, for the module that marks perl's warnings", {'Warned.pm': V})
r('use-cycle', 'perl runs B\'s statements before A\'s subs exist (T858).', V + 'use A;\n', 'A', 'use A: a cycle, A uses B uses A; perl runs one file\'s statements before the other\'s subs exist (D344, T858)',
  {'A.pm': V + 'package A;\nuse B;\nsub f() {\n    return 1;\n}\n', 'B.pm': V + 'package B;\nuse A;\nsub g() {\n    return A::f();\n}\n'}, where='B.pm')
r('use-itself', 'perl takes it: the file is in %INC as it loads.', V + 'use A;\n', 'A', 'use A: a cycle, A uses A; perl runs one file\'s statements before the other\'s subs exist (D344, T858)', {'A.pm': V + 'package A;\nuse A;\n'}, where='A.pm', nth=2)
r('use-pmc', 'perl runs M.pmc in M.pm\'s place (T866).', V + 'use M;\n', 'M', 'use M: t/{n}-mod-use-pmc.lib/M.pmc is there, and perl loads a .pmc in the .pm\'s place (T866)', MOD, extra={'M.pmc': V + 'say "the pmc";\n'})
r('use-not-utf8', 'perl reads the bytes as they are.', V + 'use M;\n', '\xff', 'a byte that is not UTF-8', {'M.pm': (V + 'package M;\n# \xff\n').encode('latin-1')}, where='M.pm')

# ---- refused: what a file may name (D344.3, T850, T858, T859)
AB = {'A.pm': V + 'package A;\nuse B;\nsub f() {\n    return B::g();\n}\n', 'B.pm': C + 'package B;\nsub g() {\n    return 1;\n}\nclass Base {\n    method hi {\n        return "hi";\n    }\n}\nrole Rr {\n    method r {\n        return "r";\n    }\n}\n'}
NOTUSED = "{0}: it is declared in t/{{n}}-mod-{1}.lib/B.pm, which the main file does not use itself; a file names what it and the files it uses declare (D344): say the use at its top"
r('unseen-sub', 'perl calls it: B was loaded by A.', V + 'use A;\nsay B::g();\n', 'B::g', NOTUSED.format('B::g(...)', 'unseen-sub'), AB)
r('unseen-subref', 'perl takes it: B was loaded by A.', V + 'use A;\nmy $r = \\&B::g;\n', '\\&', NOTUSED.format('\\&B::g', 'unseen-subref'), AB)
r('unseen-new', 'perl makes one: B was loaded by A.', C + 'use A;\nmy $o = Base->new;\n', 'Base', NOTUSED.format('Base->new', 'unseen-new'), AB)
r('unseen-isa-attribute', 'perl takes it; with no file loaded it would load Base.pm (T859).', C + 'use A;\nclass Kid :isa(Base) { }\n', 'Base', NOTUSED.format(':isa(Base)', 'unseen-isa-attribute'), AB)
r('unseen-does', 'the roles perl takes it.', C + 'use A;\nclass Kid :does(Rr) { }\n', 'Rr', NOTUSED.format(':does(Rr)', 'unseen-does'), AB)
r('unseen-isa', 'perl answers it.', C + 'use A;\nmy $x = 1;\nsay $x isa Base ? 1 : 0;\n', 'isa Base', NOTUSED.format('isa Base', 'unseen-isa'), AB)
r('module-names-main', "perl dies as M loads (T850): Undefined subroutine &main::helper.", V + 'use M;\nsub helper() {\n    return "h";\n}\n', 'main::helper', "main::helper: a module does not name the main file's subs (D344): perl has not compiled them when the module's statements run (T850)",
  {'M.pm': V + 'package M;\nsub m1() {\n    return main::helper();\n}\n'}, where='M.pm')
r('module-bare-main', "perl dies when it is called: Undefined subroutine &main::helper, the module having no package.", V + 'use M;\nsub helper() {\n    return "h";\n}\n', 'helper', 'helper(...): it is declared in t/{n}-mod-module-bare-main.pl, which t/{n}-mod-module-bare-main.lib/M.pm does not use itself; a file names what it and the files it uses declare (D344): and no module names the main file\'s (T850)',
  {'M.pm': V + 'say helper();\n'}, where='M.pm')

# ---- refused: packages (D344, T852, T853, T854, T865, T873, T874)
r('package-not-the-file', "perl takes it (T852): the subs are Other's, and Util::f is undefined.", V + 'use Util;\n', 'Other', 'package Other in t/{n}-mod-package-not-the-file.lib/Util.pm: the file is loaded as Util, and its package line says that name or is not there (D344, T852)', {'Util.pm': V + 'package Other;\nsub f() {\n    return 1;\n}\n'}, where='Util.pm')
r('module-sub-no-package', "perl makes it main's f (T853).", V + 'use Np;\n', 'f', 'sub f in a module with no package line: perl makes it a sub of main (T853); say package Np; at the top (D344)', {'Np.pm': V + 'sub f() {\n    return 1;\n}\n'}, where='Np.pm')
r('package-twice', 'perl switches from there.', V + 'package A;\npackage B;\n', 'package', 'a second package line: a file has one package, and a package NAME { ... } block says the rest (D344)', nth=2)
r('package-below', 'perl switches from there.', V + 'say 1;\npackage A;\n', 'package', 'package A below a statement: a file\'s package line stands at the top, with the pragmas, and names every sub of the file (D344); package A { ... } holds subs anywhere')
r('package-main', 'perl takes it.', V + 'package main;\n', 'main', "package main: the subs of a file with no package line are main's already, and no file takes the name (D344, T873)")
r('package-main-block', "perl puts the subs in main (T873).", V + 'package main {\n    sub helper() {\n        return 1;\n    }\n}\n', 'main', "package main: the subs of a file with no package line are main's already, and no file takes the name (D344, T873)")
r('package-lower', 'perl takes it.', V + 'package lower;\n', 'lower', "package lower: every part of a package's name begins with a capital letter (D344, as a class's, D178): perl takes other names for its own words and pragmas")
r('package-held', "perl puts the sub where every object finds it (T873).", V + 'package UNIVERSAL {\n    sub describe($self) {\n        return "any";\n    }\n}\n', 'UNIVERSAL', "package UNIVERSAL: perl holds the package UNIVERSAL by the end of the preamble, and a sub put in it is put in perl's own (T873)")
r('package-again', 'perl joins the two.', V + 'package A {\n    sub f() {\n        return 1;\n    }\n}\npackage A {\n    sub g() {\n        return 2;\n    }\n}\n', 'A', 'package A again: a package is declared once in the program, by one package line or one block (D344)', nth=2)
r('package-again-across', 'perl joins the two.', V + 'use A;\npackage A {\n    sub g() {\n        return 2;\n    }\n}\n', 'A', 'package A again: a package is declared once in the program, by one package line or one block (D344)', {'A.pm': V + 'package A;\nsub f() {\n    return 1;\n}\n'}, nth=2)
r('package-and-class', 'perl makes them one.', C + 'package A {\n    sub f() {\n        return 1;\n    }\n}\nclass A { }\n', 'A {', 'class A and a package of the same name: perl makes them one, the package\'s subs the class\'s (D344); a name is declared once', nth=2)
r('package-block-statement', 'perl runs it there.', V + 'package A {\n    say 1;\n}\n', 'say', "'say' in package A { ... }: the block holds subs and nothing else (D344)")
r('package-block-my', 'perl runs it there.', V + 'package A {\n    my $x = 1;\n}\n', 'my', "'my' in package A { ... }: the block holds subs and nothing else (D344)")
r('package-in-block', 'perl takes it.', V + '{\n    package A;\n}\n', 'package', 'package in a block: a package line stands at the top of the file, and a package NAME { ... } block at its top level')
r('package-version', 'perl takes it.', V + 'package A 1.0;\n', '1.0', "after package A comes ';' or its block, found 1.0: a version is not in the language")
r('sub-twice-in-package', 'perl warns: Subroutine f redefined (T852).', V + 'package A {\n    sub f() {\n        return 1;\n    }\n    sub f() {\n        return 2;\n    }\n}\n', 'f', 'a second sub called A::f: perl warns that it is redefined, and takes this one', nth=2)
r('sub-whole-name', 'perl takes it (T734).', V + 'sub A::f() {\n    return 1;\n}\n', 'A::f', 'sub A::f: a sub of another package is not in the language (D19): a sub has a plain name, and its package is the file\'s package line\'s or the package NAME { } block it stands in')
r('main-with-package-line', "perl dies (T865): Undefined subroutine &main::f.", V + 'package App;\nsub f() {\n    return 1;\n}\nsay main::f();\n', 'main::f', 'main::f: this file\'s subs are App\'s, by its package line, and perl dies "Undefined subroutine &main::f" (T865); write App::f')
r('bare-not-in-package', "perl dies at the call (T854): Undefined subroutine &Q::helper.", V + 'package Q;\nsay helper();\n', 'helper', 'package Q has no sub called helper: perl dies "Undefined subroutine &Q::helper" at the call (T854)')
r('bare-in-block-is-mains', "perl dies at the call (T854): Undefined subroutine &Q::helper.", V + 'sub helper() {\n    return 1;\n}\npackage Q {\n    sub g() {\n        return helper();\n    }\n}\n', 'helper', 'package Q has no sub called helper: perl dies "Undefined subroutine &Q::helper" at the call (T854)', nth=2)
r('no-such-package', "perl dies at the call: Undefined subroutine &Nope::f.", V + 'say Nope::f();\n', 'Nope::f', 'Nope::f(...): the program has no package Nope (D344): a sub of another package is one of a package line or a package Nope { ... } block of this file or of a file it uses')
r('no-brackets', 'perl calls it (T854).', V + 'package Q {\n    sub f() {\n        return 1;\n    }\n}\nsay Q::f;\n', 'Q::f', "'Q::f' is not in the language; a call of a sub of the program's has brackets: Q::f(...)", nth=1)
r('arrow-on-package', 'perl calls it with "Q" first (T854): Too many arguments.', V + 'package Q {\n    sub f() {\n        return 1;\n    }\n}\nsay Q->f;\n', 'f;', 'Q->f: the program has no class called Q; Q is a package, whose subs are called Q::f(...) (D19, T854)')
r('class-sub-as-function', 'perl calls it with no class first (T874).', C + 'class Shape {\n    sub make($class) {\n        return $class->new;\n    }\n}\nsay Shape::make("Shape");\n', 'Shape::make', 'Shape::make(...): a method or a sub of a class called as a function, which is not in the language (T411, T874); call a method as $obj->make(...) and a class method as Shape->make(...)')
r('sub-and-class-name', "perl calls the sub, and takes what it gives for the class (T861).", C + 'package Geo {\n    sub Point() {\n        return "Other";\n    }\n}\nclass Geo::Point { }\nclass Other { }\n', 'Geo::Point', 'class Geo::Point and a sub of the same name: perl calls the sub, and takes what it gives for the class (T407)')
r('class-bare-call-in-package', "perl looks it up in the class's package (T422, T854): Undefined subroutine &Kk::helper.", C + 'package Qq;\nsub helper() {\n    return 1;\n}\nclass Kk {\n    method m {\n        return helper();\n    }\n}\n', 'helper', "helper(...) in a class: perl looks it up in the class's package, Kk::helper, and dies there (D178, T422); write Qq::helper(...)", nth=2)
r('package-arrow', 'perl calls the method on the string.', C + 'class A {\n    sub make($c) {\n        return __PACKAGE__->new;\n    }\n}\n', '__PACKAGE__', '__PACKAGE__->...: write the name, or __CLASS__ for the class of the object; a package has no methods (D19)')

# ---- refused: use open (D345, T862, T863), and a file's own top
r('open-not-in-module', "perl prints a module's character past ASCII as one byte, or the main file's as two (T862).", V + 'use utf8;\n' + OPEN + 'use M;\n', 'use v5.42', "t/{n}-mod-open-not-in-module.lib/M.pm has no use open ':std', ':encoding(UTF-8)'; and t/{n}-mod-open-not-in-module.pl has: every file of a program says it, or none (D345): to perl the layer is on from where the line is compiled, and an open()'s is its own file's (T862, T863)", MOD, where='M.pm')
r('open-not-in-main', "perl turns the layer on for the main file too (T862).", V + 'use M;\n', 'use v5.42', "t/{n}-mod-open-not-in-main.pl has no use open ':std', ':encoding(UTF-8)'; and t/{n}-mod-open-not-in-main.lib/M.pm has: every file of a program says it, or none (D345): to perl the layer is on from where the line is compiled, and an open()'s is its own file's (T862, T863)", {'M.pm': V + OPEN + 'package M;\n'})
r('open-below-use', "perl runs M's statements before the layer is on (T862).", V + 'use M;\n' + OPEN, 'use open', 'use open below use M: perl runs the module\'s statements before the layer is on (T862); put it above the first use of a module (D345)', {'M.pm': V + OPEN + 'package M;\n'})
r('module-no-version', 'perl reads it as another language (T851).', V + 'use M;\n', 'package', "a file of the program begins 'use v5.42;', a module as the main file does (D16, T851)", {'M.pm': 'package M;\nsub f {\n    return 1;\n}\n1;\n'}, where='M.pm')
r('module-class-no-experimental', 'perl does not compile it (T863): the pragma is the main file\'s alone.', C + 'use M;\n', 'class', "class needs use experimental 'class'; at the top, with the pragmas: perl 5.42 does not compile it without", {'M.pm': V + 'class M { }\n'}, where='M.pm')
r('module-one-not-last', "perl warns of no 1; there; the language takes the last alone (T871).", V + 'use M;\n', '1;', 'this statement only has a value, and nothing is done with it: perl warns that it is useless', {'M.pm': V + 'package M;\n1;\nsay "x";\n'}, where='M.pm')
r('module-zero', 'perl takes it, under use v5.42 (T871).', V + 'use M;\n', '0;', 'this statement only has a value, and nothing is done with it: perl warns that it is useless', {'M.pm': V + 'package M;\n0;\n'}, where='M.pm')

# ---- refused: the -I directory (T866 to T869)
r('inc-dot-slash', "perl names the module's file lib/M.pm (T869).", V + 'use M;\n', 'use v5.42', "-I ./t/{n}-mod-inc-dot-slash.lib: perl names a module's file by another spelling of this directory (T869); name it with no leading ./ and no trailing slash, and not as .", MOD, incs=['./'], nth=0)
r('inc-trailing-slash', "perl names the module's file without the slash (T869).", V + 'use M;\n', 'use v5.42', "-I t/{n}-mod-inc-trailing-slash.lib/: perl names a module's file by another spelling of this directory (T869); name it with no leading ./ and no trailing slash, and not as .", MOD, incs=['/'], nth=0)
r('inc-not-a-directory', 'perl passes over it.', V + 'say 1;\n', 'use v5.42', '-I t/{n}-mod-inc-not-a-directory.lib/nope: not a directory', MOD, incs=['nope'], nth=0)
r('inc-version-directory', 'perl searches lib/5.42.0 before lib (T867).', V + 'use M;\n', 'use v5.42', '-I t/{n}-mod-inc-version-directory.lib: it holds a directory 5.42.0, named as perl names a version\'s or a machine\'s, which perl searches before t/{n}-mod-inc-version-directory.lib itself (T867)', MOD, extra={'5.42.0/M.pm': V + 'package M;\n'}, nth=0)
r('inc-arch-directory', 'perl searches lib/x86_64-linux before lib (T867).', V + 'use M;\n', 'use v5.42', '-I t/{n}-mod-inc-arch-directory.lib: it holds a directory x86_64-linux, named as perl names a version\'s or a machine\'s, which perl searches before t/{n}-mod-inc-arch-directory.lib itself (T867)', MOD, extra={'x86_64-linux/M.pm': V + 'package M;\n'}, nth=0)
r('inc-preamble-file', "perl loads the program's open.pm for its own (T868).", V + 'say 1;\n', 'use v5.42', "-I t/{n}-mod-inc-preamble-file.lib: it holds t/{n}-mod-inc-preamble-file.lib/Open.pm, and perl's own preamble loads open.pm, looking under -I first (T868)", extra={'Open.pm': V}, nth=0)
r('inc-preamble-nested', "perl loads the program's warnings/register.pm for its own (T868).", V + 'say 1;\n', 'use v5.42', "-I t/{n}-mod-inc-preamble-nested.lib: it holds t/{n}-mod-inc-preamble-nested.lib/Warnings/register.pm, and perl's own preamble loads warnings/register.pm, looking under -I first (T868)", extra={'Warnings/register.pm': V}, nth=0)

# ---- added as the step was built: one @ARGV and %ENV for the program;
# closures and references across files; a class with a package beside it
t('argv', 'same', 'One @ARGV and one %ENV for every file: a module changes it before the main file reads it.',
  V + 'use Args;\nsay scalar(@ARGV), " ", $ARGV[0];\npush @ARGV, "c";\nsay Args::count();\nsay Args::home() eq $ENV{HOME} ? "same env" : "different";\n',
  {'Args.pm': V + 'package Args;\nsay "module sees ", scalar(@ARGV);\nshift @ARGV;\nsub count() {\n    return scalar(@ARGV);\n}\nsub home() {\n    return $ENV{HOME};\n}\n'},
  headers=('args: a b', 'env: HOME=/h'))
t('closures', 'same', 'Closures made as a module loads, over its own variable; a reference to a module\'s sub; its sort and map blocks.',
  V + 'use Fn;\nmy @fs = Fn::makers();\nsay $_->() for @fs;\nsay $_->() for @fs;\nmy $r = Fn::ref_of();\nsay $r->(3);\nsay $r == \\&Fn::twice ? "the same sub" : "another";\nsay join ",", Fn::sorted(3, 1, 2);\nsay join ",", map { Fn::twice($_) } 1 .. 3;\n',
  {'Fn.pm': V + 'package Fn;\nmy $n = 10;\nmy @made = map { my $k = $_; sub { $n = $n + $k; return $n; } } 1 .. 2;\nsub makers() {\n    return @made;\n}\nsub twice($x) {\n    return $x * 2;\n}\nsub ref_of() {\n    return \\&twice;\n}\nsub sorted(@l) {\n    return sort { $a <=> $b } @l;\n}\n'})
t('stack', 'same', 'A class and a package block in one module, the block\'s sub reading the file\'s variable an ADJUST counts in; a die caught in the main file.',
  C + 'use Stack;\nmy $s = Stack->new;\n$s->push(1);\n$s->push(2);\nsay $s->pop;\nsay $s->size;\nsay Stack::Util::describe($s);\nmy $t = Stack->of(7, 8, 9);\nsay $t->size;\ntry {\n    Stack->new->pop;\n}\ncatch ($e) {\n    print "caught: $e";\n}\n',
  {'Stack.pm': C + 'my $made = 0;\npackage Stack::Util {\n    sub describe($s) {\n        return "stack of " . $s->size . " (" . $made . " made)";\n    }\n}\nclass Stack {\n    field @items;\n    ADJUST {\n        $made++;\n    }\n    method push($x) {\n        push @items, $x;\n        return;\n    }\n    method pop() {\n        die "empty stack\\n" unless @items;\n        return pop @items;\n    }\n    method size() {\n        return scalar @items;\n    }\n    sub of($class, @xs) {\n        my $s = $class->new;\n        $s->push($_) for @xs;\n        return $s;\n    }\n}\n'})
r('module-undeclared', 'perl does not compile the module: Global symbol "$undeclared" requires explicit package name.', V + 'use M;\n', '$undeclared', '$undeclared is not declared: my $undeclared', {'M.pm': V + 'package M;\nsub f() {\n    return $undeclared;\n}\n'}, where='M.pm')
r('module-other-file-my', 'perl does not compile the module: a my of the main file is not the module\'s (T853).', V + 'use M;\nmy $shared = 1;\n', '$shared', '$shared is not declared: my $shared', {'M.pm': V + 'package M;\nsub f() {\n    return $shared;\n}\n'}, where='M.pm')
r('main-other-file-my', 'perl does not compile it: a my of a module is not the main file\'s (T853).', V + 'use M;\nsay $shared;\n', '$shared', '$shared is not declared: my $shared', {'M.pm': V + 'package M;\nmy $shared = 1;\n'})
t('fault-tail-handle', 'fault', 'T870: a die out of a module while a file\'s handle that gave a line lives: perl\'s tail names the handle, which a collector cannot know (D279).',
  V + 'use Kept;\n', {'Kept.pm': V + 'package Kept;\nopen(my $fh, "<", "in.txt");\nmy $l = <$fh>;\nsub fh() {\n    return $fh;\n}\nsay "read";\ndie "bad\\n";\n'},
  headers=('file: in.txt=one\\ntwo\\n',), expected='read\nfault: a die out of a module\'s statements while a file a line was read from is open at t/{n}-mod-fault-tail-handle.lib/Kept.pm line 9.\nexit: 1\n')
t('package-line-and-block', 'same', 'A package line and a block of another package: after the block, a sub and a bare call are the file\'s package\'s again.',
  V + 'package App;\nsub name() {\n    return "App";\n}\npackage Q {\n    sub name() {\n        return "Q";\n    }\n}\nsub after() {\n    return name() . " " . __PACKAGE__;\n}\nsay after();\nsay App::after();\nsay name(), " ", Q::name();\n')
r('main-one-last', 'perl takes it in silence; the language takes a last 1; in a module alone (T871).', V + 'say 1;\n1;\n', '1;', 'this statement only has a value, and nothing is done with it: perl warns that it is useless', nth=2)

# ---- added for the review of the build (T876 to T878)
r('package-sub-named-as-class', "perl calls the sub for the bare name in its package: Kk->new makes an Other (T876).", C + 'package Mm;\nclass Kk { }\nclass Other { }\nsub Kk() {\n    return "Other";\n}\nsay ref(Kk->new);\n', 'Kk', 'sub Kk in package Mm and a class called Kk: in the package perl calls the sub for the bare name, and takes what it gives for the class (T407, T876)', nth=2)
r('block-sub-named-as-class', "perl calls the sub for the bare name in the block (T876).", C + 'class Kk { }\nclass Other { }\npackage Pp {\n    sub Kk() {\n        return "Other";\n    }\n    sub mk() {\n        return Kk->new;\n    }\n}\n', 'Kk', 'sub Kk in package Pp and a class called Kk: in the package perl calls the sub for the bare name, and takes what it gives for the class (T407, T876)', nth=2)
r('package-sub-named-as-role', "the roles perl calls the sub for the name after does (T876).", C + 'package Mm;\nrole Rr { }\nrole Qq { }\nclass Kk :does(Rr) { }\nsub Rr() {\n    return "Qq";\n}\n', 'Rr', 'sub Rr in package Mm and a role called Rr: in the package perl calls the sub for the bare name, and takes what it gives for the role (T407, T876)', nth=3)
r('module-sub-named-as-class', "perl calls the sub for the bare name in the module's package (T876).", C + 'use Mm;\n', 'Kk', 'sub Kk in package Mm and a class called Kk: in the package perl calls the sub for the bare name, and takes what it gives for the class (T407, T876)',
  {'Mm.pm': C + 'package Mm;\nuse Kk;\nsub Kk() {\n    return "Other";\n}\nsub mk() {\n    return Kk->new;\n}\n', 'Kk.pm': C + 'class Kk { }\nclass Other { }\n'}, where='Mm.pm', nth=2)
r('inc-preamble-pmc', "perl runs the program's strict.pmc for its own strict.pm (T877).", V + 'say 1;\n', 'use v5.42', "-I t/{n}-mod-inc-preamble-pmc.lib: it holds t/{n}-mod-inc-preamble-pmc.lib/strict.pmc, and perl's own preamble loads strict.pm, looking under -I first (T868)", extra={'strict.pmc': '1;\n'}, nth=0)
r('inc-preamble-tried', "perl's Encode::Config tries Encode::ConfigLocal, and finds the program's (T877).", V + 'say 1;\n', 'use v5.42', "-I t/{n}-mod-inc-preamble-tried.lib: it holds t/{n}-mod-inc-preamble-tried.lib/Encode/ConfigLocal.pm, and perl's own preamble loads Encode/ConfigLocal.pm, looking under -I first (T868)", extra={'Encode/ConfigLocal.pm': '1;\n'}, nth=0)
r('module-return', "perl ends the module's statements there, and goes on (T875).", V + 'use M;\n', 'return', "return outside a sub: in a module perl ends the file's statements there (T875), which the language does not do", {'M.pm': V + 'package M;\nsay "z";\nreturn;\n'}, where='M.pm')

# ---- found by the fuzzer of modules (T879)
r('package-word-no-package-line', "perl compiles the module in the package of the use that loads it: App (T879).", V + 'package App;\nuse Bare;\n', '__PACKAGE__', '__PACKAGE__ in a module with no package line: perl compiles the file in the package of the use that loads it, so the name is the using file\'s (T879); say package Bare; at the top, or write the name', {'Bare.pm': V + 'say "Bare: ", __PACKAGE__;\n'}, where='Bare.pm')
t('package-word-in-class-module', 'same', 'T879: in a class, a role or a package block of a module with no package line, __PACKAGE__ is theirs, whatever package uses the module.',
  C + 'package App;\nuse Bare;\nsay Bare->new->where;\nsay Bare::Fn::where();\nsay __PACKAGE__;\n', {'Bare.pm': C + 'class Bare {\n    method where {\n        return __PACKAGE__;\n    }\n}\npackage Bare::Fn {\n    sub where() {\n        return __PACKAGE__;\n    }\n}\n'})

# ---- found by the fuzzer of modules (T880): a role of another file whose
# fields move in the class, and its file's variables
ROLE = {'R.pm': C + 'my $count = 14;\npackage R::Fn {\n    sub count() {\n        return $count;\n    }\n}\nrole R {\n    field $rk = 9;\n    method m($x) {\n        $count = $count + $rk;\n        return $count;\n    }\n    method through($x) {\n        return R::Fn::count() + $rk + $x;\n    }\n}\n'}
MOVED = 'class Thing does role R, of t/{n}-mod-%s.lib/R.pm, after other fields, a parent\'s or another role\'s, and the role reads $count, a variable of its file: the roles perl compiles the role again for the class, where "Variable "$count" is not available", and reads undef (T880); do the role first, or read the variable through a sub of its file'
t('role-fields-first', 'same', 'T880: a role of another file whose fields stand first in the class reads its file\'s variable; the class\'s own fields come after, and so does a second role\'s.',
  C + 'use R;\nrole Q {\n    field $q = 1;\n    method q {\n        return $q;\n    }\n}\nclass Thing :does(R, Q) {\n    field $own = 5;\n    method own {\n        return $own;\n    }\n}\nmy $t = Thing->new;\nsay $t->m(1);\nsay $t->m(1);\nsay $t->through(2);\nsay $t->q + $t->own;\n', ROLE, roles=True)
r('role-fields-after-parent', 'the roles perl warns: Variable "$count" is not available, and the method reads undef (T880).', C + 'use R;\nclass Impl {\n    field $z = 1;\n}\nclass Thing :isa(Impl) :does(R) { }\nsay Thing->new->m(1);\n', 'Thing', MOVED % 'role-fields-after-parent', ROLE)
r('role-fields-after-role', 'the roles perl warns: Variable "$count" is not available (T880).', C + 'use R;\nrole Q {\n    field $q = 1;\n}\nclass Thing :does(Q, R) { }\nsay Thing->new->m(1);\n', 'Thing', MOVED % 'role-fields-after-role', ROLE)
r('role-default-after-parent', 'the roles perl warns: Variable "$count" is not available, and the default is undef (T880).', C + 'use D;\nclass Impl {\n    field $z = 1;\n}\nclass Thing :isa(Impl) :does(D) { }\nsay Thing->new->m;\n', 'Thing', 'class Thing does role D, of t/{n}-mod-role-default-after-parent.lib/D.pm, after other fields, a parent\'s or another role\'s, and the role reads $count, a variable of its file: the roles perl compiles the role again for the class, where "Variable "$count" is not available", and reads undef (T880); do the role first, or read the variable through a sub of its file',
  {'D.pm': C + 'my $count = 14;\nrole D {\n    field $rk = $count;\n    method m {\n        return $rk;\n    }\n}\n'})

def write(first):
    n = first
    for x in T:
        base = f't/{n}-mod-{x["name"]}'
        lib = base + '.lib'
        shutil.rmtree(lib, ignore_errors=True)
        files = {**x['mods'], **x.get('extra', {})}
        for rel, text in files.items():
            os.makedirs(os.path.dirname(f'{lib}/{rel}'), exist_ok=True)
            open(f'{lib}/{rel}', 'wb').write(text if isinstance(text, bytes) else text.encode('utf-8'))
        incs = x['incs']
        # The directories as the header names them: the test's own, or
        # those under it; '/' and './' are a spelling (T869).
        dirs = [lib] if incs is None else [lib + '/' if i == '/' else './' + lib if i == './' else f'{lib}/{i}' for i in incs]
        head = [f'kind: {x["kind"]}'] if x['kind'] != 'same' else []
        if dirs and (files or x['incs'] is not None):
            head.append('inc: ' + ' '.join(dirs))
        head += list(x['headers'])
        program = ''.join(f'# {h}\n' for h in head) + f'# {x["why"]}\n' + x['main']
        open(base + '.pl', 'w', encoding='utf-8').write(program)
        if x['kind'] == 'refused':
            where = base + '.pl' if x['where'] is None else f'{lib}/{x["where"]}'
            text = open(where, 'rb').read().decode('latin-1')
            k = text.index('use v5.42;') if 'use v5.42;' in text else 0
            k -= 1
            for _ in range(max(x['nth'], 1)):
                k = text.index(x['at'], k + 1)
            if x['nth'] == 0:
                k = 0
            line = text.count('\n', 0, k) + 1
            col = len(text[text.rfind('\n', 0, k) + 1:k]) + 1
            if x['nth'] == 0:
                line, col = 1, 1
            open(base + '.expected', 'w', encoding='utf-8').write(f'{where}:{line}:{col}: {x["message"].replace("{n}", str(n))}\nexit: 1\n')
        elif x['expected'] is not None:
            open(base + '.expected', 'w', encoding='utf-8').write(x['expected'].replace('{n}', str(n)))
        n += 1

if __name__ == '__main__':
    if sys.argv[1] == '--perl':
        import tempfile
        for x in T:
            if x['kind'] != 'refused':
                continue
            with tempfile.TemporaryDirectory() as d:
                files = {**x['mods'], **x.get('extra', {})}
                for rel, text in files.items():
                    os.makedirs(os.path.dirname(f'{d}/lib/{rel}'), exist_ok=True)
                    open(f'{d}/lib/{rel}', 'wb').write(text if isinstance(text, bytes) else text.encode('utf-8'))
                open(f'{d}/main.pl', 'w', encoding='utf-8').write(x['main'])
                incs = ['lib'] if x['incs'] is None else ['lib' + ('/' if i == '/' else '') if i in ('/', './') else f'lib/{i}' for i in x['incs']]
                r_ = subprocess.run([os.environ.get('CURLY_PERL_ROLES', '/opt/perl-5.42-roles/bin/perl'), *[f'-I{i}' for i in incs], 'main.pl'], capture_output=True, text=True, timeout=10, cwd=d, errors='replace')
                print(f'{x["name"]}: exit {r_.returncode}; {r_.stdout!r}; {r_.stderr.strip()[:200]!r}')
    else:
        write(int(sys.argv[1]))

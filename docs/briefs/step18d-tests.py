#!/usr/bin/env python3
# Writes step 18d's golden tests (imports, D350) from a table written by
# hand, with step 18a's writer (`step18-tests.py`): each a main file and its
# modules in t/NNNN-mod-NAME.lib. A `same` test's .expected is perl's, run
# with the referee, t/oracle/importer.pm, which t/checks.py loads for a test
# with `:export` in it (`make oracle`); a `refused` test's is worked out
# here from the text the message points at. Nothing here asks the compiler.
# What perl does with each refused program is its comment, from the probes
# of 2026-12-02 and the review (TRAPS T881 on); `--perl` prints each again.
#
#     python3 docs/briefs/step18d-tests.py 6920
import importlib.util
import os
import subprocess
import sys

spec = importlib.util.spec_from_file_location('step18', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'step18-tests.py'))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.T.clear()
t, r, V, C = base.t, base.r, base.V, base.C

TEST = {'Test.pm': V + 'package Test;\nmy $n = 0;\nsub ok :export ($t, $name) {\n    $n++;\n    say $t ? "ok" : "not ok", " $n - $name";\n    return $t;\n}\nsub is :export ($g, $w, $name) {\n    return ok($g eq $w, $name);\n}\nsub hidden ($x) {\n    return "hidden $x";\n}\n1;\n'}
OTHER = {'Other.pm': V + 'package Other;\nsub ok :export ($x) {\n    return "Other::ok $x";\n}\nsub plain () {\n    return 1;\n}\n'}

# ---- what is in
t('import-basic', 'same', 'D350: a sub marked :export, listed on the use, called by its bare name; the whole name still names it, and one not marked.',
  V + 'use Test qw(ok is);\nok(1, "one");\nis("a", "a", "two");\nis("a", "b", "three");\nTest::ok(1, "by its whole name");\nsay Test::hidden(3);\nmy $r = ok(0, "the value of a call");\nsay $r ? "true" : "false";\n', TEST)
t('import-forms', 'same', 'D350: the list as qw, as strings, in brackets, twice over, and an empty one.',
  V + "use Test ('ok', \"is\");\nuse Test qw(ok ok);\nuse Test 'ok';\nuse Test 'ok', 'is',;\nuse Test ();\nuse Test;\nuse Test qw();\nok(1, \"forms\");\nis(2, 2, \"is\");\n", TEST)
t('import-in-class', 'same', 'D350 (T848): an import is seen in a class of the file, in a method and a class method, and is not a method of it.',
  C + 'use Test qw(ok is);\nclass Stack {\n    field @items;\n    method push ($x) {\n        push @items, $x;\n        return $self;\n    }\n    method check ($n) {\n        return is(scalar(@items), $n, "holds $n");\n    }\n    sub make ($class) {\n        ok(1, "in a class method");\n        return $class->new;\n    }\n}\nmy $s = Stack->make;\n$s->push(1)->push(2);\n$s->check(2);\n', TEST)
t('import-in-package', 'same', 'D350: an import is seen in a package block of the file, where a bare name is otherwise the block\'s package\'s.',
  V + 'use Test qw(ok);\npackage Q {\n    sub g () {\n        return ok(1, "from Q::g");\n    }\n}\nQ::g();\nok(1, "and after the block");\n', TEST)
t('import-ref', 'same', 'D350: a reference to an import, called and passed.',
  V + 'use Test qw(ok is);\nmy $f = \\&ok;\n$f->(1, "through a reference");\nsub each_of ($check, @xs) {\n    for my $x (@xs) {\n        $check->($x, $x, "is $x");\n    }\n    return;\n}\neach_of(\\&is, 1, 2);\nmy @r = map { ok($_, "in a map: $_") } 1, 0;\nsay scalar(@r);\n', TEST)
t('import-module-uses', 'same', 'D350: a module imports from another and exports its own; the count is the one Test, whoever calls.',
  V + 'use Check qw(check);\nuse Test qw(ok);\nok(1, "main first");\ncheck(4);\nok(1, "main again");\n',
  {**TEST, 'Check.pm': V + 'package Check;\nuse Test qw(ok is);\nsub check :export ($n) {\n    ok($n > 0, "positive");\n    return is(helper($n), $n * 2, "doubled");\n}\nsub helper ($n) {\n    return $n * 2;\n}\n1;\n'})
t('import-own-call', 'same', 'D350: a module calls its own export by its bare name, above and below it, and the export a sub of its file.',
  V + 'use Ev qw(even);\nsay even(10) ? "even" : "odd";\nsay even(7) ? "even" : "odd";\n',
  {'Ev.pm': V + 'package Ev;\nsub odd ($n) {\n    return $n == 0 ? 0 : even($n - 1);\n}\nsub even :export ($n) {\n    return $n == 0 ? 1 : odd($n - 1);\n}\n1;\n'})
t('import-closure', 'same', 'D350: an export closes over its file\'s variables, and gives back a sub that does.',
  V + 'use Counter qw(counter total);\nmy $c1 = counter(10);\nmy $c2 = counter(100);\nsay $c1->();\nsay $c1->();\nsay $c2->();\nsay total();\n',
  {'Counter.pm': V + 'package Counter;\nmy $made = 0;\nsub counter :export ($from) {\n    $made++;\n    my $n = $from;\n    return sub () {\n        $n++;\n        return $n;\n    };\n}\nsub total :export () {\n    return $made;\n}\n1;\n'})
t('import-nested-name', 'same', 'D350: a module two names deep; the import is its last package\'s sub.',
  V + 'use Geo::Calc qw(area);\nsay area(3, 4);\nsay Geo::Calc::area(1, 1);\n',
  {'Geo/Calc.pm': V + 'package Geo::Calc;\nsub area :export ($w, $h) {\n    return $w * $h;\n}\n1;\n'})
t('import-die', 'dies', 'D350: a die in an import names the module\'s file and line.',
  V + 'use Must qw(must);\nmust(1);\nmust(0);\n',
  {'Must.pm': V + 'package Must;\nsub must :export ($x) {\n    die "must be true" if !$x;\n    return $x;\n}\n1;\n'})
t('import-two-modules', 'same', 'D350: two modules with a sub of one name, one imported and the other called by its whole name.',
  V + 'use Test qw(ok);\nuse Other;\nok(1, "Test\'s");\nsay Other::ok(2);\n', {**TEST, **OTHER})

t('import-module-named-b', 'same', 'T889: a module of the program\'s called B beside an export; the referee loads no B of its own.',
  V + 'use A qw(f);\nsay f(1);\n',
  {'A.pm': V + 'package A;\nuse B;\nsub f :export ($x) {\n    return "A::f " . B::g($x);\n}\n1;\n', 'B.pm': V + 'package B;\nsub g ($x) {\n    return "B::g $x";\n}\n1;\n'})
t('import-reader-same-name', 'same', 'T881: a :reader of an import\'s name is the class\'s method, and the import the bare call.',
  C + 'use Test qw(ok);\nclass K {\n    field $ok :param :reader;\n    method m {\n        return ok($ok, "the field is true");\n    }\n}\nmy $k = K->new(ok => 1);\n$k->m;\nsay $k->ok;\n', TEST)

# ---- what is refused
r('import-not-marked', 'The referee dies as perl compiles the line: "hidden" is not exported by Test.',
  V + 'use Test qw(ok hidden);\n', 'qw', 'use Test with hidden in its list: sub hidden of Test is not marked :export (D350); mark it, or call it Test::hidden(...)', TEST)
r('import-no-such-sub', 'The referee dies as perl compiles the line: "nope" is not exported by Test.',
  V + "use Test 'ok', 'nope';\n", "'nope'", 'use Test with nope in its list: package Test has no sub called nope (D350)', TEST)
r('import-not-listed', 'perl dies as it runs: Undefined subroutine &main::is called.',
  V + 'use Test qw(ok);\nok(1, "one");\nis(1, 1, "two");\n', 'is(', 'the program has no sub called is', TEST)
r('import-not-passed-on', 'perl dies as it runs: Undefined subroutine &main::ok called; an import is its file\'s alone.',
  V + 'use Check qw(check);\ncheck(1);\nok(1, "not mine");\n', 'ok(', 'the program has no sub called ok',
  {**TEST, 'Check.pm': V + 'package Check;\nuse Test qw(ok);\nsub check :export ($n) {\n    return ok($n, "checked");\n}\n1;\n'})
r('import-sub-same-name', 'T881: perl warns "Subroutine ok redefined", calls this sub for ok(...) in this file, and makes no main::ok.',
  V + 'use Test qw(ok);\nsub ok ($a, $b) {\n    say "mine";\n    return;\n}\nok(1, "which");\n', 'ok', 'sub ok in a file that imports Test::ok: perl takes it for a new body of the import, in this file alone, and makes no sub of the package (D350, T881); one of them has another name', TEST, nth=2)
r('import-method-same-name', 'T881: perl warns "Subroutine ok redefined", and a bare ok(...) in the file is then the method: Cannot invoke method "ok" on a non-instance.',
  C + 'use Test qw(ok);\nclass K {\n    method ok ($x) {\n        return $x;\n    }\n}\n', 'ok', 'method ok in a file that imports Test::ok: perl takes it for a new body of the import, in this file alone, and makes no method of the package (D350, T881); one of them has another name', TEST, nth=2)
r('import-block-sub-same-name', 'T881: perl warns "Subroutine ok redefined", and Q::ok(...) dies: Undefined subroutine &Q::ok called.',
  V + 'use Test qw(ok);\npackage Q {\n    sub ok ($a, $b) {\n        return 1;\n    }\n}\n', 'ok', 'sub ok in a file that imports Test::ok: perl takes it for a new body of the import, in this file alone, and makes no sub of the package (D350, T881); one of them has another name', TEST, nth=2)
r('import-two-of-a-name', 'perl takes the later import, silently.',
  V + 'use Test qw(ok);\nuse Other qw(ok);\nsay ok(1);\n', 'qw', 'ok imported from Other and from Test: perl takes the later one, silently (D350); a name is imported once', {**TEST, **OTHER}, nth=2)
r('import-list-worked-out', 'perl works the list out as it compiles the line: nothing, @ARGV being empty then.',
  V + 'use Test @ARGV;\n', '@ARGV', "use Test and '@ARGV': the names of an import are written out, use Test qw(a b); or use Test 'a', 'b'; perl works any list out as it compiles, and nothing runs then here (D350)", TEST)
r('import-tag', 'The referee dies: ":all" is not exported by Test; Exporter\'s tags are not the language\'s.',
  V + 'use Test qw(:all);\n', 'qw', "use Test with ':all' in its list: an import is a sub's plain name (D350); a sigil, a tag or another package's name is Exporter's, which is not in the language (D19)", TEST)
r('sub-underscore-in-package', 'T888: perl keeps _ in main, and Q::_(2) dies: Undefined subroutine &Q::_ called.',
  V + 'package Q {\n    sub _ ($t) {\n        return "Q::_ $t";\n    }\n}\nsay Q::_(2);\n', '_', "sub _ in package Q: perl keeps the name _ in main, whatever the package, so Q::_(...) dies and every package's _ is one sub (T888)")
r('export-underscore', 'T888: the sub is main\'s, U has no import, and perl warns: Attempt to call undefined import method with arguments ("_") via package "U".',
  V + 'use U qw(_);\nsay _(1);\n', '_', "sub _ in package U: perl keeps the name _ in main, whatever the package, so U::_(...) dies and every package's _ is one sub (T888)",
  {'U.pm': V + 'package U;\nsub _ :export ($t) {\n    return "U::_ $t";\n}\n1;\n'}, where='U.pm')
r('import-class-name', 'T890: perl calls the import for the bare name: Point->new->hi prints Other hi.',
  C + 'use Shapes qw(Point);\nclass Point {\n    method hi {\n        return "Point hi";\n    }\n}\nclass Other {\n    method hi {\n        return "Other hi";\n    }\n}\nsay Point->new->hi;\n', 'Point', 'sub Point in package Shapes and a class called Point: in the package perl calls the sub for the bare name, and takes what it gives for the class (T407, T876)',
  {'Shapes.pm': V + 'package Shapes;\nsub Point :export () {\n    return "Other";\n}\n1;\n'}, where='Shapes.pm')
r('import-main-name', 'perl dies as it runs: Undefined subroutine &main::ok called; nothing is made in the using package.',
  V + 'use Test qw(ok);\nmain::ok(1, "x");\n', 'main::ok', 'the program has no sub called ok', TEST)
r('export-no-blank', 'T882: perl reads ($x) as the attribute\'s argument, and the sub has no signature: Global symbol "$x" requires explicit package name; with no $x in the body, Invalid CODE attribute: export($x).',
  V + 'use Tight qw(f);\n', '(', ":export hard against a bracket: perl reads the signature as the attribute's argument (T882); a blank stands between them, sub f :export (...) { ... }",
  {'Tight.pm': V + 'package Tight;\nsub f :export($x) {\n    return $x;\n}\n1;\n'}, where='Tight.pm')
r('export-main-file', 'Nothing uses the main file; under the referee the attribute is taken and does nothing.',
  V + 'sub f :export ($x) {\n    return $x;\n}\n', 'export', 'sub f :export in the main file: a sub is exported by a module, a file that a use Name; loads (D350)')
r('export-package-block', 'T883: use Two qw(b) asks package Two, which has no b: the referee dies, "b" is not exported by Two.',
  V + 'use Two;\n', 'export', "sub b :export in package Three: use Two qw(b); asks package Two, the file's own by its package line, and perl does not find it in another (D350, T883)",
  {'Two.pm': V + 'package Two;\npackage Three {\n    sub b :export () {\n        return 1;\n    }\n}\n1;\n'}, where='Two.pm')
r('export-in-class', 'In a class perl makes the sub a method as well: Opt->some runs (D350.3).',
  C + 'use Opt;\n', ':', ":export on a sub of a class: an export is a sub of a module's package, and in a class perl makes it a method as well (D350)",
  {'Opt.pm': C + 'class Opt {\n    field $v :param;\n    sub some :export ($class, $v) {\n        return $class->new(v => $v);\n    }\n}\n1;\n'}, where='Opt.pm', nth=2)
r('export-on-method', 'perl with the referee takes it, and an import of it is the method called as a sub.',
  C + 'use Opt;\n', ':', ":export on a method of a class: an export is a sub of a module's package, and in a class perl makes it a method as well (D350)",
  {'Opt.pm': C + 'class Opt {\n    method m :export {\n        return 1;\n    }\n}\n1;\n'}, where='Opt.pm')
r('export-anon', 'perl with the referee: the attribute on a sub with no name, which no list can name.',
  V + 'use An;\n', ':', ':export on a sub with no name: an export is a named sub of a module (D350)',
  {'An.pm': V + 'package An;\nmy $f = sub :export ($x) {\n    return $x;\n};\n1;\n'}, where='An.pm')
r('export-other-attribute', 'perl takes :method, an attribute of its own; the language has :export alone on a sub (D165).',
  V + 'use At;\n', 'method', ':method is not an attribute the language has on a sub: :export (D350, D165)',
  {'At.pm': V + 'package At;\nsub f :method ($x) {\n    return $x;\n}\n1;\n'}, where='At.pm')
r('export-blank-after-colon', 'perl takes ": export" as it takes ":export".',
  V + 'use Sp;\n', ':', "an attribute is written hard against its colon, :export; perl takes ': export' too, and the language does not",
  {'Sp.pm': V + 'package Sp;\nsub f : export ($x) {\n    return $x;\n}\n1;\n'}, where='Sp.pm')
r('import-missing-module', "perl dies (T847): Can't locate Nope.pm in @INC; the module that is not there is what is refused, whatever its list.",
  V + 'use Test;\nuse Nope qw(:all);\n', 'Nope', "'use Nope' is not in the language: no Nope.pm under -I t/{n}-mod-import-missing-module.lib; a module is a file of the program's own (D344), and perl's are not in the language", TEST)

if __name__ == '__main__':
    if sys.argv[1] == '--perl':
        import tempfile
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        for x in base.T:
            if x['kind'] != 'refused':
                continue
            with tempfile.TemporaryDirectory() as d:
                for rel, text in x['mods'].items():
                    os.makedirs(os.path.dirname(f'{d}/lib/{rel}'), exist_ok=True)
                    open(f'{d}/lib/{rel}', 'w', encoding='utf-8').write(text)
                open(f'{d}/main.pl', 'w', encoding='utf-8').write(x['main'])
                r_ = subprocess.run([os.environ.get('CURLY_PERL', 'perl'), '-I' + os.path.join(root, 't', 'oracle'), '-Mimporter', '-Ilib', 'main.pl'], capture_output=True, text=True, timeout=10, cwd=d, errors='replace')
                print(f'{x["name"]}: exit {r_.returncode}; {r_.stdout!r}; {r_.stderr.strip()[:200]!r}')
    else:
        base.write(int(sys.argv[1]))

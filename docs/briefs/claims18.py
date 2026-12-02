# Step 18a's statements about perl, as claims.py's rows: a program of
# several files (D344, D345; TRAPS T847 to T875). claims.py reads it. A row
# gives perl its modules as `files` (a path under the run's directory to
# bytes) and its -I directories as `inc`; the code is the main file's, after
# `use v5.42;`.
#
#     python3 docs/briefs/claims.py T847 T848
def c(id, where, code, **said):
    return (id, where, code, said)

V = b'use v5.42;\n'
C = b"use v5.42;\nuse experimental 'class';\n"
W = 'TRAPS; PLAN 18a'
def lib(**mods):
    """Modules under lib/: `Geo__Point` is lib/Geo/Point.pm."""
    return {'lib/' + k.replace('__', '/') + '.pm': v for k, v in mods.items()}
TAIL = lambda f, n, more='': rf'Compilation failed in require at {f} line {n}{more}\.\nBEGIN failed--compilation aborted at {f} line {n}{more}\.\n'
UTIL = V + b'package Util;\nsay "loading Util";\nmy $count = 0;\nsub twice($x) { $count++; $x * 2 }\nsub count() { $count }\n'

STEP18 = [
    # ---- found proposing step 18a (T847 to T860)
    c('T847', W, 'use Util; say Util::twice(2);', files=lib(Util=UTIL), out='', exit=2, err=r"Can't locate Util\.pm in @INC \(you may need to install the Util module\) \(@INC entries checked: (?!\.)"),
    c('T847-inc', W, 'use Util; say Util::twice(2);', files=lib(Util=UTIL), inc=['lib'], out='loading Util\n4\n'),
    c('T848', W, 'say "main starts";\nuse Geo::Point;\nuse Util;\nsay Util::count(); say Geo::Point->new(x => 3)->pk; say __PACKAGE__;', inc=['lib'],
      files=lib(Util=UTIL, Geo__Point=C + b'use Util;\nsay "loading Geo::Point";\nclass Geo::Point { field $x :param; method pk { Util::twice($x); __PACKAGE__ } }\n'),
      out='loading Util\nloading Geo::Point\nmain starts\n0\nGeo::Point\nmain\n'),
    c('T849', W, 'say "first";\nif (0) { use Util; }\nsay "last";', files=lib(Util=UTIL), inc=['lib'], out='loading Util\nfirst\nlast\n'),
    c('T850', W, 'use M;\nsub helper() { "h" }', inc=['lib'], files=lib(M=V + b'package M;\nsay "M sees helper: ", main::helper();\n'), out='', exit=255, err=r'^Undefined subroutine &main::helper called at lib/M\.pm line 3\.\n' + TAIL('claim.pl', 2)),
    c('T851', W, 'use M; say M::f();', inc=['lib'], files=lib(M=V + b'package M;\nsub f() { "no 1;" }\n'), out='no 1;\n'),
    c('T851-false', W, 'use Z;', inc=['lib'], files=lib(Z=b'package Z;\nsub f { 1 }\n0;\n'), out='', exit=255, err=r'^Z\.pm did not return a true value at claim\.pl line 2\.'),
    c('T851-version', W, 'use M 1.0;', inc=['lib'], files=lib(M=V + b'package M;\n'), out='', exit=255, err=r'^M does not define \$M::VERSION--version check failed at claim\.pl line 2\.'),
    c('T852', W, 'use Util; say Other::f(); say Util::f();', inc=['lib'], files=lib(Util=V + b'package Other;\nsub f() { 1 }\n'), out='1\n', exit=255, err=r'^Undefined subroutine &Util::f called at claim\.pl line 2\.$'),
    c('T852-redefined', W, 'use X; use Y; say X::f();', inc=['lib'], files=lib(X=V + b'package X;\nsub f() { "X.pm" }\n', Y=V + b'package X;\nsub f() { "Y.pm" }\n'), out='Y.pm\n', err=r'^Subroutine f redefined at lib/Y\.pm line 3\.$'),
    c('T853', W, 'use Np; say f(); say main::g(); my $x; say defined $x ? "d" : "u";', inc=['lib'], files=lib(Np=V + b'sub f() { "main\'s f" }\nmy $x = 5;\nsub g() { $x }\n'), out="main's f\n5\nu\n"),
    c('T854', W, 'sub f() { "main f" }\npackage Q;\nsub f() { "Q f" }\nsub g() { f() }\nsay g(); say main::f(); say __PACKAGE__;\npackage R { sub f() { "R f" } say __PACKAGE__; }\nsay __PACKAGE__; say R::f();', out='Q f\nmain f\nQ\nR\nQ\nR f\n'),
    c('T854-class', W, "use experimental 'class';\npackage Qq;\nsub helper() { 1 }\nclass Kk { method m { helper() } }\nKk->new->m;", out='', exit=255, err=r'^Undefined subroutine &Kk::helper called at'),
    c('T854-bare', W, 'package P1 { sub f() { "x" } }\nsay P1::f; say P1::f . "y"; say P1->f;', out='x\nxy\n', exit=255, err=r"^Too many arguments for subroutine 'P1::f' \(got 1; expected 0\)"),
    c('T855', W, 'use Out;\nsay "never";', inc=['lib'], files=lib(Out=V + b'package Out;\nuse In;\n', In=V + b'package In;\nsay "In body";\ndie "boom";\n'), out='In body\n', exit=255,
      err=r'^boom at lib/In\.pm line 4\.\n' + TAIL('lib/Out.pm', 3) + TAIL('claim.pl', 2) + '$'),
    c('T855-newline', W, 'use In;', inc=['lib'], files=lib(In=V + b'package In;\ndie "boom\\n";\n'), out='', exit=255, err=r'^boom\n' + TAIL('claim.pl', 2) + '$'),
    c('T856', W, 'use In;\nsay "never";', inc=['lib'], files=lib(In=V + b'package In;\nwarn "w";\nsay __FILE__, " ", __LINE__;\nexit 3;\n'), out='lib/In.pm 4\n', exit=3, err=r'^w at lib/In\.pm line 3\.\n$'),
    c('T857', W, 'use M; use M; say M::f();', inc=['a', 'b'], files={'a/M.pm': V + b'package M;\nsay "M";\nsub f() { "a" }\n', 'b/M.pm': V + b'package M;\nsub f() { "b" }\n'}, out='M\na\n'),
    c('T858', W, 'use A; say B::g();', inc=['lib'], files=lib(A=V + b'package A;\nuse B;\nsay "A body";\nmy $k = 10;\nsub f() { $k }\n', B=V + b'package B;\nuse A;\nsay "B body; A::f is ", defined(&A::f) ? "defined" : "not defined";\nsub g() { A::f() }\n'), out='B body; A::f is not defined\nA body\n10\n'),
    c('T859', W, "use experimental 'class';\nclass Kid :isa(Base) { }\nsay Kid->new->hi;", inc=['lib'], files=lib(Base=C + b'say "Base loaded";\nclass Base { method hi { "hi" } }\n'), out='Base loaded\nhi\n'),
    c('T860', W, 'use Imp; use Imp ();\nsay "main";', inc=['lib'], files=lib(Imp=V + b'package Imp;\nsub import { say "import: @_" }\n'), out='import: Imp\nmain\n'),
    c('T860-reopen', W, 'use A; use Foo;', inc=['lib'], files=lib(A=C + b'class Foo { }\n', Foo=C + b'class Foo { }\n'), out='', exit=255, err=r'^Cannot reopen existing class "Foo" at lib/Foo\.pm line 3\.'),
    # ---- found by the review of the proposal (T861 to T875)
    c('T861', W, 'use Geo; use Geo::Point; use Other; say Geo::Point->new->hi;', inc=['lib'],
      files=lib(Geo=V + b'package Geo;\nsub Point() { "Other" }\n', Geo__Point=C + b'class Geo::Point { method hi { "Geo::Point hi" } }\n', Other=C + b'class Other { method hi { "Other hi" } }\n'), out='Other hi\n'),
    c('T862', W, "use utf8;\nuse Loud;\nuse open ':std', ':encoding(UTF-8)';\nsay \"main: é\";", inc=['lib'], files=lib(Loud=V + 'use utf8;\nsay "Loud: é";\n'.encode()), outbytes=b'Loud: \xe9\nmain: \xc3\xa9\n'),
    c('T862-before', W, "use utf8;\nuse open ':std', ':encoding(UTF-8)';\nuse Loud;\nsay \"main: é\";", inc=['lib'], files=lib(Loud=V + 'use utf8;\nsay "Loud: é";\n'.encode()), outbytes=b'Loud: \xc3\xa9\nmain: \xc3\xa9\n'),
    c('T863', W, "use utf8;\nuse open ':std', ':encoding(UTF-8)';\nuse Slurp;\nopen(my $out, '>', 'data.txt'); print {$out} \"é\\n\"; close($out);\nsay length(Slurp::first_line('data.txt'));\nopen(my $in, '<', 'data.txt'); my $mine = <$in>; close($in); say length($mine);", inc=['lib'],
      files=lib(Slurp=V + b"package Slurp;\nsub first_line($path) { open(my $fh, '<', $path); my $line = <$fh>; close($fh); return $line; }\n"), out='3\n2\n'),
    c('T863-class', W, 'use NoClass;', inc=['lib'], files=lib(NoClass=V + b'class NoClass { }\n'), out='', exit=255, err=r'syntax error at lib/NoClass\.pm line 2'),
    c('T864', W, "use experimental 'class';\nuse Counted;\nmy $count = 5;\nclass Thing :does(Counted) { method mine { $count } }\nmy $t = Thing->new; say $t->tick; say $t->mine; say $t->where;", inc=['lib'], roles=True,
      files=lib(Counted=C + b'my $count = 100;\nrole Counted {\n    method tick { $count = $count + 1; $count }\n    method where { __PACKAGE__ . " " . __FILE__ . " " . __LINE__ }\n}\n'), out='101\n5\nCounted lib/Counted.pm 6\n'),
    c('T865', W, 'package App;\nsub f() { "f of " . __PACKAGE__ }\nsay f(); say App::f(); say main::f();', out='f of App\nf of App\n', exit=255, err=r'^Undefined subroutine &main::f called at claim\.pl line 4\.$'),
    c('T866', W, 'use Menu;', inc=['lib'], files={'lib/Menu.pm': V + b'say "Menu.pm ", __FILE__;\n', 'lib/Menu.pmc': V + b'say "Menu.pmc ", __FILE__;\n'}, out='Menu.pmc lib/Menu.pm\n'),
    c('T867', W, 'use Menu; say join "|", grep { m{^lib} } @INC;', inc=['lib'], files={'lib/Menu.pm': V + b'say "Menu from lib";\n', 'lib/5.42.0/Menu.pm': V + b'say "Menu from lib/5.42.0";\n'}, out='Menu from lib/5.42.0\nlib/5.42.0|lib\n'),
    c('T868', W, "use utf8;\nuse open ':std', ':encoding(UTF-8)';\nsay \"é\";", inc=['lib'], files={'lib/open.pm': V + b'say "my own open";\n'}, outbytes=b'my own open\n\xe9\n', err=r'^Attempt to call undefined import method with arguments \(":std" \.\.\.\) via package "open"'),
    c('T869', W, 'use Top;', inc=['./lib'], files=lib(Top=V + b'say __FILE__;\n'), out='lib/Top.pm\n'),
    c('T869-slash', W, 'use Top;', inc=['lib/'], files=lib(Top=V + b'say __FILE__;\n'), out='lib/Top.pm\n'),
    c('T869-two-slashes', W, 'use Top;', inc=['lib//'], files=lib(Top=V + b'say __FILE__;\n'), out='lib//Top.pm\n'),
    c('T869-dot', W, 'use Top;', inc=['.'], files={'Top.pm': V + b'say __FILE__;\n'}, out='Top.pm\n'),
    c('T870', W, 'use Mid;', inc=['lib'], stdin=b'a\nb\n', files=lib(Mid=V + b'package Mid;\nuse Reads;\n', Reads=V + b'package Reads;\nmy $line = <STDIN>;\ndie "boom";\n'), out='', exit=255,
      err=r'^boom at lib/Reads\.pm line 4, <STDIN> line 1\.\n' + TAIL('lib/Mid.pm', 3, ', <STDIN> line 1') + TAIL('claim.pl', 2, ', <STDIN> line 1') + '$'),
    c('T870-semicolon', W, 'use\n  Empty\n\n  ;', inc=['lib'], files=lib(Empty=V + b'die "empty";\n'), out='', exit=255, err=r'^empty at lib/Empty\.pm line 2\.\n' + TAIL('claim.pl', 5) + '$'),
    c('T870-errno', W, 'use File;', inc=['lib'], files={**lib(File=V + b'package File;\nopen(my $fh, "<", "in.txt");\nclose($fh);\ndie "boom\\n";\n'), 'in.txt': b'x\n'}, out='', exit=25, err=r'^boom\n' + TAIL('claim.pl', 2) + '$'),
    c('T871', W, 'use One; use Zero; use Str; say "main";\n1;', inc=['lib'], files=lib(One=V + b'say "One";\n1;\n', Zero=V + b'say "Zero";\n0;\n', Str=V + b'say "Str";\n"ok";\n'), out='One\nZero\nStr\nmain\n'),
    c('T871-five', W, 'use Five;', inc=['lib'], files=lib(Five=V + b'5;\nsay "Five";\n'), out='Five\n', err=r'^Useless use of a constant \(5\) in void context at lib/Five\.pm line 2\.$'),
    c('T872', W, 'use Setup;\nwarn "main warns";\nopen(my $fh, "<", "made.txt"); print <$fh>;', inc=['lib'], files={**lib(Setup=V + b'package Setup;\nopen(my $in, "<", "in.txt");\nmy $first = <$in>;\nopen(my $out, ">", "made.txt");\nprint {$out} "written by Setup\\n";\n'), 'in.txt': b'one\n'},
      out='written by Setup\n', err=r'^main warns at claim\.pl line 3\.$'),
    c('T873', W, "use Sneak; use Util;\nsay helper(); say Util->new->hi; say Util->new->describe;", inc=['lib'],
      files=lib(Sneak=V + b'package main { sub helper() { "Sneak\'s helper" } sub Util() { "Other" } }\npackage UNIVERSAL { sub describe($self) { "any object" } }\n', Util=C + b'class Util { method hi { "Util hi" } }\nclass Other { method hi { "Other hi" } }\n'), out="Sneak's helper\nOther hi\nany object\n"),
    c('T874', W, "use experimental 'class';\nclass Other { method name { 'other' } }\nclass Shape { sub make($class) { $class->new } method name { 'shape' } }\nsay Shape::make('Other')->name; say Shape::name(Shape->new);", out='other\nshape\n'),
    c('T875-package-word', W, 'package App;\nmy %h = (__PACKAGE__ => 1); say join ",", keys %h; $h{__PACKAGE__} = 2; say scalar(keys %h); say __PACKAGE__;', out='__PACKAGE__\n1\nApp\n'),
    c('T875-return', W, 'use Early; say "main";', inc=['lib'], files=lib(Early=V + b'say "Early 1";\nreturn;\nsay "Early 2";\n'), out='Early 1\nmain\n'),
]

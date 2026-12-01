#!/usr/bin/env python3
# Writes step 17b's refusal tests from a table written by hand: the program,
# the text the message points at (its column is counted here, from the
# program's own text), and the message. Nothing here asks the compiler.
# What the roles perl (D181, D186, D336) does with each is in its comment,
# from the probes and the review of 17b (TRAPS T799 to T826, each a row of
# briefs/claims17.py); `python3 docs/briefs/step17b-refusals.py --perl`
# prints each again, under $CURLY_PERL_ROLES. Every program has
# `use experimental 'class';` after `use v5.42;`.
#
#     python3 docs/briefs/step17b-refusals.py 4320
import os
import subprocess
import sys
T = []
def r(name, why, body, at, message, nth=1):
    T.append((name, why, body, at, message, nth))

COMPOSE = 'role composition in class C: {}'
FIELDS = "field {0} of {1} beside the field {0} of {2}: a field's name is once in {3} and every role it is made of (D335, T811, T821)"

# ---- the role statement (D333, D174)
r('in-a-block', "the roles perl runs it: a role may be declared in a block.", '{\n    role R { }\n}', 'role R', 'a role stands at the top level of the file: not in a block, a loop or a sub')
r('statement-form', "the roles perl runs it (17b-no-block): the role runs to the end of the file or the next package.", 'role R;', ';', 'role R; with no block: a role that runs to the end of the file is not in the language yet (D174, D333); role R { ... }', nth=3)
r('version', "the roles perl runs it (17b-version).", 'role R 1.0 { }', '1.0', 'role R and a version: not in the language yet (D174, D333)')
r('lower-case', "the roles perl runs it (T812): the role is r.", 'role r { }', 'r {', "role r: every part of a role's name begins with a capital letter (D178, D333): perl takes other names for its own words, its packages or a version (T426)")
r('held-package', "the roles perl dies: Cannot create role Carp as it already has a non-empty @ISA.", 'role Carp { }', 'Carp', 'role Carp: perl holds the package Carp by the end of the preamble, and a role of it is that package or one inside it (D178, T426)')
r('core-name', "the roles perl runs it: Role is a name like any other to it (T415).", 'role Role { }', 'Role {', "role Role: Object, Role and Class are the runtime's own, held back until the metaobject protocol shows them (D177, T415)")
r('twice', "the roles perl dies (17b-names): Cannot reopen existing role \"R\".", 'role R { }\nrole R { }', 'R', 'role R again: the roles perl dies "Cannot reopen existing role" (D333)', nth=2)
r('and-a-class', "the roles perl dies (17b-names-class): Cannot define role \"R\" as it is already a class.", 'class R { }\nrole R { }', 'R {', 'role R and a class of the same name: the roles perl dies "Cannot define role R as it is already a class" (D333)', nth=2)
r('and-a-sub', "the roles perl runs it, and `does R` calls the sub (T817): 0 where the object does R.", 'sub R() {\n    return "Q";\n}\nrole R { }', 'R {', 'role R and a sub of the same name: perl calls the sub, and takes what it gives for the role (T817, D335)')
r('isa', "the roles perl dies (17b-isa): Roles cannot use :isa.", 'class P { }\nrole R :isa(P) { }', 'isa', ':isa on a role: a role has no parent, and the roles perl dies "Roles cannot use :isa" (D333)')
r('sub-in-a-role', "the roles perl runs it, and does not compose the sub (T421): a call of it on a class dies.", 'role R { sub make($c) { 1 } }', 'sub', 'sub in a role: the roles perl does not compose it into the classes that do the role, so a call of it there dies (T421, D333); a method says it')
r('my-in-a-role', "the roles perl runs it where the block stands, as a class's (T408).", 'role R { my $c = 10; }', 'my', "a my in a class's block, which perl runs where the block stands, so that it is undef until then (D171, T408); a field says it")
r('statement-in-a-role', "the roles perl runs it where the block stands.", 'role R { say "x"; }', 'say', "'say' in a role's block: it holds field, method, my method and ADJUST, and perl runs anything else where the block stands (D171, T408)")
r('role-in-a-role', "the roles perl runs it: Q is a role of its own.", 'role R { role Q { } }', 'role Q', 'a role in a role (D171)')

# ---- :does (D333, T812, T434)
r('does-a-class', "the roles perl dies (17b-does-class): :does attribute requires a role but \"P\" is not one.", 'class P { }\nclass C :does(P) { }', 'P)', ':does(P): P is a class, and the roles perl dies ":does attribute requires a role" (D333)')
r('does-below', "the roles perl dies (17b-role-later): Can't locate R.pm in @INC.", 'class C :does(R) { }\nrole R { }', 'R)', ':does(R) in class C: the role is one declared above it; to perl any other is a module to load (D20, 17b-role-later)')
r('does-unknown', "the roles perl dies: Can't locate Nope.pm in @INC.", 'class C :does(Nope) { }', 'Nope', ':does(Nope) in class C: the role is one declared above it; to perl any other is a module to load (D20, 17b-role-later)')
r('does-twice-in-the-list', "the roles perl runs it (T803): the second is taken in silence.", 'role R { }\nclass C :does(R, R) { }', 'R)', ':does(...) names R twice: perl takes the second in silence (T803, D333); name it once')
r('does-twice', "the roles perl runs it (T812): :does(A) :does(B) is both.", 'role A { }\nrole B { }\nclass C :does(A) :does(B) { }', 'does', ':does twice: name every role in one, :does(A, B) (T434, T812)', nth=2)
r('does-no-blank', "the roles perl runs it (T812).", 'role A { }\nrole B { }\nclass C :does(A,B) { }', 'B)', ':does(...): one blank after each comma, :does(A, B) (T812)')
r('does-blank-inside', "the roles perl runs it (T812): it trims the blanks.", 'role A { }\nclass C :does( A) { }', 'A)', ":does(...) takes roles' names, the first hard against its bracket, :does(A, B); perl trims the blanks, and the language does not (T812)")
r('does-blank-before-comma', "the roles perl runs it (T812).", 'role A { }\nrole B { }\nclass C :does(A ,B) { }', ',', ':does(...): a comma or the closing bracket hard after each name, :does(A, B) (T812)')
r('does-two-blanks', "the roles perl runs it (T812).", 'role A { }\nrole B { }\nclass C :does(A,  B) { }', 'B)', ':does(...): one blank after each comma, :does(A, B) (T812)')
r('does-no-comma', "the roles perl dies (T812-blank): Invalid version format (version required).", 'role A { }\nrole B { }\nclass C :does(A B) { }', 'B)', ':does(...): a comma or the closing bracket hard after each name, :does(A, B) (T812)')
r('does-empty', "the roles perl dies: Class attribute does requires a value.", 'class C :does() { }', '(', ':does() with nothing in its brackets: name a role (T434)')
r('does-blank-after-colon', "the roles perl runs it.", 'role A { }\nclass C : does(A) { }', 'does', "an attribute is written hard against its colon, :does; perl takes ': does' too, and the language does not")
r('isa-a-role', "the roles perl dies: Class :isa attribute requires a class but \"R\" is not one.", 'role R { }\nclass C :isa(R) { }', 'R)', ':isa(R): R is a role; perl dies "Class :isa attribute requires a class" (D333): :does takes a role')

# ---- what a role's block holds (D333, D335, T809, T826)
r('method-twice', "the roles perl warns (T803-twice): Method m redefined, and takes the second.", 'role R {\n    method m { 1 }\n    method m { 2 }\n}', 'm {', 'method m twice in role R: perl warns that it is redefined, and takes the second (T803, D335)', nth=2)
r('required-and-defined', "the roles perl runs it (T826): the definition meets the requirement.", 'role R {\n    method m;\n    method m { "def" }\n}', 'm {', 'method m twice in role R, required and defined: perl takes the definition in silence, and a requirement the role meets itself says nothing (T826, D335)')
r('required-with-a-signature', "the roles perl does not compile it (T809): syntax error.", 'role R { method m($x); }', ';', "expected '{' after the signature, found ';'", nth=3)
r('required-with-an-attribute', "the roles perl runs it (T809-attr).", 'role R { method m :lvalue; }', ':', "after method m comes its signature or its block, found ':': an attribute is not in the language")
r('required-in-a-class', "perl runs it (T419), and the call dies: Undefined subroutine &C::m.", 'class C { method m; }', ';', "method m; with no block: perl takes it, and dies when it is called (T419); a role's required method is written in a role (17b)", nth=3)

# ---- names (T817, T806, D333)
r('method-named-as-a-role', "the roles perl dies at `$self does R` (T817): Cannot invoke method \"R\" on a non-instance.", 'role R { }\nclass C :does(R) { method R { "x" } }', 'R {', 'method R where a role is called R: perl takes the role\'s name for a call of the method (T817, D335)', nth=2)
r('method-beside-a-role-inside', "the roles perl dies (T817): a method N of C beside a role C::N.", 'role C::N { }\nclass C { method N { 1 } }', 'N {', 'method N where a role is called C::N: perl takes the role\'s name for a call of the method (T817, D335)', nth=2)
r('method-does', "the roles perl runs it (T806-method): a method called does.", 'class C { method does { 1 } }', 'does', 'method does: perl gives the name a meaning of its own, and the method is not what a call of it reaches (D178, T409, T416, T423)')
r('sub-does', "the roles perl warns (T806-sub): Ambiguous call resolved as CORE::does().", 'sub does() {\n    return 1;\n}', 'does', 'a sub may not be called does: perl has a meaning of its own for the word')
r('does-method-call', "the roles perl runs it (T806): ->does(\"R\") is true.", 'role R { }\nclass C :does(R) { }\nsay C->new->does("R");', 'does("R")', '->does: the method the roles perl gives every object is not in the language (T806, D333): the operator says it, $o does NAME')

# ---- `does` (D333, T805 to T807, T810)
r('does-a-variable', "the roles perl runs it (T806): 1.", 'role R { }\nclass C :does(R) { }\nmy $n = "R";\nsay((C->new does $n) ? 1 : 0);', '$n)', "after does comes a role's name, found '$n': a role named by what a value holds is not in the language (D333, T806)")
r('does-of-a-class', "the roles perl runs it (T807): false whatever the object.", 'class P { }\nmy $o = P->new;\nsay(($o does P) ? 1 : 0);', 'does', 'does P: P is a class, which no object does; the roles perl gives false whatever the object (T807, D333): isa says it')
r('isa-of-a-role', "the roles perl runs it (T807): false whatever the object.", 'role R { }\nclass C :does(R) { }\nmy $o = C->new;\nsay(($o isa R) ? 1 : 0);', 'isa', 'isa R: R is a role, which no object isa; the roles perl gives false whatever the object (T807, D333): does says it')
r('does-unknown-name', "the roles perl runs it (T807): false.", 'class C { }\nsay((C->new does Nope) ? 1 : 0);', 'does', 'does Nope: the program has no role called Nope; perl gives false for any other name (T807)')
r('not-before-does', "the roles perl warns (T810): Possible precedence problem between ! and role composition test.", 'role R { }\nclass C :does(R) { }\nmy $o = C->new;\nsay((!$o does R) ? 1 : 0);', '!', "'!' before 'does': perl warns of a precedence problem; write !(... does ...)")
r('plus-after-does', "the roles perl does not compile it (T810-plus): Bareword \"R\" not allowed while \"strict subs\" in use.", 'role R { }\nclass C :does(R) { }\nmy $o = C->new;\nsay $o does R + 1;', '+ 1', "'+' after does and its role: perl does not compile it, or takes the two for the role (T810); write (... does R) + ...")
r('comparison-before-does', "the roles perl does not compile it, as for isa.", 'role R { }\nclass C :does(R) { }\nmy $o = C->new;\nmy $x = 2 < $o does R;', 'does R;', "'<' before a does: perl does not compile it; write ... < (... does R)")
r('does-after-isa', "the roles perl does not compile it.", 'role R { }\nclass C :does(R) { }\nmy $o = C->new;\nmy $x = $o isa C does R;', 'does R', "'does' after 'isa': perl does not compile it")

# ---- a role as a class (D333)
r('role-new', "the roles perl dies (17b-role-new): Can't locate object method \"new\" via package \"R\".", 'role R { }\nR->new;', 'R->new', 'R->new: R is a role, which makes no object; the roles perl dies "Can\'t locate object method "new" via package "R"" (17b-role-new, D333)')
r('role-method-call', "the roles perl dies (17b-role-call): Cannot invoke method \"m\" on a non-instance.", 'role R { method m { 1 } }\nR->m;', 'm;', 'R->m: R is a role, which makes no object and is called on nothing; the roles perl dies (17b-role-call, D333)')

# ---- what a role's code sees (D332, D335, T433, T815, T816, T824)
r('field-private', "the roles perl does not compile it (17b-field-private): Global symbol \"$x\" requires explicit package name.", 'role R { field $x = 5; }\nclass C :does(R) { method m { $x } }', '$x }', '$x is not declared: my $x')
r('subrole-field', "the roles perl runs it (T824), and reads undef with a warning.", 'role B { field $fb = 1; }\nrole L :does(B) { method m { $fb } }', '$fb }', '$fb is not declared: my $fb')
r('file-my-below-the-role', "the roles perl does not compile it (T816): Global symbol \"$late\" requires explicit package name.", 'role R { method m { $late } }\nmy $late = 5;\nclass C :does(R) { }', '$late }', '$late is not declared: my $late')
r('unused-role-undeclared', "the roles perl does not compile it (T815): Global symbol \"$nope\".", 'role R { method m { $nope } }\nsay "hi";', '$nope', '$nope is not declared: my $nope')
r('super-in-a-role', "the roles perl dies at the call (T433): Can't locate object method \"m\" via package \"R\".", 'role R { method m { $self->SUPER::m() } }', 'SUPER::m', '->SUPER::m in role R: perl takes the parent of the role\'s package, which has none, and dies "Can\'t locate object method" (T433, D178)')
r('bare-call-in-a-role', "the roles perl dies at the call (T433): Undefined subroutine &R::helper.", 'sub helper($n) {\n    return "h$n";\n}\nrole R { method m { helper(1) } }', 'helper(1)', "helper(...) in a role: perl looks it up in the role's package, R::helper, and dies there (D178, T433); write main::helper(...)")
r('sub-reference-in-a-role', "the roles perl takes R::helper, which it has not (T433).", 'sub helper($n) {\n    return "h$n";\n}\nrole R { method m { \\&helper } }', '\\&helper', "\\&helper in a role: perl takes the role's package's sub, \\&R::helper (D178, T433); write \\&main::helper")

# ---- composition (D332, D333, D335, T799 to T826)
r('required-missing', "the roles perl dies (17b-required-missing): Method 'name' is required but not provided by \"C\".", 'role R { method name; }\nclass C :does(R) { }', 'C :does', COMPOSE.format('method name is required by a role of C and not provided: the roles perl dies "Method \'name\' is required but not provided by "C"" (17b-required-missing)'))
r('required-my-method', "the roles perl dies (T809-lexical): Method 'm' is required but not provided.", 'role R { method m; }\nclass C :does(R) { my method m { 1 } }', 'C :does', COMPOSE.format('method m, which a role requires, is a my method here, which meets no requirement: the roles perl dies "Method \'m\' is required but not provided by "C"" (T809)'))
r('required-class-method', "the roles perl runs it (T823): a parent's class method meets the requirement.", 'role R { method v; }\nclass P { sub v($c) { 1 } }\nclass C :isa(P) :does(R) { }', 'C :isa', COMPOSE.format('method v, which a role requires, is a class method here: the roles perl takes a class method for it, and the language does not (T823, D323, D335)'))
r('method-conflict', "the roles perl dies (17b-conflict): Method 'm' conflicts between \"R1\" and \"R2\".", 'role R1 { method m { 1 } }\nrole R2 { method m { 2 } }\nclass C :does(R1, R2) { }', 'C :does', COMPOSE.format('method m conflicts between roles "R1" and "R2": the roles perl dies "Method \'m\' conflicts", and a method of C\'s own, not a reader or an inherited one, resolves it (17b-conflict, T808, T814)'))
r('conflict-and-a-parent', "the roles perl dies (T808-conflict): an inherited method resolves no conflict.", 'role A { method s { "A" } }\nrole B { method s { "B" } }\nclass P { method s { "base" } }\nclass C :isa(P) :does(A, B) { }', 'C :isa', COMPOSE.format('method s conflicts between roles "A" and "B": the roles perl dies "Method \'s\' conflicts", and a method of C\'s own, not a reader or an inherited one, resolves it (17b-conflict, T808, T814)'))
r('diamond-overridden-on-one-path', "the mended roles perl dies (T814, D336): Method 'm' conflicts between \"L\" and \"B\".", 'role B { method m { "B" } }\nrole L :does(B) { method m { "L" } }\nrole R :does(B) { }\nclass C :does(L, R) { }', 'C :does', COMPOSE.format('method m conflicts between roles "L" and "B": the roles perl dies "Method \'m\' conflicts", and a method of C\'s own, not a reader or an inherited one, resolves it (17b-conflict, T808, T814)'))
r('reader-beside-a-role-method', "the roles perl dies (T804): Method 'x' conflicts between \"R\".", 'role R { method x { "role" } }\nclass C :does(R) { field $x :reader = 1; }', 'C :does', COMPOSE.format('the reader x of C beside the method x of role "R": the roles perl dies "Method \'x\' conflicts", a reader or a writer of a class being no method of its own to composition (T804, T818, D335)'))
r('writer-beside-a-role-method', "the roles perl dies (T818): Method 'set_x' conflicts between \"R\".", 'role R { method set_x($v) { "role" } }\nclass C :does(R) { field $x :writer = 1; }', 'C :does', COMPOSE.format('the writer set_x of C beside the method set_x of role "R": the roles perl dies "Method \'set_x\' conflicts", a reader or a writer of a class being no method of its own to composition (T804, T818, D335)'))
r('reader-resolves-nothing', "the roles perl dies (T804-resolve): Method 'v' conflicts between \"A\" and \"B\".", 'role A { method v { 1 } }\nrole B { method v { 2 } }\nclass C :does(A, B) { field $v :reader = 3; }', 'C :does', COMPOSE.format('the reader v of C beside the method v of role "A" and "B": the roles perl dies "Method \'v\' conflicts", a reader or a writer of a class being no method of its own to composition (T804, T818, D335)'))
r('field-beside-a-role-field', "the roles perl dies (17b-field-conflict): Field '$x' conflicts between \"C\" and \"R\".", 'role R { field $x; }\nclass C :does(R) { field $x; }', '$x; }', FIELDS.format('$x', 'class C', 'role R', 'class C'), nth=2)
r('field-in-two-roles', "the roles perl dies (T811-two-roles): Field '$x' conflicts.", 'role A { field $x :param; }\nrole B { field $x :param; }\nclass C :does(A, B) { }', '$x', FIELDS.format('$x', 'role B', 'role A', 'class C'), nth=2)
r('field-beside-a-subrole-field', "the mended roles perl dies (T821, D336): Field '$x' conflicts between \"C\" and \"B\"; the branch before it printed 12.", 'role B { field $x = 1; }\nrole L :does(B) { }\nclass C :does(L) { field $x = 2; }', '$x = 2', FIELDS.format('$x', 'class C', 'role B', 'class C'))
r('role-field-beside-its-subrole', "the roles perl dies at the role (T821): Field '$x' conflicts between \"L\" and \"B\".", 'role B { field $x = 1; }\nrole L :does(B) { field $x = 2; }', '$x = 2', FIELDS.format('$x', 'role L', 'role B', 'role L'))
r('param-beside-a-role-param', "the roles perl dies at construction (T801): Required parameter 'x' is missing for \"C\" constructor.", 'role R { field $x :param; }\nclass C :does(R) { field $y :param(x); }', 'x);', ":param(x) where the name is a parameter of this class or a parent already: perl dies, \"that name is already in use\"")
r('param-in-two-roles', "the roles perl dies at construction (T801-roles): Required parameter 'x' is missing for \"S\" constructor.", 'role R { field $x :param; }\nrole S { field $y :param(x); }\nclass C :does(R, S) { }', 'x);', ":param(x) where the name is a parameter of this class or a parent already: perl dies, \"that name is already in use\"")
r('role-a-parent-does', "the roles perl composes it again (T802): its fields twice, its defaults and ADJUSTs run twice.", 'role R { field $n = 0; }\nclass P :does(R) { }\nclass C :isa(P) :does(R) { }', 'R) { }', 'class C does R, which a parent of it does already: the roles perl composes it again, two copies of its fields and its code run twice (T802, T825, D333)', nth=2)
r('subrole-a-parent-does', "the roles perl composes it again through the sub-role (T825): B.f B.f B.a B.a.", 'role B { field $n = 0; }\nrole L :does(B) { }\nclass P :does(B) { }\nclass C :isa(P) :does(L) { }', 'C :isa', 'class C does B, which a parent of it does already: the roles perl composes it again, two copies of its fields and its code run twice (T802, T825, D333)')

# ---- the review of the build (D337, T827, T828)
r('field-in-a-role-my-method', "the roles perl reads another's field (T827): A's field.", 'role A { field $fa = "A"; }\nrole B { field $fb = "B"; my method get { $fb } method via { $self->&get } }\nclass C :does(A, B) { }', '$fb }', "the field $fb in a my method of role B: the roles perl finds a role's field from a my method at the field's place in the role, which in a class is another's, and reads or changes that one (T827, D337); a method of the role says it")
r('field-after-a-default-read-the-file', "perl 5.42 and the roles perl read the file's $x in every default below (T828): file file field.", 'my $x = "file";\nclass C { field $p1 = $x; field $x = "field"; field $q1 = $x; }', '$x = "field"', "field $x, named as a file variable that a field's default above it reads: perl goes on reading the file's $x in every default below, and the field in the methods (T828, D337); give the field another name")
r('class-method-from-a-role', "the roles perl reaches the class's class method: 3 30 D.", 'role R { method make { __CLASS__->build(3) } }\nclass C :does(R) { field $n :param; sub build($class, $n) { $class->new(n => $n) } }', 'build(3)', "__CLASS__->build in role R: a class method is a class's, and the language does not reach one from a role's code, which is read where the role stands, apart from the classes that do it (D323, D337); a method of the role, or of the class, says it")
r('class-method-beside-a-role-method', "the roles perl takes the role's method in silence; C->mm dies.", 'role R { method mm { "role" } }\nclass C :does(R) { sub mm($class) { "class" } }', 'C :does', COMPOSE.format('the class method mm of C beside the method mm of role "R": the roles perl takes the role\'s method in silence, and a call on the class dies (D323, D337)'))
r('reader-and-method-in-a-role', "the roles perl warns (Method x redefined) and takes the reader.", 'role R { field $x :reader = "reader"; method x { "method" } }', 'x {', 'the method x beside the reader x in role R: perl warns that it is redefined, and takes the first (T409, D337)')
r('my-beside-a-role-field', "the roles perl runs it: the my hides the role's field (37).", 'role R { field $x = 1; method m($y) { my $x = $y; return $x; } }', 'my $x', "$x declared in a role, R, with a field $x: perl hides the field behind it, in silence (D178, T430); choose another name")

def write(first, table=None):
    n = first
    for name, why, body, at, message, nth in (T if table is None else table):
        program = f"# kind: refused\n# {why}\nuse v5.42;\nuse experimental 'class';\n{body}\n"
        path = f't/{n}-role-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
        n += 1

if __name__ == '__main__':
    if sys.argv[1] == '--perl':
        for name, why, body, at, message, nth in T:
            src = "use v5.42;\nuse experimental 'class';\n" + body
            r_ = subprocess.run([os.environ.get('CURLY_PERL_ROLES', '/opt/perl-5.42-roles/bin/perl'), '-e', src], capture_output=True, text=True, timeout=10)
            print(f'{name}: exit {r_.returncode}; {r_.stdout!r}; {r_.stderr.strip()[:200]!r}')
    else:
        write(int(sys.argv[1]))

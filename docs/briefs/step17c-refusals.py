#!/usr/bin/env python3
# Writes step 17c's refusal tests from a table written by hand, as
# step17b-refusals.py does: the program, the text the message points at,
# and the message. Nothing here asks the compiler. What perl 5.42 does with
# each is in its comment (TRAPS T838, each a row of briefs/claims17.py);
# `python3 docs/briefs/step17c-refusals.py --perl` prints each again, under
# $CURLY_PERL. Every program has `use experimental 'class';` after
# `use v5.42;`.
#
#     python3 docs/briefs/step17c-refusals.py 4770 4900
#
# (the rows of a class named as a reftype from the first number, those of
# a representation, D339, from the second)
import os
import subprocess
import sys
T = []
def r(name, why, body, at, message, nth=1):
    T.append((name, why, body, at, message, nth))

REFTYPE = '{0} {1}: {1} is a name perl gives as a reftype, and its isa is true of it for any object of that reftype, whatever the class (D341, T838)'

# ---- a class or role named as a reftype (D341, T838)
r('class-object', "perl prints yes (T838-object): every object of perl's class isa OBJECT, whatever its class; 17a printed no.", 'class OBJECT { }\nclass A { }\nsay A->new isa OBJECT ? "yes" : "no";', 'OBJECT {', REFTYPE.format('class', 'OBJECT'))
r('class-array', "perl prints ARRAY (T838-ref): ref of the object is the class's name, which is a reftype's.", 'class ARRAY { }\nsay ref(ARRAY->new);', 'ARRAY {', REFTYPE.format('class', 'ARRAY'))
r('class-ref', "perl runs it: a class named as the reftype of a reference to a reference.", 'class REF { }', 'REF {', REFTYPE.format('class', 'REF'))
r('role-hash', "the roles perl runs it: a role named as a reftype.", 'role HASH { }', 'HASH {', REFTYPE.format('role', 'HASH'))
r('isa-array', "perl prints 0 here, and 1 for any blessed array (T838): isa of a reftype's name is no question of class.", 'class A { }\nmy $x = A->new;\nsay $x isa ARRAY ? 1 : 0;', 'isa ARRAY', REFTYPE.format('isa', 'ARRAY') + '; ref or reftype says it')
r('isa-object', "perl prints 1 (T838-object): every object of perl's class isa OBJECT.", 'class A { }\nmy $x = A->new;\nsay $x isa OBJECT ? 1 : 0;', 'isa OBJECT', REFTYPE.format('isa', 'OBJECT') + '; ref or reftype says it')

REFTYPE_ROWS = len(T)

# ---- a class with a representation (D339; perl 5.42 dies "Unrecognized
# class attribute repr" at each, T832, and what is said is the referee's)
REPR = 'the representations are SCALAR, ARRAY, HASH and CODE, named as reftype names them (D339)'
r('repr-str', "the referee refuses it: no representation STR; perl cannot tell a string's scalar from a number's (D339).", 'class Box :repr(STR) { }', 'STR', f":repr(STR): {REPR}; perl cannot tell a string's scalar from a number's, so SCALAR is all three")
r('repr-list', "the referee refuses it: no representation LIST.", 'class Box :repr(LIST) { }', 'LIST', f':repr(LIST): {REPR}')
r('repr-bare', "perl dies, Unrecognized class attribute repr (T832).", 'class Box :repr { }', 'repr', ':repr takes its representation in brackets, :repr(ARRAY) (D339)')
r('repr-twice', "the referee refuses it: :repr twice.", 'class Box :repr(SCALAR) :repr(ARRAY) { }', 'repr', ':repr twice: a class has one representation (D339)', nth=2)
r('repr-and-isa', "the referee refuses it: a representation is the root class's.", 'class A :repr(ARRAY) { }\nclass B :isa(A) :repr(HASH) { }', 'HASH', ':repr(HASH) beside :isa: a representation is a root class\'s, and a subclass has its parent\'s (D339)')
r('repr-isa-plain', "the referee refuses it: a class with a representation is no subclass of perl's class.", 'class P { }\nclass B :repr(ARRAY) :isa(P) { }', 'ARRAY', ':repr(ARRAY) beside :isa: a representation is a root class\'s, and a subclass has its parent\'s (D339)')
r('repr-field', "the referee refuses it: no place for a field in a blessed hash.", 'class A :repr(HASH) { field $x; }', 'field', 'field in class A, whose representation is HASH: an instance is the hash itself, with no place for a field (D339)')
r('repr-field-in-subclass', "the referee refuses it: a subclass has its parent's representation.", 'class A :repr(ARRAY) { }\nclass B :isa(A) { field $x = 1; }', 'field', 'field in class B, a subclass of a class whose representation is ARRAY: an instance is the array itself, with no place for a field (D339)')
r('repr-does', "the referee refuses it: the roles perl composes into its own class alone.", 'role R { }\nclass A :repr(CODE) :does(R) { }', 'R)', ':does in class A, whose representation is CODE: the roles perl composes roles into its own class alone, which a blessed sub is not (D339)')
r('sub-isa', "perl dies, Invalid CODE attribute: isa(Supplier) (T834; D340 cuts it).", 'my $s = sub :isa(Supplier) () { 1 };', ':isa', "after sub comes its signature or its block, found ':': a prototype or an attribute is not in the language (D165)")

def write(first, second):
    for k, (name, why, body, at, message, nth) in enumerate(T):
        n = first + k if k < REFTYPE_ROWS else second + k - REFTYPE_ROWS
        program = f"# kind: refused\n# {why}\nuse v5.42;\nuse experimental 'class';\n{body}\n"
        path = f"t/{n}-{'reftype' if k < REFTYPE_ROWS else 'repr'}-{name.removeprefix('repr-')}"
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')

if __name__ == '__main__':
    if sys.argv[1] == '--perl':
        for name, why, body, at, message, nth in T:
            src = "use v5.42;\nuse experimental 'class';\n" + body
            perl = os.environ.get('CURLY_PERL_ROLES' if 'role ' in body else 'CURLY_PERL', 'perl')
            r_ = subprocess.run([perl, '-e', src], capture_output=True, text=True, timeout=10)
            print(f'{name}: exit {r_.returncode}; {r_.stdout!r}; {r_.stderr.strip()[:200]!r}')
    else:
        write(int(sys.argv[1]), int(sys.argv[2]))

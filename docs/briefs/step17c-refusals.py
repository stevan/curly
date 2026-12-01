#!/usr/bin/env python3
# Writes step 17c's refusal tests from a table written by hand, as
# step17b-refusals.py does: the program, the text the message points at,
# and the message. Nothing here asks the compiler. What perl 5.42 does with
# each is in its comment (TRAPS T838, each a row of briefs/claims17.py);
# `python3 docs/briefs/step17c-refusals.py --perl` prints each again, under
# $CURLY_PERL. Every program has `use experimental 'class';` after
# `use v5.42;`.
#
#     python3 docs/briefs/step17c-refusals.py 4770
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

def write(first):
    n = first
    for name, why, body, at, message, nth in T:
        program = f"# kind: refused\n# {why}\nuse v5.42;\nuse experimental 'class';\n{body}\n"
        path = f't/{n}-reftype-{name}'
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
            perl = os.environ.get('CURLY_PERL_ROLES' if 'role ' in body else 'CURLY_PERL', 'perl')
            r_ = subprocess.run([perl, '-e', src], capture_output=True, text=True, timeout=10)
            print(f'{name}: exit {r_.returncode}; {r_.stdout!r}; {r_.stderr.strip()[:200]!r}')
    else:
        write(int(sys.argv[1]))

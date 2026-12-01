#!/usr/bin/env python3
"""The fuzzer's typed generator (README.md here): whole programs that
keep to the language's faults by construction, so that a run is held to
perl to its end and not only up to its first fault, and that weave in
what came after the first generator: classes (step 17a), 16d's
statements, step 22's functions and bit operators, step 19's matches,
step 21's stdin, `@ARGV`, `%ENV`, `exit` and files, and subs and methods
whose value is worked out in each context.

    python3 docs/briefs/fuzz/typed.py SEED     # one program on stdout

It knows the kind of every variable and every container's items: an
Int kept small (`* ` and `<<` are taken modulo, a divisor is never
zero), a Num that is a sum of halves and quarters, an ASCII string, a
boolean, a reference to an array or hash of one kind, a closure, an
object of a known class, a file handle. A value is never undef where a
string or a number is wanted (every element read has `//` after it, a
store never leaves a hole), never a reference where a string or a number
is, never a string where a number is. A loop is never over what its
block or what it calls changes (subs and methods change no file array or
hash, and a method that loops over a field calls nothing). Refusals are
left to the compiler and repaired by run.py, as for gen.py: the walks of
order (D76, D77, D57, D69, D109) are what the generator leans on, by
naming again what a statement has named. With RISK set (one program in
eight), a statement in twenty is one that may fault: a reference or an
object where a string is wanted, `~`, a negative shift, undef printed.

The tree is gen.py's: a block {'stmts', 'need'}, a statement a list of
strings and blocks; `top['io']` is the program's stdin, arguments and
environment, and `top['safe']` a declaration's replacement by statement
id, for run.py's repair.
"""
import random
import sys

from gen import blk

WORDS = ['k', 'a', 'b', 'key', 'x1', 'zz', 'n']
SLIT = ['"abc"', '"a"', '""', '"Hello"', "'x y'", '"b c"', '"zz"', '"A1"', '"tab\\t"', '"q"', '"0"', '"10"', '"x-y"', '"aa bb"', '"Perl"']
PATTERNS = [
    ('/a/', 0), ('/^a/', 0), ('/b$/', 0), ('/[aeiou]/', 0), ('/\\d/', 0), ('/^\\w+$/', 0), ('/x*y/', 0),
    ('/(\\w)/', 1), ('/(a|b)(c)?/', 2), ('/^(\\w+)\\s+(\\w+)/', 2), ('/(\\d+)/', 1), ('/([a-z])\\1/', 1),
    ('/(\\w+)/g', 1), ('/(\\d)/g', 1), ('/[aeiou]/g', 0), ('/(\\w)(\\w)/g', 2), ('/\\bA/i', 0), ('/l+/', 0),
    ('/^\\s*$/', 0), ('/(?:ab)+/', 0), ('/e(l*)o/', 1), ('/a.c/s', 0), ('/^$/m', 0), ('/z{1,2}/', 0),
]
STDINS = ['alpha\n42\nbeta gamma\n\n7 8\nlast', 'one\ntwo\n', '', '0', 'x=1\ny=22\nz=333\n', 'Hello World\n  indented\n\n', 'a\nb\nc\nd\ne\nf\n']
LETTERS = 'abcdefghijklmnopqrstuvw'


class Class:
    def __init__(self, name, parent):
        self.name = name
        self.parent = parent
        self.fields = {}       # name with sigil -> kind
        self.params = {}       # param name -> (field, kind, required)
        self.methods = {}      # name -> (nparams, kind returned, changes fields, list)
        self.readers = {}      # name -> kind ('int', 'str', 'list-int', 'list-str')
        self.private = {}      # name -> nparams

    def all_methods(self, classes):
        out = {}
        c = self
        while c:
            for k, v in c.methods.items():
                out.setdefault(k, v)
            for k, v in c.readers.items():
                out.setdefault(k, (0, v, False, v.startswith('list')))
            c = classes.get(c.parent)
        return out

    def all_params(self, classes):
        out = {}
        c = self
        while c:
            for k, v in c.params.items():
                out.setdefault(k, v)
            c = classes.get(c.parent)
        return out


class Role:
    """A role (step 17b): its own fields' params, readers and methods, the
    roles it does, and what it requires; every name made unique in the
    program, so that no composition the generator writes conflicts."""
    def __init__(self, name, does):
        self.name = name
        self.does = does         # role names, declared above
        self.params = {}         # param name -> (field, kind, required)
        self.methods = {}        # name -> (nparams, kind returned, changes fields, list)
        self.readers = {}        # name -> kind
        self.requires = []       # method names, each a method returning an int


class Typed:
    def __init__(self, seed, risk=False):
        self.r = random.Random(seed)
        self.seed = seed
        self.risk = risk
        self.n = 0
        self.scopes = [{}]          # name -> kind; kinds: int num str bool aint astr hint hstr rai rhs code obj:C fh oai ...
        self.ro = set()             # names read-only here (loop variables, $_ , $self)
        self.frozen = set()         # arrays and hashes a loop here is over
        self.recent = []
        self.subs = {}              # name -> (nparams, kind, list-shaped)
        self.classes = {}
        self.order = []             # class names in order
        self.roles = {}             # step 17b: role name -> Role
        self.role_order = []
        self.class_roles = {}       # class name -> every role it does, its parents' too
        self.where = 'top'          # 'top', 'sub', 'method:C', 'adjust:C', 'anon'
        self.loops = 0
        self.labels = []
        self.topic = None           # kind of $_ in a map/grep/for
        self.sortk = None           # kind of $a, $b in a sort block
        self.files = 0
        self.stdin_used = False
        self.safe = {}
        self.uses_rand = False
        self.counters = 0
        self.in_try = 0
        self.has_log = False
        self.logs = 0

    # ---- helpers
    def p(self, x):
        return self.r.random() < x

    def ch(self, xs):
        return self.r.choice(xs)

    def fresh(self, base):
        self.n += 1
        return f'{base}{self.n}'

    def visible(self):
        out = {}
        for s in self.scopes:
            out.update(s)
        return out

    def names(self, kinds, sigil='$', writable=False):
        out = []
        for n, k in self.visible().items():
            if n[0] != sigil:
                continue
            if callable(kinds):
                if not kinds(k):
                    continue
            elif k not in kinds:
                continue
            if writable and (n in self.ro):
                continue
            out.append(n)
        return sorted(out)

    def pick(self, xs):
        again = [x for x in xs if x in self.recent]
        x = self.ch(again) if again and self.p(0.5) else self.ch(xs)
        self.recent.append(x)
        return x

    def declare(self, name, kind):
        self.scopes[-1][name] = kind
        # what run.py's repair puts in a declaration's place
        safe = {'int': '0', 'str': '"s"', 'num': '0.5', 'bool': 'false', 'aint': '(1, 2)', 'astr': '("a")',
                'rai': '[1]', 'rhs': '{}', 'rhi': '{}', 'hint': '(k => 1)', 'hstr': '(k => "v")'}.get(kind)
        if kind.startswith('obj:') and kind[4:] in self.classes:
            safe = self.new(kind[4:], 0)
        if safe:
            self.safe[name] = safe

    def push(self):
        self.scopes.append({})

    def pop(self):
        self.scopes.pop()

    def kind_of(self, name):
        return self.visible().get(name)

    # ---- values that cannot fault
    def ilit(self):
        return str(self.r.randint(0, 9)) if self.p(0.85) else self.ch(['-1', '-3', '12', '100', '0x1F', '0b101', '1_000'])

    def iexpr(self, d=2):
        """An Int, small: |value| below about ten thousand."""
        if d <= 0 or self.p(0.3):
            return self.ileaf()
        k = self.r.randrange(30)
        e = lambda: self.iexpr(d - 1)
        if k < 6:
            op = self.ch(['+', '-', '+', '-'])
            return f'({e()} {op} {e()})'
        if k < 8:
            return f'(({e()} * {self.r.randint(0, 5)}) % {self.ch(["97", "1000", "7"])})'
        if k == 8:
            return f'({e()} % {self.ch(["2", "3", "5", "-4", "10"])})'
        if k == 9:
            return f'int({e()} / {self.ch(["2", "3", "-2", "4"])})'
        if k == 10:
            return f'abs({e()})'
        if k == 11:
            op = self.ch(['&', '|', '^'])
            return f'(abs({e()}) {op} {self.r.randint(0, 15)})'
        if k == 12:
            return f'((abs({e()}) % 64) {self.ch(["<<", ">>"])} {self.r.randint(0, 4)})'
        if k == 13:
            return f'length({self.sexpr(d - 1)})'
        if k == 14:
            return f'index({self.sexpr(d - 1)}, {self.ch(SLIT)})'
        if k == 15:
            return f'({self.bexpr(d - 1)} ? {e()} : {e()})'
        if k == 16:
            return self.side_int(d - 1)
        if k == 17:
            return f'({self.sexpr(d - 1)} cmp {self.sexpr(d - 1)})'
        if k == 18:
            return f'({e()} <=> {e()})'
        if k == 19:
            lst = self.listexpr(d - 1)
            if lst:
                return self.ch([f'(0 + grep {{ {self.blockbool(d - 1, lst[1])} }} {lst[0]})', f'(0 + map {{ {self.blockval(d - 1, lst[1], 'int')} }} {lst[0]})'])
        if k == 20:
            c = self.call('int', d - 1)
            if c:
                return c
        if k == 21:
            c = self.methcall('int', d - 1)
            if c:
                return c
        if k == 22:
            return self.ch([f'hex("{self.ch(["ff", "1F", "0x10", "7"])}")', f'oct("{self.ch(["17", "0x1f", "0b11", "755"])}")', f'ord({self.sexpr(d - 1)})'])
        if k == 23:
            self.uses_rand = True
            return f'int(rand({self.r.randint(1, 20)}))'
        if k == 24:
            lst = self.listexpr(d - 1, want='int')
            if lst:
                return f'(({lst[0]})[{self.ch(["0", "-1", "1"])}] // {self.ilit()})'
        if k == 25:
            m = self.match(d - 1)
            if m:
                return f'({m} ? 1 : 0)'
        return self.ileaf()

    def ileaf(self):
        opts = ['lit', 'lit']
        vs = self.names({'int'})
        if vs:
            opts += ['v'] * 4
        if self.topic == 'int':
            opts += ['t'] * 2
        if self.sortk == 'int':
            opts += ['ab'] * 2
        arrs = self.names({'aint'}, '@')
        if arrs:
            opts += ['ae', 'cnt']
        if self.names({'aint', 'astr', 'aobj'}, '@'):
            opts += ['cnt', 'last']
        hs = self.names({'hint'}, '%')
        if hs:
            opts += ['he']
        rs = self.names({'rai'})
        if rs:
            opts += ['re']
        if self.names({'rhi'}):
            opts += ['rhe']
        if self.names({'sri'}):
            opts += ['sr']
        if self.names({'code'}) and self.where == 'top':
            opts += ['cl']
        k = self.ch(opts)
        if k == 'cl':
            return f'{self.pick(self.names({"code"}))}->({self.ilit()})'
        if k == 'lit':
            return self.ilit()
        if k == 'v':
            return self.pick(vs)
        if k == 't':
            return '$_'
        if k == 'ab':
            return self.ch(['$a', '$b'])
        if k == 'ae':
            a = self.pick(arrs)
            return f'(${a[1:]}[{self.index()}] // {self.ilit()})'
        if k == 'cnt':
            a = self.pick(self.names({'aint', 'astr', 'aobj'}, '@'))
            return self.ch([f'scalar({a})', f'(0 + {a})'])
        if k == 'last':
            a = self.pick(self.names({'aint', 'astr', 'aobj'}, '@'))
            return f'${"#"}{a[1:]}'
        if k == 'he':
            h = self.pick(hs)
            return f'(${h[1:]}{{{self.hkey()}}} // {self.ilit()})'
        if k == 're':
            r = self.pick(rs)
            return self.ch([f'({r}->[{self.index()}] // 0)', f'scalar({r}->@*)', f'${{#}}{{{r}}}'.replace('${#}', '$#'), f'({r}->$#* + 1)'])
        if k == 'rhe':
            r = self.pick(self.names({'rhi'}))
            return f'({r}->{{{self.hkey()}}} // 0)'
        if k == 'sr':
            r = self.pick(self.names({'sri'}))
            return self.ch([f'{r}->$*', f'${{{r}}}'])
        return self.ilit()

    def index(self):
        vs = self.names({'int'})
        if vs and self.p(0.3):
            return self.pick(vs)
        return self.ch(['0', '1', '2', '-1', '3', '0'])

    def hkey(self):
        if self.p(0.7):
            return self.ch(WORDS)
        vs = self.names({'str'})
        if vs:
            return self.pick(vs)
        return '"k"'

    def nexpr(self, d=2):
        """A Num, or an Int, exact in a double and printed alike."""
        k = self.r.randrange(8)
        if d <= 0 or k == 0:
            vs = self.names({'num'})
            if vs and self.p(0.6):
                return self.pick(vs)
            return self.ch(['1.5', '0.25', '2.5', '-0.75', '1e3', '.5', '3.0', '0.1'])
        if k == 1:
            return f'({self.iexpr(d - 1)} / {self.ch(["2", "4", "8", "-4"])})'
        if k == 2:
            return f'({self.nexpr(d - 1)} {self.ch(["+", "-", "*"])} {self.nexpr(d - 1)})'
        if k == 3:
            n = self.r.randint(0, 12)
            return f'sqrt({n * n})'
        if k == 4:
            return f'({self.r.randint(-3, 3)} ** {self.r.randint(0, 3)})'
        if k == 5:
            self.uses_rand = True
            return f'rand({self.r.randint(1, 5)})'
        if k == 6:
            return f'abs({self.nexpr(d - 1)})'
        return self.iexpr(d - 1)

    def sexpr(self, d=2):
        if d <= 0 or self.p(0.3):
            return self.sleaf()
        k = self.r.randrange(26)
        e = lambda: self.sexpr(d - 1)
        if k < 5:
            pieces = [e(), self.ch([self.sexpr, self.iexpr])(d - 1)]
            for _ in range(self.r.randint(0, 2)):
                pieces.append(self.ch([self.sexpr, self.iexpr])(d - 1))
            return '(' + ' . '.join(pieces) + ')'
        if k == 5:
            return f'({e()} x {self.r.randint(0, 3)})'
        if k == 6:
            return f'{self.ch(["uc", "lc", "ucfirst", "lcfirst", "quotemeta"])}({e()})'
        if k == 7:
            return f'substr({e()} . "xyz", {self.r.randint(0, 3)}, {self.r.randint(0, 4)})'
        if k == 8:
            lst = self.listexpr(d - 1)
            if lst:
                return f'join({self.ch(["\",\"", "\"\"", "\"-\"", "\" \""])}, {lst[0]})'
        if k == 9:
            return self.sprintf(d - 1)
        if k == 10:
            return self.interp()
        if k == 11:
            return f'({self.bexpr(d - 1)} ? {e()} : {e()})'
        if k == 12:
            return f'scalar(reverse({e()}))'
        if k == 13:
            return f'chr(65 + ({self.iexpr(d - 1)} % 26))'
        if k == 14:
            return self.side_str(d - 1)
        if k == 15:
            c = self.call('str', d - 1)
            if c:
                return c
        if k == 16:
            c = self.methcall('str', d - 1)
            if c:
                return c
        if k == 17:
            vs = self.names({'str'})
            if vs:
                v = self.pick(vs)
                return self.ch([f'"\\U{v}\\E!"', f'"\\L{v}\\E."', f'"\\u{v}"', f'"\\Q{v}\\E"', f'"<\\l{v}>"'])
        if k == 18:
            refs = self.names(lambda k: k in ('rai', 'rhi', 'rhs', 'sri', 'code', 'fh') or k.startswith('obj:'))
            if refs:
                return f'ref({self.pick(refs)})'
        if k == 19:
            objs = self.names(lambda k: k.startswith('obj:'))
            if objs and self.order:
                o = self.pick(objs)
                return f'({o} isa {self.ch(self.order)} ? "yes" : "no")'
        if k == 20:
            lst = self.listexpr(d - 1, want='str')
            if lst:
                return f'(({lst[0]})[{self.ch(["0", "-1"])}] // "none")'
        if k == 21:
            m = self.listmatch(d - 1)
            if m:
                return f'join("|", map {{ $_ // "u" }} {m})'
        if k == 22:
            return f'sprintf("%s", scalar(reverse({e()}, {e()})))'
        return self.sleaf()

    def sleaf(self):
        opts = ['lit', 'lit']
        vs = self.names({'str'})
        if vs:
            opts += ['v'] * 4
        if self.names({'int'}):
            opts += ['i']
        if self.topic == 'str':
            opts += ['t'] * 2
        if self.sortk == 'str':
            opts += ['ab'] * 2
        if self.names({'astr'}, '@'):
            opts += ['ae']
        if self.names({'hstr'}, '%'):
            opts += ['he']
        if self.names({'rhs'}):
            opts += ['rhe']
        opts += ['env']
        k = self.ch(opts)
        if k == 'env':
            return self.ch(['($ENV{FZ_A} // "unset")', '($ENV{FZ_NONE} // "unset")', '($ARGV[0] // "noarg")', 'scalar(@ARGV)'])
        if k == 'lit':
            return self.ch(SLIT)
        if k == 'v':
            return self.pick(vs)
        if k == 'i':
            return self.pick(self.names({'int'}))
        if k == 't':
            return '$_'
        if k == 'ab':
            return self.ch(['$a', '$b'])
        if k == 'ae':
            a = self.pick(self.names({'astr'}, '@'))
            return f'(${a[1:]}[{self.index()}] // "")'
        if k == 'he':
            h = self.pick(self.names({'hstr'}, '%'))
            return f'(${h[1:]}{{{self.hkey()}}} // "-")'
        r = self.pick(self.names({'rhs'}))
        return f'({r}->{{{self.hkey()}}} // "")'

    def interp(self):
        out = []
        for _ in range(self.r.randint(1, 3)):
            out.append(self.ch(['<', ' ', '-', ':', '=', ' v ']))
            opts = []
            sc = self.names({'int', 'str', 'num'})
            if sc:
                opts += ['s'] * 3
            arrs = self.names({'aint', 'astr'}, '@')
            if arrs:
                opts += ['a']
            if self.names({'rai'}):
                opts += ['r']
            if self.topic in ('int', 'str'):
                opts += ['t']
            if not opts:
                continue
            k = self.ch(opts)
            if k == 's':
                v = self.pick(sc)
                out.append(self.ch([v, '${' + v[1:] + '}']))
            elif k == 'a':
                a = self.pick(arrs)
                out.append(self.ch([a, f'@{{{a[1:]}}}', f'$#{a[1:]}']))
            elif k == 'r':
                r = self.pick(self.names({'rai'}))
                out.append(self.ch([f'{r}->@*', f'@{{{r}}}', f'$#{{{r}}}']))
            else:
                out.append('$_')
        out.append(self.ch(['>', '.', '!', '']))
        return '"' + ''.join(out) + '"'

    def bexpr(self, d=2):
        if d <= 0 or self.p(0.2):
            vs = self.names({'bool'})
            if vs and self.p(0.5):
                return self.pick(vs)
            return self.ch(['true', 'false', '(1 == 1)', '!1'])
        k = self.r.randrange(14)
        if k < 3:
            return f'({self.iexpr(d - 1)} {self.ch(["<", "<=", ">", ">=", "==", "!="])} {self.iexpr(d - 1)})'
        if k < 5:
            return f'({self.sexpr(d - 1)} {self.ch(["eq", "ne", "lt", "gt", "le", "ge"])} {self.sexpr(d - 1)})'
        if k == 5:
            return f'!{self.bexpr(d - 1)}'
        if k == 6:
            return f'({self.bexpr(d - 1)} {self.ch(["&&", "||"])} {self.bexpr(d - 1)})'
        if k == 7:
            hs = self.names({'hint', 'hstr'}, '%')
            if hs:
                return f'exists ${self.pick(hs)[1:]}{{{self.hkey()}}}'
        if k == 8:
            m = self.match(d - 1)
            if m:
                return m
        if k == 9:
            objs = self.names(lambda k: k.startswith('obj:'))
            if objs and self.order:
                return f'({self.pick(objs)} isa {self.ch(self.order)})'
        if k == 10:
            arrs = self.names({'aint', 'astr', 'aobj'}, '@')
            if arrs:
                return f'(scalar({self.pick(arrs)}) > {self.r.randint(0, 3)})'
        if k == 11:
            return f'defined({self.ch([self.iexpr(d - 1), self.sexpr(d - 1)])})'
        if k == 12:
            c = self.methcall('bool', d - 1)
            if c:
                return c
        return f'({self.iexpr(d - 1)} % 2 == 0)'

    def match(self, d):
        pat, groups = self.ch(PATTERNS)
        if pat.endswith('g'):
            pat = pat[:-1]
        return f'({self.sexpr(d)} {self.ch(["=~", "=~", "!~"])} {pat})'

    def listmatch(self, d):
        """A match where a list is wanted: its captures, or every match."""
        pat, groups = self.ch(PATTERNS)
        return f'({self.sexpr(d)} =~ {pat})'

    def sprintf(self, d):
        fmt, args = [], []
        for _ in range(self.r.randint(1, 3)):
            c = self.ch(['%d', '%s', '%5s', '%-4d', '%03d', '%x', '%.2f', '%e', '%%', '%b', '%o'])
            fmt.append(c + self.ch(['', ' ', ':']))
            if c == '%%':
                continue
            args.append(self.sexpr(d) if 's' in c else (self.nexpr(d) if c in ('%.2f', '%e') else self.iexpr(d)))
        if any(c in ''.join(fmt) for c in ('%x', '%b', '%o')):
            args = [f'abs({a})' if not a.startswith('"') else a for a in args]
        return f'sprintf("{"".join(fmt)}"{"".join(", " + a for a in args)})'

    def side_int(self, d):
        vs = self.names({'int'}, writable=True)
        if not vs:
            return self.ileaf()
        v = self.pick(vs)
        k = self.r.randrange(6)
        if k == 0:
            return self.ch([f'++{v}', f'{v}++', f'--{v}', f'{v}--'])
        if k == 1:
            return f'({v} = {self.iexpr(d)})'
        if k == 2:
            return f'({v} {self.ch(["+=", "-="])} {self.iexpr(d)})'
        if k == 3:
            return f'({v} {self.ch(["&=", "|=", "^=", ">>="])} {self.r.randint(0, 7)})'
        if k == 4:
            return f'({v} %= {self.ch(["7", "10", "3"])})'
        return f'({v} ||= {self.iexpr(d)})'

    def side_str(self, d):
        vs = self.names({'str'}, writable=True)
        if not vs:
            return self.sleaf()
        v = self.pick(vs)
        return self.ch([f'({v} = {self.sexpr(d)})', f'({v} .= {self.sexpr(d)})', f'({v} ||= {self.sexpr(d)})'])

    def listexpr(self, d=1, want=None):
        """A list of Ints or of strings: (text, kind)."""
        opts = []
        for kind in (['int', 'str'] if want is None else [want]):
            arrs = self.names({'a' + kind}, '@')
            if arrs:
                opts += [('arr', kind)] * 3
            opts += [('lit', kind)]
            if kind == 'int':
                opts += [('range', kind)]
            opts += [('map', kind), ('grep', kind), ('sort', kind), ('rev', kind)]
            hs = self.names({'h' + kind}, '%')
            if hs:
                opts += [('keys', 'str'), ('vals', kind)]
            if kind == 'int' and self.names({'rai'}):
                opts += [('ref', kind)]
            if kind == 'str':
                opts += [('match', kind)]
            objs = [o for o in self.names(lambda k: k.startswith('obj:'))]
            if objs:
                opts += [('meth', kind)]
            if self.subs:
                opts += [('call', kind)]
        if not opts:
            return None
        k, kind = self.ch(opts)
        if d <= 0 and k in ('map', 'grep', 'sort', 'rev', 'meth', 'call'):
            k = 'lit'
        if k == 'arr':
            a = self.pick(self.names({'a' + kind}, '@'))
            return (a if self.p(0.8) else f'@{{{a[1:]}}}' if False else a), kind
        if k == 'lit':
            n = self.r.randint(0, 4)
            items = [self.iexpr(0) if kind == 'int' else self.sexpr(0) for _ in range(n)]
            if kind == 'str' and self.p(0.3):
                return 'qw(' + ' '.join(self.ch(['a', 'bb', 'c', 'dd', 'e1', 'Z']) for _ in range(n + 1)) + ')', kind
            return '(' + ', '.join(items) + ')', kind
        if k == 'range':
            return f'({self.r.randint(0, 2)} .. {self.r.randint(0, 4)})', kind
        if k == 'map':
            src = self.listexpr(d - 1)
            if not src:
                return None
            return f'map {{ {self.blockval(d - 1, src[1], kind)} }} {src[0]}', kind
        if k == 'grep':
            src = self.listexpr(d - 1, kind)
            if not src:
                return None
            return f'grep {{ {self.blockbool(d - 1, kind)} }} {src[0]}', kind
        if k == 'sort':
            src = self.listexpr(d - 1, kind)
            if not src:
                return None
            if self.p(0.3):
                return f'sort({src[0]})' if kind == 'str' else f'sort {{ $a <=> $b }} {src[0]}', kind
            saved = self.sortk
            self.sortk = kind
            if kind == 'int':
                body = self.ch(['$a <=> $b', '$b <=> $a', '($a % 3) <=> ($b % 3) || $a <=> $b', f'{self.iexpr(0)} <=> {self.iexpr(0)} || $b <=> $a'])
            else:
                body = self.ch(['$a cmp $b', '$b cmp $a', 'length($a) <=> length($b) || $a cmp $b', 'lc($a) cmp lc($b) or $a cmp $b'])
            self.sortk = saved
            return f'sort {{ {body} }} {src[0]}', kind
        if k == 'rev':
            src = self.listexpr(d - 1, kind)
            if not src:
                return None
            return f'reverse({src[0]})', kind
        if k == 'keys':
            h = self.pick(self.names({'hint', 'hstr'}, '%'))
            return f'sort(keys {h})' if self.p(0.5) else f'sort {{ $a cmp $b }} keys {h}', 'str'
        if k == 'vals':
            h = self.pick(self.names({'h' + kind}, '%'))
            return (f'sort {{ $a <=> $b }} values {h}' if kind == 'int' else f'sort(values {h})'), kind
        if k == 'ref':
            r = self.pick(self.names({'rai'}))
            return self.ch([f'{r}->@*', f'@{{{r}}}', f'{r}->@[0 .. {r}->$#*]']), kind
        if k == 'match':
            pat, groups = self.ch(PATTERNS)
            if groups != 1 and not (pat.endswith('g') and groups == 0):
                return f'map {{ $_ // "u" }} ({self.sexpr(d - 1)} =~ {pat})', kind
            return f'({self.sexpr(d - 1)} =~ {pat})', kind
        if k == 'meth':
            c = self.methcall('list-' + kind, d - 1)
            if c:
                return c, kind
            return None
        if k == 'call':
            c = self.call('list-' + kind, d - 1)
            if c:
                return c, kind
        return None

    def blockval(self, d, topic, want):
        saved = self.topic
        self.topic = topic
        e = self.iexpr(d) if want == 'int' else self.sexpr(d)
        self.topic = saved
        return e

    def blockbool(self, d, topic):
        saved = self.topic
        self.topic = topic
        e = self.bexpr(d)
        self.topic = saved
        return e

    # ---- calls
    def args(self, kinds, d):
        if isinstance(kinds, int):
            kinds = ['int'] * kinds
        return ', '.join(self.value(k, d) for k in kinds)

    def value(self, kind, d=1):
        if kind == 'int':
            return self.iexpr(d)
        if kind == 'str':
            return self.sexpr(d)
        if kind == 'num':
            return self.nexpr(d)
        if kind == 'bool':
            return self.bexpr(d)
        if kind.startswith('obj:'):
            objs = self.names(lambda k: k == kind or self.below(k, kind[4:]))
            if objs and self.p(0.6):
                return self.pick(objs)
            return self.new(kind[4:], d)
        return '0'

    def below(self, k, cls):
        if not k.startswith('obj:'):
            return False
        c = k[4:]
        while c:
            if c == cls:
                return True
            c = self.classes[c].parent if c in self.classes else None
        return False

    def call(self, kind, d):
        fs = [f for f, (np, k, lst) in self.subs.items() if k == kind and self.callable_sub(f)]
        if not fs:
            return None
        f = self.ch(fs)
        np = self.subs[f][0]
        a = self.args(np, d)
        prefix = 'main::' if self.where.startswith(('method', 'adjust', 'field')) else ''
        return f'{prefix}{f}({a})'

    def callable_sub(self, f):
        # a sub calls only the subs before it: no cycle (T131)
        return not (self.where == 'sub' and self.cur_sub is not None and f >= self.cur_sub)

    def objs_with(self, kind):
        out = []
        for o in self.names(lambda k: k.startswith('obj:')):
            cls = self.classes.get(self.kind_of(o)[4:])
            if not cls:
                continue
            for m, (np, k, chg, lst) in cls.all_methods(self.classes).items():
                if k == kind:
                    out.append((o, m, np))
        return out

    def methcall(self, kind, d):
        if self.where.startswith('method') and self.cur_class and self.p(0.4):
            cls = self.classes[self.cur_class]
            ms = [(m, v) for m, v in cls.all_methods(self.classes).items() if v[1] == kind and m not in self.mstack]
            # a method that loops over a field calls nothing (the freeze)
            if ms and not self.calls_forbidden:
                m, v = self.ch(ms)
                self.called.add(m)
                return f'$self->{m}({self.args(v[0], d)})' if v[0] else f'$self->{m}'
        if self.calls_forbidden or self.where.startswith(('method', 'adjust', 'field')):
            return None
        cands = self.objs_with(kind)
        if not cands:
            return None
        o, m, np = self.ch(cands)
        self.recent.append(o)
        return f'{o}->{m}({self.args(np, d)})' if np or self.p(0.5) else f'{o}->{m}'

    def new(self, cname, d=1):
        cls = self.classes[cname]
        pairs = []
        for pn, (field, kind, req) in cls.all_params(self.classes).items():
            if req or self.p(0.5):
                pairs.append(f'{pn} => {self.value(kind, d)}')
        self.r.shuffle(pairs)
        return f'{cname}->new({", ".join(pairs)})'

    # ---- statements
    def stmt(self, d):
        self.recent = []
        k = self.r.random()
        if self.risk and self.p(0.05):
            r = self.risky()
            if r:
                return [r]
        if d <= 0 or k < 0.45:
            st = self.simple(d)
            if st and self.p(0.12):
                st = self.modifier(st)
            return [st] if st else None
        if k < 0.53:
            return self.if_stmt(d)
        if k < 0.63:
            return self.foreach(d)
        if k < 0.67:
            return self.cfor(d)
        if k < 0.71:
            return self.while_stmt(d)
        if k < 0.74:
            return self.dowhile(d)
        if k < 0.79 and self.where == 'top':
            return self.try_stmt(d)
        if k < 0.85 and self.where == 'top' and not self.loops:
            return self.file_stmt()
        if k < 0.88 and self.where == 'top':
            return self.stdin_stmt()
        if k < 0.91 and self.loops and self.labels:
            lab = self.ch(self.labels)
            j = self.ch(['last', 'next'])
            return [f'{j}{" " + lab if lab else ""} if {self.bexpr(1)};']
        st = self.simple(d)
        return [st] if st else None

    def modifier(self, st):
        if not st.endswith(';') or st.startswith(('my ', 'return', 'print {', 'say {')) or ' if ' in st or ' unless ' in st or ' or die' in st:
            return st
        return st[:-1] + f' {self.ch(["if", "unless"])} {self.bexpr(1)};'

    def simple(self, d):
        k = self.r.randrange(40)
        if k < 7:
            return self.say_stmt(d)
        if k < 13:
            return self.assign(d)
        if k < 16:
            return self.array_stmt(d)
        if k < 18:
            return self.hash_stmt(d)
        if k < 21:
            return self.my_stmt(d)
        if k < 25:
            st = self.method_stmt(d)
            if st:
                return st
        if k < 27:
            st = self.call_stmt(d)
            if st:
                return st
        if k == 27:
            vs = self.names({'str'}, writable=True)
            if vs:
                v = self.pick(vs)
                return self.ch([f'chomp({v});', f'chop({v});', f'substr({v}, 0, {self.r.randint(0, 2)}, {self.sexpr(1)});'])
        if k == 28:
            vs = self.names({'int'}, writable=True)
            if vs:
                v = self.pick(vs)
                return f'{v} = {v} >= 0 ? {v} : 0;' if self.p(0.5) else f'{self.ch(["++", "--"])}{v};'
        if k == 29:
            return f'printf("{self.ch(["%s|%d", "%5s %03d", "[%-3s] %x"])}\\n", {self.sexpr(1)}, abs({self.iexpr(1)}));'
        if k == 30:
            arrs = self.names({'aint', 'astr', 'aobj'}, '@', writable=True)
            arrs = [a for a in arrs if a not in self.frozen and a not in self.ro]
            if arrs:
                a = self.pick(arrs)
                return self.ch([f'$#{a[1:]} = $#{a[1:]} - 1 if {a};', f'$#{a[1:]} = -1 if scalar {a} > 5;', f'undef {a} if scalar({a}) > 4;'])
        if k == 31:
            v = self.names({'int'}, writable=True)
            if v:
                v = self.pick(v)
                return f'{v} > -100 or die "too small\\n";' if self.p(0.5) else f'{v} < 100000 or die "big\\n";'
        if k == 32:
            vs = self.names({'bool'}, writable=True)
            if vs:
                return f'{self.pick(vs)} = {self.bexpr(1)};'
        if k == 33:
            vs = self.names({'num'}, writable=True)
            if vs:
                v = self.pick(vs)
                return f'{v} {self.ch(["=", "+=", "-="])} {self.nexpr(1)};'
        if k == 34:
            vs = self.names({'sri'})
            if vs:
                r = self.pick(vs)
                return self.ch([f'{r}->$* += {self.iexpr(1)};', f'${{{r}}} = {self.iexpr(1)};', f'++{r}->$*;'])
        if k == 35:
            self.uses_rand = True
            return f'srand({self.r.randint(0, 99)});'
        return self.say_stmt(d)

    def say_stmt(self, d):
        items = []
        for _ in range(self.r.randint(1, 3)):
            kk = self.r.randrange(10)
            if kk < 3:
                items.append(self.iexpr(d))
            elif kk < 6:
                items.append(self.sexpr(d))
            elif kk == 6:
                items.append(self.nexpr(d))
            elif kk == 7:
                items.append(f'({self.bexpr(d)} ? "T" : "F")')
            else:
                lst = self.listexpr(d)
                items.append(f'join(",", {lst[0]})' if lst else '"-"')
        w = self.ch(['say', 'say', 'print'])
        tail = ', "\\n"' if w == 'print' else ''
        if self.where == 'top' and self.p(0.05):
            return f'say STDERR "err ", {items[0]};'
        return f'{w}("> ", {", ".join(items)}{tail});'

    def assign(self, d):
        opts = []
        if self.names({'int'}, writable=True):
            opts += ['i'] * 3
        if self.names({'str'}, writable=True):
            opts += ['s'] * 2
        if self.names({'aint', 'astr'}, '@', writable=True):
            opts += ['ae']
        if self.names({'hint', 'hstr'}, '%', writable=True):
            opts += ['he']
        if self.names({'rai'}):
            opts += ['re']
        if self.names({'rhs', 'rhi'}):
            opts += ['rhe']
        if not opts:
            return self.say_stmt(d)
        k = self.ch(opts)
        if k == 'i':
            v = self.pick(self.names({'int'}, writable=True))
            op = self.ch(['=', '=', '+=', '-=', '%=', '&=', '|=', '||=', '//=', '*='])
            if op == '*=':
                return f'{v} = ({v} * {self.r.randint(0, 4)}) % 1000;'
            if op == '%=':
                return f'{v} %= {self.ch(["3", "10", "-7"])};'
            if op in ('&=', '|='):
                return f'{v} = abs({v}) {op[0]} {self.r.randint(0, 31)};'
            return f'{v} {op} {self.iexpr(d)};'
        if k == 's':
            v = self.pick(self.names({'str'}, writable=True))
            op = self.ch(['=', '.=', '.=', '||=', 'x='])
            if op == 'x=':
                return f'{v} = substr({v} x 2, 0, 12);' if self.loops or self.where != 'top' else f'{v} x= {self.r.randint(0, 2)};'
            if op == '=' and (self.loops or self.where != 'top'):
                return f'{v} = substr({self.sexpr(d)}, 0, 30);'
            if op == '.=' and self.loops:
                return f'{v} = substr({v} . {self.sexpr(d)}, -12);' if self.p(0.5) else f'{v} .= {self.sexpr(0)} if length({v}) < 40;'
            return f'{v} {op} {self.sexpr(d)};'
        if k == 'ae':
            a = self.pick([a for a in self.names({'aint', 'astr'}, '@', writable=True)])
            if a in self.frozen:
                return self.say_stmt(d)
            kind = self.kind_of(a)[1:]
            # an index no further than one past the end: no hole
            return f'${a[1:]}[{self.iexpr(1)} % (scalar({a}) + 1)] = {self.value(kind, d)};'
        if k == 'he':
            h = self.pick(self.names({'hint', 'hstr'}, '%', writable=True))
            if h in self.frozen:
                return self.say_stmt(d)
            kind = self.kind_of(h)[1:]
            op = self.ch(['=', '='] + (['+=', '-='] if kind == 'int' else ['.=']))
            if op != '=':
                return f'${h[1:]}{{{self.hkey()}}} {op} {self.value(kind, d)};'
            return f'${h[1:]}{{{self.hkey()}}} = {self.value(kind, d)};'
        if k == 're':
            r = self.pick(self.names({'rai'}))
            return self.ch([f'{r}->[{self.r.randint(0, 2)} % (scalar({r}->@*) + 1)] = {self.iexpr(d)};', f'push({r}->@*, {self.iexpr(d)});', f'push @{{{r}}}, {self.iexpr(d)};'])
        r = self.pick(self.names({'rhs', 'rhi'}))
        kind = 'str' if self.kind_of(r) == 'rhs' else 'int'
        return f'{r}->{{{self.hkey()}}} = {self.value(kind, d)};'

    def array_stmt(self, d):
        arrs = [a for a in self.names({'aint', 'astr', 'aobj'}, '@', writable=True) if a not in self.frozen]
        if not arrs:
            return self.say_stmt(d)
        a = self.pick(arrs)
        kind = self.kind_of(a)[1:]
        k = self.r.randrange(8)
        if k < 3:
            return f'{self.ch(["push", "unshift"])}({a}, {self.value(kind, d)}{", " + self.value(kind, d) if self.p(0.3) else ""});'
        if kind == 'obj':
            return f'push({a}, {self.value(self.aobj.get(a, "obj:" + self.order[0]), d)});' if self.order else self.say_stmt(d)
        if k == 3:
            return f'say("popped ", {self.ch(["pop", "shift"])}({a}) // "none");'
        if k == 4:
            return f'my @{self.fresh("sp")} = splice({a}, {self.ch(["0", "1", "-1"])}, {self.r.randint(0, 2)});'
        if k == 5:
            lst = self.listexpr(d, kind)
            if lst:
                return f'{a} = ({lst[0]});'
        if k == 6:
            return f'{a} = sort {{ {"$a <=> $b" if kind == "int" else "$a cmp $b"} }} {a};'
        return f'{a} = reverse({a});'

    def hash_stmt(self, d):
        hs = [h for h in self.names({'hint', 'hstr'}, '%', writable=True) if h not in self.frozen]
        if not hs:
            return self.say_stmt(d)
        h = self.pick(hs)
        kind = self.kind_of(h)[1:]
        k = self.r.randrange(5)
        if k == 0:
            return f'delete ${h[1:]}{{{self.hkey()}}};'
        if k == 1:
            return f'say("has ", exists(${h[1:]}{{{self.hkey()}}}) ? 1 : 0, " of ", scalar(keys {h}));'
        if k == 2:
            v = self.value(kind, d)
            return f'{h} = ({", ".join(f"{w} => {self.value(kind, 0)}" for w in self.r.sample(WORDS, self.r.randint(0, 3)))});'
        if k == 3:
            return f'for my $k (sort keys {h}) {{ say("{h[1:]} $k=", ${h[1:]}{{$k}}); }}'
        return f'say(join(",", map {{ "$_=" . ${h[1:]}{{$_}} }} sort keys {h}));'

    def my_stmt(self, d):
        k = self.r.randrange(12)
        if k < 3:
            v = self.fresh('$i')
            st = f'my {v} = {self.iexpr(d)};'
            self.declare(v, 'int')
        elif k < 5:
            v = self.fresh('$s')
            st = f'my {v} = {self.sexpr(d)};'
            self.declare(v, 'str')
        elif k == 5:
            v = self.fresh('@a')
            lst = self.listexpr(d, 'int')
            st = f'my {v} = {lst[0] if lst else "(1, 2)"};'
            self.declare(v, 'aint')
        elif k == 6:
            v = self.fresh('@w')
            lst = self.listexpr(d, 'str')
            st = f'my {v} = {lst[0] if lst else "(\"a\")"};'
            self.declare(v, 'astr')
        elif k == 7:
            v = self.fresh('$b')
            st = f'my {v} = {self.bexpr(d)};'
            self.declare(v, 'bool')
        elif k == 8:
            v = self.fresh('$r')
            st = f'my {v} = [{", ".join(self.iexpr(1) for _ in range(self.r.randint(0, 3)))}];'
            self.declare(v, 'rai')
        elif k == 9 and self.order:
            c = self.ch(self.order)
            v = self.fresh('$o')
            st = f'my {v} = {self.new(c, d)};'
            self.declare(v, 'obj:' + c)
        elif k == 10:
            lst = self.listmatch(d)
            v1, v2 = self.fresh('$m'), self.fresh('$m')
            st = f'my ({v1}, {v2}) = {lst};'
            self.declare(v1, 'maybe')
            self.declare(v2, 'maybe')
            st += f' {v1} //= "u"; {v2} //= "u";'
            self.declare(v1, 'str')
            self.declare(v2, 'str')
        else:
            v = self.fresh('$n')
            st = f'my {v} = {self.nexpr(d)};'
            self.declare(v, 'num')
        return st

    def method_stmt(self, d):
        objs = self.names(lambda k: k.startswith('obj:'))
        if not objs or self.where != 'top':
            return None
        o = self.pick(objs)
        cls = self.classes[self.kind_of(o)[4:]]
        ms = cls.all_methods(self.classes)
        k = self.r.randrange(6)
        if k == 0:
            # a writer, chained
            ws = [m for m in ms if m.startswith('set_')]
            if ws:
                w = self.ch(ws)
                a = self.args(ms[w][0], d)
                return self.ch([f'{o}->{w}({a});', f'say({o}->{w}({a}) == {o} ? "same" : "other");', f'say(ref({o}->{w}({a})));',
                                f'{o}->{w}({a})->{w}({self.args(ms[w][0], d)});'])
        if k == 1 and o not in self.ro:
            return f'{o} = {self.new(self.kind_of(o)[4:], d)};'
        if k == 2 and o not in self.ro:
            # an argument that replaces the invocant: perl reads the
            # invocant when the call is made (T405, T429)
            withargs = [m for m, v in ms.items() if (v[0] if isinstance(v[0], int) else len(v[0])) >= 1 and v[1] in ('int', 'str', 'list-int', 'list-str')]
            if withargs:
                m = self.ch(withargs)
                np = ms[m][0] if isinstance(ms[m][0], int) else len(ms[m][0])
                rest = ''.join(', ' + self.iexpr(1) for _ in range(np - 1))
                swap = self.ch([f'({o} = {self.new(self.kind_of(o)[4:], 1)}) ? 1 : 0', f'ref({o} = {self.new(self.kind_of(o)[4:], 1)}) eq "x" ? 1 : 2'])
                return f'say("swap ", join(",", {o}->{m}({swap}{rest})));'
        m = self.ch(sorted(ms))
        np, kind, chg, lst = ms[m]
        call = f'{o}->{m}({self.args(np, d)})' if np else f'{o}->{m}'
        c = self.r.randrange(4)
        if kind == 'none' or c == 0:
            return call + ';'
        if kind.startswith('list'):
            return self.ch([f'say(join(",", {call}));', f'my @{self.fresh("l")} = {call};', f'say(scalar(my @{self.fresh("c")} = {call}));' if False else f'for my $e ({call}) {{ say("e ", $e); }}'])
        if kind.startswith('obj:'):
            return f'say(ref({call}));'
        if kind == 'bool':
            return f'say({call} ? "yes" : "no");'
        return f'say("{m}: ", {call});'

    def call_stmt(self, d):
        if not self.subs:
            return None
        fs = [f for f in self.subs if self.callable_sub(f)]
        if not fs:
            return None
        f = self.ch(fs)
        np, kind, lst = self.subs[f]
        prefix = 'main::' if self.where.startswith(('method', 'adjust')) else ''
        call = f'{prefix}{f}({self.args(np, d)})'
        c = self.r.randrange(5)
        if c == 0 or kind == 'none':
            return call + ';'
        if kind.startswith('list'):
            return self.ch([f'say(join(",", {call}));', f'my @{self.fresh("l")} = {call};'])
        if c == 1:
            return f'say({call}, {call});'
        return f'say("{f}: ", {call});'

    def risky(self):
        """A statement that may fault, and is meant to (RISK)."""
        refs = self.names(lambda k: k in ('rai', 'rhi', 'rhs', 'code', 'fh') or k.startswith('obj:'))
        opts = [lambda: f'say(~{self.iexpr(1)});', lambda: f'say({self.iexpr(1)} << -1);',
                lambda: 'my $u; say("u=", $u);', lambda: f'say(1 / ({self.iexpr(1)} - {self.iexpr(1)}));',
                lambda: f'say(substr({self.sexpr(1)}, 5));', lambda: f'say({self.sexpr(1)} + 1);']
        if refs:
            r = self.ch(refs)
            opts += [lambda: f'say("is ", {r});', lambda: f'say({r} + 0);', lambda: f'my %{self.fresh("rk")} = ({r} => 1);',
                     lambda: f'say(uc({r}));', lambda: f'say(sprintf("%s", {r}));', lambda: f'say(join(",", {r}, 1));']
        return self.ch(opts)()

    # ---- compound statements
    def block(self, d, n=None):
        self.push()
        stmts = []
        for _ in range(n if n is not None else self.r.randint(1, 4)):
            s = self.stmt(d - 1)
            if s:
                stmts.append(s)
        self.pop()
        return blk(stmts)

    def if_stmt(self, d):
        parts = [f'if ({self.bexpr(2)}) {{\n', self.block(d), '}']
        for _ in range(self.r.randint(0, 2) if self.p(0.3) else 0):
            parts += [f' elsif ({self.bexpr(2)}) {{\n', self.block(d), '}']
        if self.p(0.4):
            parts += [' else {\n', self.block(d), '}']
        if self.p(0.1):
            return [f'unless ({self.bexpr(2)}) {{\n', self.block(d), '}']
        return parts

    def label(self):
        lab = self.ch(['OUTER', 'ROW', 'L' + str(self.r.randint(1, 9))]) if self.p(0.3) else None
        if lab in self.labels:
            lab = None
        return lab

    def loop_block(self, d, lab, n=None):
        self.loops += 1
        self.labels.append(lab)
        b = self.block(d, n)
        self.labels.pop()
        self.loops -= 1
        return b

    def foreach(self, d):
        lst = self.listexpr(1)
        if not lst:
            return None
        text, kind = lst
        lab = self.label()
        # what the list names is frozen while the loop runs: the block
        # does not change it (D17), nor does anything it calls
        named = [w for w in self.visible() if w[0] in '@%' and w in text]
        saved = set(self.frozen)
        self.frozen |= set(named)
        if self.p(0.5):
            v = self.fresh('$e')
            self.push()
            self.declare(v, kind)
            self.ro.add(v)
            b = self.loop_block(d, lab)
            self.pop()
            head = f'for my {v} ({text}) {{\n'
        else:
            saved_t = self.topic
            self.topic = kind
            b = self.loop_block(d, lab)
            self.topic = saved_t
            head = f'for ({text}) {{\n'
        self.frozen = saved
        return [(lab + ': ' if lab else '') + head, b, '}']

    def counter(self):
        self.counters += 1
        return f'$k{self.counters}'

    def cfor(self, d):
        c = self.counter()
        lab = self.label()
        self.push()
        self.declare(c, 'int')
        self.ro.add(c)
        b = self.loop_block(d, lab)
        self.pop()
        return [(lab + ': ' if lab else '') + f'for (my {c} = 0; {c} < {self.r.randint(1, 4)}; {c}++) {{\n', b, '}']

    def while_stmt(self, d):
        c = self.counter()
        lab = self.label()
        self.ro.add(c)
        b = self.loop_block(d, lab)
        w = self.ch(['while', 'until'])
        n = self.r.randint(1, 4)
        test = f'{c} < {n}' if w == 'while' else f'{c} >= {n}'
        b['stmts'].insert(0, [f'{c}++;'])
        return [f'my {c} = 0;\n' + (lab + ': ' if lab else '') + f'{w} ({test}) {{\n', b, '}']

    def dowhile(self, d):
        c = self.counter()
        self.ro.add(c)
        self.loops += 1
        self.labels.append(None)
        b = self.block(d)
        self.labels.pop()
        self.loops -= 1
        # no last or next with no label in a do's block (D253)
        b['stmts'] = [s for s in b['stmts'] if not (len(s) == 1 and isinstance(s[0], str) and s[0].startswith(('last', 'next')))]
        b['stmts'].append([f'{c}++;'])
        return [f'my {c} = 0;\ndo {{\n', b, f'}} {self.ch(["while", "until"])} ({c} {self.ch(["<", ">="])} {self.r.randint(1, 3)});'.replace('until (' + c + ' <', 'until (' + c + ' >=').replace('while (' + c + ' >=', 'while (' + c + ' <')]

    def try_stmt(self, d):
        self.in_try += 1
        b = self.block(d)
        self.in_try -= 1
        k = self.r.randrange(4)
        objs = [c for c in self.order if 'msg' in self.classes[c].params]
        if k == 0 and objs:
            c = self.ch(objs)
            die = f'die {c}->new(msg => {self.sexpr(1)}) if {self.bexpr(1)};'
        elif k == 1:
            die = f'die "thrown ", {self.sexpr(1)}, "\\n" if {self.bexpr(1)};'
        elif k == 2:
            die = f'die "at line " if {self.bexpr(1)};'
        else:
            die = f'die [{self.iexpr(1)}] if {self.bexpr(1)};'
        b['stmts'].insert(self.r.randint(0, len(b['stmts'])), [die])
        e = self.fresh('$err')
        self.push()
        self.declare(e, 'any')
        catch = blk([[f'say("caught ", ref({e}) ? ref({e}) : {e});' if not objs else
                      f'if ({e} isa {objs[0]}) {{ say("obj ", {e}->msg) }} elsif (ref({e})) {{ say("ref ", ref({e})) }} else {{ print("str ", {e}) }}']])
        self.pop()
        return ['try {\n', b, f'}} catch ({e}) {{\n', catch, '}']

    def file_stmt(self):
        """Files in the run's own directory: written, closed, read back."""
        if self.has_log and (self.p(0.5) or not self.logs):
            self.logs += 1
            lg, name = self.fresh('$lg'), f'log{self.logs}.txt'
            stmts = [[f'my {lg} = Logf->new(path => "{name}");']]
            for _ in range(self.r.randint(1, 3)):
                stmts.append([self.ch([f'say("put ", {lg}->put({self.sexpr(1)}));', f'{lg}->put({self.iexpr(1)});',
                                       f'print {{ {lg}->handle }} "direct ", {self.iexpr(1)}, "\\n";',
                                       f'my $h{self.n} = {lg}->handle; say $h{self.n} "via ", {self.sexpr(1)};'])])
            stmts.append([f'say("done ", {lg}->done);'])
            g = self.fresh('$in')
            stmts.append([f"open(my {g}, '<', {lg}->path) or die \"cannot read: $!\\n\";"])
            stmts.append([f'my @l{self.n} = <{g}>; close({g}); print("{name}: ", @l{self.n});'])
            return ['{\n', blk(stmts), '}']
        self.files += 1
        name = f'f{self.files}.txt'
        h, g = self.fresh('$fh'), self.fresh('$in')
        lines = []
        for _ in range(self.r.randint(0, 3)):
            lines.append(self.ch([f'print {h} "s=", {self.sexpr(1)}, "\\n";', f'say {h} "i=", {self.iexpr(1)};', f'printf {h} "%s=%d\\n", {self.sexpr(1)}, {self.iexpr(1)};',
                                  f'print {{ {h} }} "x", {self.iexpr(0)}, "\\n";']))
        k = self.r.randrange(5)
        stmts = [[f"open(my {h}, '>', '{name}') or die \"cannot write {name}: $!\\n\";"]] + [[l] for l in lines]
        if k == 0:
            arr = self.fresh('@fhs')
            stmts += [[f'my {arr} = ({h});'], [f'my $o{self.n} = {arr}[0];'.replace(f'{arr}[0]', f'${arr[1:]}[0]')], [f'print $o{self.n} "via array\\n";']]
        stmts.append([f'close({h});'])
        if k == 1:
            stmts += [[f"open(my $ap{self.n}, '>>', '{name}') or die \"no\\n\";"], [f'say $ap{self.n} "appended";'], [f'close($ap{self.n});']]
        mode = self.r.randrange(3)
        stmts.append([f"open(my {g}, '<', '{name}') or die \"cannot read {name}: $!\\n\";"])
        if mode == 0:
            stmts.append([f'while (my $l = <{g}>) {{ chomp($l); say("{name}: ", $l); }}'])
        elif mode == 1:
            stmts.append([f'my @got{self.n} = <{g}>;'])
            stmts.append([f'say("{name} has ", scalar(@got{self.n}), " lines");'])
        else:
            stmts.append([f'my $first{self.n} = <{g}>;'])
            stmts.append([f'say("first ", defined($first{self.n}) ? $first{self.n} : "none\\n", "eof ", eof({g}) ? 1 : 0);'])
        stmts.append([f'close({g});'])
        if self.p(0.3):
            stmts.append([f"if (open(my $no{self.n}, '<', 'missing{self.n}.txt')) {{ say(\"there\") }} else {{ say(\"not there: $!\") }}"])
        return ['{\n', blk(stmts), '}']

    def stdin_stmt(self):
        self.stdin_used = True
        k = self.r.randrange(4)
        v = self.fresh('$line')
        if k == 0:
            st = f'my {v} = <STDIN>; {v} = "none\\n" unless defined({v}); chomp({v}); say("read [", {v}, "]");'
        elif k == 1:
            st = f'my @{v[1:]} = <STDIN>; say("rest ", scalar(@{v[1:]}));'
        elif k == 2:
            st = f'while (my {v} = <STDIN>) {{ chomp({v}); say("line ", length({v}), " ", {v} =~ /\\d/ ? "num" : "word"); last if length({v}) > 6; }}'
        else:
            st = f'say("eof ", eof(STDIN) ? 1 : 0);'
        return [st]

    # ---- subs and classes
    def kinds_of_params(self, n):
        return [self.ch(['int', 'int', 'str']) for _ in range(n)]

    def ret(self, kind, d):
        """The value a sub or method gives back, of its kind, often in a
        shape whose value moves with the context (T600, T720, T721)."""
        if kind == 'int':
            return self.iexpr(d)
        if kind == 'str':
            return self.sexpr(d)
        if kind == 'bool':
            return self.bexpr(d)
        if kind.startswith('obj:'):
            return self.new(kind[4:], d) if self.where != 'field' else 'undef'
        if kind.startswith('list'):
            lst = self.listexpr(d, kind[5:])
            return lst[0] if lst else '()'
        return None

    def sub_def(self, i):
        name = f'fn{LETTERS[i]}'
        np = self.r.randint(0, 3)
        kinds = self.kinds_of_params(np)
        kind = self.ch(['int', 'int', 'str', 'str', 'list-int', 'list-str', 'none', 'bool'])
        self.where = 'sub'
        self.cur_sub = name
        self.push()
        params = []
        for k in kinds:
            v = self.fresh('$p')
            params.append(v)
            self.declare(v, k)
        body = self.block(2, self.r.randint(1, 3))
        if kind != 'none':
            e = self.ret(kind, 2)
            if self.p(0.6):
                body['stmts'].append([f'return {e};'])
            else:
                body['stmts'].append([f'{e};' if not kind.startswith('list') else f'return {e};'])
        self.pop()
        self.where = 'top'
        self.cur_sub = None
        self.subs[name] = (kinds, kind, kind.startswith('list'))
        return [f'sub {name}({", ".join(params)}) {{\n', body, '}']

    def role_closure(self, names):
        """Every role a list of roles reaches, once each (D336)."""
        out = []
        def visit(r):
            if r in out:
                return
            out.append(r)
            for d in self.roles[r].does:
                visit(d)
        for r in names:
            visit(r)
        return out

    def role_def(self, i):
        """A role (step 17b; D332 to D337): fields of its own, read by its
        own code alone; methods that change them; an ADJUST; sometimes a
        required method its code calls; and `:does` of roles above it, so
        that diamonds come. No `my method`, which may not name a field
        (T827)."""
        name = self.ch(['Counted', 'Named', 'Shown', 'Tally', 'Keyed', 'Ranked']) + str(i)
        does = self.r.sample(self.role_order, self.r.randint(1, min(2, len(self.role_order)))) if self.role_order and self.p(0.5) else []
        role = Role(name, does)
        self.roles[name] = role
        low = name.lower()
        decls = []
        self.push()
        self.where = 'field'
        self.calls_forbidden = False
        self.mstack = set()
        self.called = set()
        for _ in range(self.r.randint(1, 3)):
            fk = self.ch(['int', 'int', 'str'])
            f = self.fresh('$rf')
            attrs = ''
            req = False
            if self.p(0.5):
                attrs += ' :param'
                req = self.p(0.3)
                role.params[f[1:]] = (f, fk, req)
            if self.p(0.4):
                attrs += ' :reader'
                role.readers[f[1:]] = fk
            default = '' if req else f' = {self.value(fk, 1)}'
            decls.append([f'field {f}{attrs}{default};'])
            self.declare(f, fk)
        pseudo = Class(name, None)
        self.where = 'method:' + name
        if self.p(0.3):
            need = f'{low}_need{self.fresh("")}'
            role.requires.append(need)
            decls.append([f'method {need};'])
        for j in range(self.r.randint(1, 3)):
            m = f'{low}_{self.ch(["get", "add", "show", "step", "bump"])}{j}'
            np = self.r.randint(0, 2)
            mk = self.ch(['int', 'int', 'str', 'str', 'list-int', 'none', 'bool'])
            role.methods[m] = (np, mk, True, mk.startswith('list'))
            self.push()
            self.mstack = {m}
            ps = []
            for _ in range(np):
                v = self.fresh('$q')
                ps.append(v)
                self.declare(v, 'int')
            self.declare('$self', 'obj:' + name)
            self.ro.add('$self')
            stmts = []
            for _ in range(self.r.randint(0, 3)):
                st = self.method_body_stmt(pseudo)
                if st:
                    stmts.append(st)
            if role.requires and self.p(0.6):
                stmts.append([f'say("{m} needs ", $self->{self.ch(role.requires)});'])
            if mk != 'none':
                e = self.ret(mk, 2)
                stmts.append([f'return {e};' if self.p(0.5) or mk.startswith('list') else f'{e}'])
            self.pop()
            sig = f'({", ".join(ps)})' if ps or self.p(0.5) else ''
            decls.append([f'method {m}{sig} {{\n', blk(stmts), '}'])
        if self.p(0.5):
            self.where = 'adjust:' + name
            self.push()
            self.declare('$self', 'obj:' + name)
            self.calls_forbidden = True
            stmts = [st for st in (self.method_body_stmt(pseudo) for _ in range(self.r.randint(1, 2))) if st]
            self.calls_forbidden = False
            self.pop()
            decls.append(['ADJUST {\n', blk(stmts), '}'])
        self.pop()
        self.where = 'top'
        self.role_order.append(name)
        head = f'role {name}{" :does(" + ", ".join(does) + ")" if does else ""} {{\n'
        return [head, blk(decls), '}']

    def class_def(self, i):
        name = self.ch(['Pt', 'Item', 'Box', 'Node', 'Acc', 'Err', 'Lg', 'Shape'])
        if name in self.classes:
            name = name + str(i)
        parent = self.ch(self.order) if self.order and self.p(0.5) else None
        cls = Class(name, parent)
        # Step 17b: roles, none its parent does (T802, T825); their
        # methods, readers and parameters are the class's, and each
        # requirement a method of the class's own, written below.
        inherited = self.class_roles.get(parent, []) if parent else []
        free = [r for r in self.role_order if not set(self.role_closure([r])) & set(inherited)]
        mine = self.r.sample(free, self.r.randint(1, min(2, len(free)))) if free and self.p(0.6) else []
        made_of = self.role_closure(mine)
        self.class_roles[name] = inherited + made_of
        needs = []
        for r in made_of:
            role = self.roles[r]
            cls.params.update(role.params)
            cls.methods.update(role.methods)
            cls.readers.update(role.readers)
            needs += [n for n in role.requires if n not in needs]
        if name.startswith('Err') or self.p(0.2):
            cls.params['msg'] = ('$msg', 'str', False)
        self.classes[name] = cls
        self.cur_class = name
        decls = []
        self.push()
        # fields of the parents are not seen here, nor are their methods' fields
        if 'msg' in cls.params:
            decls.append([f'field $msg :param :reader = {self.ch(SLIT)};'])
            cls.fields['$msg'] = 'str'
            cls.readers['msg'] = 'str'
            self.declare('$msg', 'str')
        self.where = 'field'
        self.calls_forbidden = False
        self.mstack = set()
        self.called = set()
        for j in range(self.r.randint(1, 4)):
            k = self.r.randrange(6)
            if k < 3:
                fk = self.ch(['int', 'int', 'str'])
                f = self.fresh('$f') if self.p(0.5) else '$' + self.ch(['n', 'x', 'name', 'v', 'count'])
                if f in cls.fields or (parent and f[1:] in self.classes[parent].all_params(self.classes)) or f[1:] in self.subs:
                    f = self.fresh('$f')
                attrs = ''
                req = False
                if self.p(0.6):
                    attrs += ' :param'
                    req = self.p(0.3)
                    pn = f[1:]
                    if pn in cls.all_params(self.classes):
                        attrs = ''
                    else:
                        cls.params[pn] = (f, fk, req)
                if self.p(0.5):
                    attrs += ' :reader'
                    if f[1:] in cls.all_methods(self.classes):
                        attrs = attrs.replace(' :reader', '')
                    else:
                        cls.readers[f[1:]] = fk
                if self.p(0.3):
                    attrs += ' :writer'
                    cls.methods['set_' + f[1:]] = ([fk], 'obj:' + name, True, False)
                # a default may read the fields above, and call a sub
                default = ''
                if not req:
                    op = ' =' if ' :param' not in attrs else self.ch([' =', ' //=', ' ||='])
                    default = f'{op} {self.value(fk, 1)}'
                decls.append([f'field {f}{attrs}{default};'])
                cls.fields[f] = fk
                self.declare(f, fk)
                if attrs.endswith(':writer') or ':writer' in attrs:
                    cls.methods['set_' + f[1:]] = ([fk], 'obj:' + name, True, False)
            elif k == 3:
                f = self.fresh('@items')
                ak = self.ch(['int', 'str'])
                lst = self.listexpr(0, ak)
                decls.append([f'field {f}{" :reader" if self.p(0.4) else ""} = {lst[0] if lst else "()"};'.replace(' :reader', ' :reader') ])
                if ':reader' in decls[-1][0]:
                    cls.readers[f[1:]] = 'list-' + ak
                cls.fields[f] = 'a' + ak
                self.declare(f, 'a' + ak)
            elif k == 4:
                f = self.fresh('%tab')
                hk = self.ch(['int', 'str'])
                decls.append([f'field {f} = ({", ".join(f"{w} => {self.value(hk, 0)}" for w in self.r.sample(WORDS, self.r.randint(0, 3)))});'])
                cls.fields[f] = 'h' + hk
                self.declare(f, 'h' + hk)
            else:
                f = self.fresh('$o')
                if self.order and self.order[0] != name:
                    c = self.ch([c for c in self.order if c != name])
                    decls.append([f'field {f} = {self.new(c, 0)};'])
                    cls.fields[f] = 'obj:' + c
                    self.declare(f, 'obj:' + c)
        # methods: each with a signature, a kind, and whether it changes a field
        self.where = 'method:' + name
        nmeth = self.r.randint(1, 4)
        planned = []
        for j in range(nmeth):
            m = self.ch(['get', 'add', 'show', 'total', 'step', 'describe', 'items', 'twice', 'keys', 'length', 'bump', 'all']) + ('' if self.p(0.5) else str(j))
            if m in cls.all_methods(self.classes) and (m in cls.methods or m in cls.readers):
                continue
            np = self.r.randint(0, 2)
            mk = self.ch(['int', 'int', 'str', 'str', 'list-int', 'list-str', 'none', 'bool'])
            if parent and m in self.classes[parent].all_methods(self.classes):
                pk = self.classes[parent].all_methods(self.classes)[m]
                np, mk = pk[0], pk[1]
            planned.append((m, np, mk))
            cls.methods[m] = (np, mk, True, mk.startswith('list'))
        if self.p(0.3):
            pm = self.fresh('hid')
            cls.private[pm] = 1
            planned.insert(0, ('&' + pm, 1, 'int'))
        for m, np, mk in planned:
            self.push()
            self.mstack = {m}
            ps = []
            for _ in range(np):
                v = self.fresh('$q')
                ps.append(v)
                self.declare(v, self.ch(['int', 'int']))
            self.declare('$self', 'obj:' + name)
            self.ro.add('$self')
            self.calls_forbidden = self.p(0.3)
            stmts = []
            for _ in range(self.r.randint(0, 3)):
                s = self.method_body_stmt(cls)
                if s:
                    stmts.append(s)
            if parent and m in self.classes[parent].all_methods(self.classes) and self.p(0.6) and not self.calls_forbidden:
                pnp = self.classes[parent].all_methods(self.classes)[m][0]
                pnp = pnp if isinstance(pnp, int) else len(pnp)
                sup = f'$self->SUPER::{m}({", ".join(ps[:pnp]) if len(ps) >= pnp else ", ".join(["1"] * pnp)})'
                if mk == 'none':
                    stmts.append([sup + ';'])
                elif mk.startswith('list'):
                    stmts.append([f'return ({sup}, {self.ret(mk, 1)});'])
                else:
                    stmts.append([f'return {sup};' if self.p(0.5) else f'my $sup{self.n} = {sup};'])
            if mk != 'none':
                e = self.ret(mk, 2)
                stmts.append([f'return {e};' if self.p(0.5) or mk.startswith('list') else f'{e}'])
            self.calls_forbidden = False
            self.pop()
            sig = f'({", ".join(ps)})' if ps or self.p(0.5) else ''
            if m.startswith('&'):
                decls.append([f'my method {m[1:]}{sig} {{\n', blk(stmts), '}'])
            else:
                decls.append([f'method {m}{sig} {{\n', blk(stmts), '}'])
        for need in needs:
            cls.methods[need] = (0, 'int', False, False)
            decls.append([f'method {need} {{ return {self.r.randint(0, 9)}; }}'])
        if self.p(0.5):
            self.where = 'adjust:' + name
            self.push()
            self.declare('$self', 'obj:' + name)
            self.calls_forbidden = True
            stmts = [s for s in (self.method_body_stmt(cls) for _ in range(self.r.randint(1, 2))) if s]
            if self.p(0.4) and self.subs:
                c = self.call(self.ch(['int', 'str']), 1)
                if c:
                    stmts.append([f'my $adj{self.n} = {c};'])
            self.calls_forbidden = False
            self.pop()
            decls.append(['ADJUST {\n', blk(stmts), '}'])
        self.pop()
        self.where = 'top'
        self.cur_class = None
        self.order.append(name)
        head = f'class {name}{" :isa(" + parent + ")" if parent else ""}{" :does(" + ", ".join(mine) + ")" if mine else ""} {{\n'
        return [head, blk(decls), '}']

    def method_body_stmt(self, cls):
        """A statement in a method or ADJUST: fields read and changed."""
        self.recent = []
        k = self.r.randrange(10)
        sc = [f for f, kk in self.visible().items() if f[0] == '$' and kk in ('int', 'str') and f not in self.ro]
        arrs = [f for f, kk in self.visible().items() if f[0] == '@' and kk in ('aint', 'astr')]
        hs = [f for f, kk in self.visible().items() if f[0] == '%' and kk in ('hint', 'hstr')]
        if k < 3 and sc:
            v = self.pick(sc)
            kk = self.kind_of(v)
            if kk == 'int':
                return [self.ch([f'{v} += {self.iexpr(1)};', f'{v}++;', f'{v} = ({v} * 3 + {self.iexpr(1)}) % 100;'])]
            return [f'{v} = substr({v} . {self.sexpr(1)}, -10);']
        if k < 5 and arrs and not self.calls_forbidden:
            a = self.pick(arrs)
            kk = self.kind_of(a)[1:]
            return [self.ch([f'push({a}, {self.value(kk, 1)});', f'shift({a}) if scalar({a}) > 3;', f'{a} = reverse({a});'])]
        if k < 6 and hs and not self.calls_forbidden:
            h = self.pick(hs)
            kk = self.kind_of(h)[1:]
            return [f'${h[1:]}{{{self.hkey()}}} = {self.value(kk, 1)};']
        if k < 7 and arrs and self.calls_forbidden:
            a = self.pick(arrs)
            t = self.fresh('$t')
            return [f'my {t} = 0; {t} += length($_) for {a}; say("{a[1:]} ", {t});']
        if k < 8 and cls.private and not self.calls_forbidden and self.where.startswith('method'):
            pm = self.ch(sorted(cls.private))
            if ('&' + pm) not in self.mstack:
                return [f'say("hid ", $self->&{pm}({self.iexpr(1)}));']
        if k < 9:
            if self.where.startswith('method') and self.p(0.15):
                # a die through the frames of method calls, maybe caught
                return [f'die "stopped in {cls.name}\\n" if {self.bexpr(1)};']
            return [f'say("in {cls.name} ", {self.sexpr(1) if self.p(0.5) else self.iexpr(1)});']
        return None

    # ---- the program
    def program(self):
        top = blk()
        self.cur_sub = None
        self.cur_class = None
        self.calls_forbidden = False
        self.mstack = set()
        self.called = set()
        self.aobj = {}
        decls = []
        for _ in range(self.r.randint(2, 6)):
            decls.append([self.my_stmt(1)])
        if self.p(0.3):
            v = self.fresh('@args')
            decls.append([f'my {v} = @ARGV;'])
            self.declare(v, 'astr')
            if self.p(0.5):
                decls.append([self.ch(['say("first ", shift(@ARGV) // "none");', 'push(@ARGV, "more"); say(scalar(@ARGV));', 'say(join("|", reverse(@ARGV)));'])])
        if self.p(0.4):
            v = self.fresh('$c')
            decls.append([f'my {v} = sub ($x) {{ return $x + {self.ileaf()}; }};'])
            self.declare(v, 'code')
        if self.p(0.3):
            v = self.fresh('$hr')
            decls.append([f'my {v} = {{{", ".join(f"{w} => {self.ch(SLIT)}" for w in self.r.sample(WORDS, 2))}}};'])
            self.declare(v, 'rhs')
        if self.p(0.3):
            v = self.fresh('%h')
            decls.append([f'my {v} = ({", ".join(f"{w} => {self.ilit()}" for w in self.r.sample(WORDS, self.r.randint(1, 3)))});'])
            self.declare(v, 'hint')
        if self.p(0.25):
            v = self.fresh('$sr')
            i = self.names({'int'})
            if i:
                decls.append([f'my {v} = \\{self.ch(i)};'])
                self.declare(v, 'sri')
        subs = [self.sub_def(i) for i in range(self.r.randint(0, 3))]
        ncls = self.r.randint(0, 4) if self.p(0.7) else 0
        # Step 17b: in half the programs with classes, roles first.
        roles = [self.role_def(i) for i in range(self.r.randint(1, 4))] if ncls and self.p(0.5) else []
        classes = roles + [self.class_def(i) for i in range(ncls)]
        # A role that requires a method and that no class does: a class of
        # its own, which meets the requirement, since the language reads a
        # role's code where it stands and its call of the required method
        # must reach a method of that name (D172, D335).
        done = {r for rs in self.class_roles.values() for r in rs}
        for r in self.role_order:
            needs = [n for x in self.role_closure([r]) for n in self.roles[x].requires]
            if r in done or not needs:
                continue
            name = self.fresh('Uses')
            classes.append([f'class {name} :does({r}) {{\n', blk([[f'method {n} {{ return 1; }}'] for n in dict.fromkeys(needs)]), '}'])
            done.update(self.role_closure([r]))
        objdecls = []
        for c in self.order:
            if self.p(0.8):
                v = self.fresh('$o')
                objdecls.append([f'my {v} = {self.new(c, 1)};'])
                self.declare(v, 'obj:' + c)
        objs = [n for n, k in self.visible().items() if k.startswith('obj:')]
        if objs and self.p(0.4):
            o = self.ch(objs)
            ms = [m for m, v in self.classes[self.kind_of(o)[4:]].all_methods(self.classes).items() if v[1] == 'int' and (v[0] == 0 or v[0] == [] )]
            if ms:
                v = self.fresh('$c')
                objdecls.append([f'my {v} = sub ($x) {{ return $x + {o}->{self.ch(ms)}; }};'])
                self.declare(v, 'code')
        if self.p(0.2):
            self.has_log = True
        if self.order and self.p(0.4):
            v = self.fresh('@objs')
            c = self.ch(self.order)
            objdecls.append([f'my {v} = ({self.new(c, 0)}, {self.new(c, 0)});'])
            self.declare(v, 'aobj')
            self.aobj[v] = 'obj:' + c
        body = []
        # `does` of each object and some roles (D333): 1 or an empty string.
        if self.role_order:
            for v, k in sorted(self.visible().items()):
                if k.startswith('obj:') and v[0] == '$' and self.p(0.5):
                    r = self.ch(self.role_order)
                    body.append([f'say("{v[1:]} does {r} ", ({v} does {r}) ? 1 : 0);'])
        for _ in range(self.r.randint(5, 16)):
            s = self.stmt(3)
            if s:
                body.append(s)
        if self.has_log and not self.logs:
            body.insert(self.r.randint(0, len(body)), self.file_stmt())
        if self.order and any(v == 'aobj' for v in self.visible().values()):
            a = [n for n, k in self.visible().items() if k == 'aobj'][0]
            c = self.aobj[a][4:]
            ms = [m for m, v in self.classes[c].all_methods(self.classes).items() if v[1] in ('int', 'str') and v[0] == 0]
            if ms:
                body.append([f'for my $ob ({a}) {{\n', blk([[f'say("each ", $ob->{self.ch(ms)});']]), '}'])
            ims = [m for m, v in self.classes[c].all_methods(self.classes).items() if v[1] == 'int' and v[0] in (0, [])]
            if ims:
                # methods called from a sort's block, in perl's order of comparing (D82, D83)
                m1, m2 = self.ch(ims), self.ch(ims)
                body.append([f'say("sorted ", join(",", map {{ $_->{m1} }} sort {{ $a->{m1} <=> $b->{m1} || $b->{m2} <=> $a->{m2} }} {a}));'])
                body.append([f'say("best ", join(",", map {{ ref($_) }} grep {{ $_->{m2} > {self.r.randint(-2, 5)} }} {a}));'])
        # the last word: every variable, in a form that cannot fault
        tail = []
        for v, k in sorted(self.scopes[0].items()):
            if k in ('int', 'str', 'num'):
                tail.append([f'say("{v[1:]}=", {v});'])
            elif k == 'bool':
                tail.append([f'say("{v[1:]}=", {v} ? 1 : 0);'])
            elif k in ('aint', 'astr'):
                tail.append([f'say("{v[1:]}=", join(",", {v}));'])
            elif k in ('hint', 'hstr'):
                tail.append([f'say("{v[1:]}=", join(",", map {{ "$_=" . ${v[1:]}{{$_}} }} sort keys {v}));'])
            elif k.startswith('obj:'):
                tail.append([f'say("{v[1:]}=", ref({v}));'])
        if self.p(0.15):
            tail.append([f'exit {self.r.randint(0, 3)};'])
        if self.has_log:
            classes.append(['class Logf {\n', blk([['field $path :param :reader;'], ['field $fh;'], ['field $n = 0;'],
                                                    ['ADJUST { open($fh, \'>>\', $path) or die "no log\\n"; }'],
                                                    ['method put($s) { $n++; print $fh $s, "\\n"; return $n }'],
                                                    ['method handle { return $fh }'],
                                                    ['method done { close($fh); return $n }']]), '}'])
        top['stmts'] = decls + subs + classes + objdecls + body + tail
        head = 'use v5.42;\n'
        if self.order or self.has_log or self.role_order:
            head += "use experimental 'class';\n"
        if self.uses_rand:
            head += f'srand({self.r.randint(1, 1000)});\n'
        io = {'stdin': self.ch(STDINS).encode() if self.stdin_used or self.p(0.2) else b'',
              'args': self.r.sample(['a', 'bb', '7', 'x y', '-n'], self.r.randint(0, 3)), 'env': {'FZ_A': 'one'}}
        top['io'] = io
        top['safe'] = self.safe
        return head, top


def generate(seed, risk=None):
    r = random.Random(seed * 7 + 1)
    return Typed(seed, risk if risk is not None else r.random() < 0.125).program()


if __name__ == '__main__':
    import gen
    head, top = generate(int(sys.argv[1]))
    print(gen.render(head, top)[0], end='')

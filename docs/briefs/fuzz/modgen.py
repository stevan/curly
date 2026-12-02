#!/usr/bin/env python3
"""Programs of several files, for the differential fuzzer (step 18a; D344
to D346): a main file and a random graph of modules, each a package of
subs, a file of classes, or a role, with variables of its own, statements
that run as it loads, and calls into the files it uses. modrun.py compiles
each, runs it, and holds it to perl.

    python3 docs/briefs/fuzz/modgen.py SEED [DIR]    # write one, to see it

A program is written to be one the language takes: a sub calls only what
was written before it or what its file uses, every value is a small whole
number or a string, and every call has its brackets. Two programs in three
are then **mutated**, one or two ways, into what the rules of 18a are
about: a `use` dropped, moved below a statement or closed into a cycle, a
package renamed or left out, a module shadowed in a second directory, a
sub named as a class, a name of a file the file does not use. A mutated
program may be refused, may die under perl, or may run: the judge asks
only that one that compiles and runs without a fault prints what perl
prints.
"""
import random
import sys

NAMES = ['Alpha', 'Beta', 'Gamma', 'Delta', 'Omega', 'Geo::Point', 'Geo::Shape', 'Util::Str', 'Util::Num', 'Data::Store', 'Data::Store::Row', 'Core']
SUBS = ['calc', 'bump', 'show', 'tally', 'total', 'label', 'twice', 'blend', 'peek', 'grow', 'mark', 'fold']
METHODS = ['area', 'name', 'scale', 'describe', 'weight', 'merge', 'report', 'step']
WORDS = ['red', 'green', 'blue', 'north', 'south', 'left', 'right', 'up', 'down']


class Sub:
    def __init__(self, whole, pkg, plain, nparams, kind, file, exported=False):
        self.whole, self.pkg, self.plain, self.nparams, self.kind, self.file = whole, pkg, plain, nparams, kind, file
        # Marked `:export` (step 18d, D350).
        self.exported = exported


class Cls:
    def __init__(self, name, file):
        self.name, self.file = name, file
        self.params = []        # required :param names, the parents' too
        self.methods = {}       # name -> (nparams, kind)
        self.classsub = None    # a class method that makes one, or None
        self.parent = None
        self.roles = []


class File:
    def __init__(self, name, path):
        self.name, self.path = name, path
        self.uses = []          # Files
        self.imports = {}       # a plain name -> the Sub of a used file it is here (step 18d)
        self.package = 'main'
        self.subs = []          # Sub, in the order written
        self.classes = []
        self.roles = []         # (name, method, kind)
        self.has_count = False
        self.lines = []
        self.pragmas = []
        self.tmp = 0


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.seed = seed
        self.roles = False

    # ---- what a file sees
    def seen_files(self, f):
        return [f] + f.uses

    def subs_for(self, f, before=None):
        """The subs code in `f` may call: its own written so far, and
        those of the files it uses."""
        own = f.subs if before is None else f.subs[:before]
        return own + [s for u in f.uses for s in u.subs]

    def classes_for(self, f, upto=None):
        own = f.classes if upto is None else f.classes[:upto]
        return own + [c for u in f.uses for c in u.classes]

    # ---- expressions: a small whole number, or a string
    def call(self, f, s, where, depth):
        args = ', '.join(self.num(f, where, depth + 1) for _ in range(s.nparams))
        if f.imports.get(s.plain) is s and self.r.random() < 0.75:
            # An import is its bare name anywhere in the file: in a class
            # and in a block of another package too (D350).
            name = s.plain
        elif where['class'] is not None:
            # In a class a bare name is the class's package's (T422).
            name = s.whole if '::' in s.whole else 'main::' + s.whole
        elif s.pkg == where['pkg'] and self.r.random() < 0.6:
            name = s.plain
        elif s.pkg == 'main':
            # (Only main's own code names main's subs, and bare when its
            # file has no package line.)
            # In a block of another package a bare name is the block's.
            name = s.plain if where['pkg'] == 'main' and self.r.random() < 0.5 else 'main::' + s.plain
        else:
            name = s.whole
        return f'{name}({args})'

    def num(self, f, where, depth=0):
        r = self.r
        pool = ['lit', 'lit']
        if where['params']:
            pool += ['param'] * 3
        if f.has_count and not where.get('nostate'):
            pool += ['count', 'log']
        if where['fields']:
            pool += ['field'] * 2
        if depth < 2:
            pool += ['add', 'mul', 'tern']
            if any(s.kind == 'int' for s in where['subs']):
                pool += ['call'] * 3
        k = r.choice(pool)
        if k == 'param':
            return '$' + r.choice(where['params'])
        if k == 'count':
            return '$count'
        if k == 'log':
            return 'scalar(@log)'
        if k == 'field':
            return '$' + r.choice(where['fields'])
        if k == 'add':
            return f'({self.num(f, where, depth + 1)} + {self.num(f, where, depth + 1)}) % 997'
        if k == 'mul':
            return f'({self.num(f, where, depth + 1)} * {r.randint(2, 5)}) % 991'
        if k == 'tern':
            return f'({self.num(f, where, depth + 1)} > {r.randint(1, 40)} ? {self.num(f, where, depth + 1)} : {r.randint(0, 9)})'
        if k == 'call':
            return self.call(f, r.choice([s for s in where['subs'] if s.kind == 'int']), where, depth)
        return str(r.randint(0, 50))

    def text(self, f, where, depth=0):
        r = self.r
        # (In a module with no package line `__PACKAGE__` is the using
        # file's, and refused outside a class or a block: T879, which this
        # fuzzer found.)
        pool = ['lit', 'num'] + ([] if where.get('bare') else ['pkg'])
        if depth < 2:
            pool += ['cat', 'interp']
            if any(s.kind == 'str' for s in where['subs']):
                pool += ['call'] * 2
        k = r.choice(pool)
        if k == 'num':
            return self.num(f, where, depth + 1)
        if k == 'pkg':
            return '__PACKAGE__'
        if k == 'cat':
            return f'{self.text(f, where, depth + 1)} . "-" . {self.text(f, where, depth + 1)}'
        if k == 'interp' and where['params']:
            return f'"{r.choice(WORDS)} ${r.choice(where["params"])}"'
        if k == 'call':
            return self.call(f, r.choice([s for s in where['subs'] if s.kind == 'str']), where, depth)
        return f'"{r.choice(WORDS)}"'

    def value(self, f, where, kind):
        return self.num(f, where) if kind == 'int' else self.text(f, where)

    # ---- declarations
    def sub(self, f, pkg, plain, indent=''):
        r = self.r
        whole = plain if pkg == 'main' else f'{pkg}::{plain}'
        nparams = r.randint(0, 2)
        kind = r.choice(['int', 'int', 'str'])
        params = ['p', 'q'][:nparams]
        where = {'pkg': pkg, 'class': None, 'params': params, 'fields': [], 'subs': self.subs_for(f)}
        body = []
        if f.has_count and r.random() < 0.5:
            body.append('$count = ($count + 1) % 1000;')
        if f.has_count and r.random() < 0.3:
            body.append(f'push @log, "{plain}";')
        if r.random() < 0.4:
            body.append(f'my $v = {self.num(f, where)};')
            where = {**where, 'params': params + ['v']}
        body.append(f'return {self.value(f, where, kind)};')
        # A sub of a module's own package may be exported (D350).
        exported = f.path != 'main.pl' and pkg == f.name and indent == '' and r.random() < 0.6
        f.lines.append(f'{indent}sub {plain}{" :export " if exported else ""}({", ".join("$" + p for p in params)}) {{')
        f.lines += [f'{indent}    {b}' for b in body]
        f.lines.append(f'{indent}}}')
        s = Sub(whole, pkg, plain, nparams, kind, f, exported)
        f.subs.append(s)
        return s

    def new(self, f, c, where):
        """An expression that makes a `c`."""
        pairs = ', '.join(f'{p} => {self.num(f, where, 1)}' for p in c.params)
        if c.classsub and not c.params and self.r.random() < 0.3:
            return f'{c.name}->{c.classsub}()'
        return f'{c.name}->new({pairs})'

    def cls(self, f, name, role=None):
        r = self.r
        c = Cls(name, f)
        head = f'class {name}'
        parents = [p for p in self.classes_for(f) if p.name != name]
        if parents and r.random() < 0.4:
            c.parent = r.choice(parents)
            c.params = list(c.parent.params)
            c.methods = dict(c.parent.methods)
            c.roles = list(c.parent.roles)
            head += f' :isa({c.parent.name})'
        avail = [ro for u in self.seen_files(f) for ro in u.roles if ro[0] not in [x[0] for x in c.roles] and ro[1] not in c.methods]
        if avail and r.random() < 0.6:
            ro = r.choice(avail)
            c.roles.append(ro)
            c.methods[ro[1]] = (1, ro[2])
            head += f' :does({ro[0]})'
        f.lines.append(head + ' {')
        fields = []
        self.tags = getattr(self, 'tags', 0) + 1
        tag = f'n{self.tags}{f.name.replace("::", "").lower()[:4]}'
        if r.random() < 0.7:
            p = f'p_{tag}'
            f.lines.append(f'    field ${p} :param :reader;')
            c.params.append(p)
            c.methods[p] = (0, 'int')
            fields.append(p)
        where0 = {'pkg': f.package, 'class': name, 'params': [], 'fields': list(fields), 'subs': self.subs_for(f)}
        if r.random() < 0.6:
            d = f'd_{tag}'
            f.lines.append(f'    field ${d} = {self.num(f, where0)};')
            fields.append(d)
        if f.has_count and r.random() < 0.5:
            f.lines += ['    ADJUST {', '        $count = ($count + 7) % 1000;', f'        push @log, "new {name}";', '    }']
        for m in r.sample(METHODS, r.randint(1, 3)):
            if m in c.methods and c.parent is None:
                continue
            nparams, kind = c.methods.get(m, (r.randint(0, 1), r.choice(['int', 'str'])))
            if any(m == ro[1] for ro in c.roles):
                continue
            params = ['x'][:nparams]
            where = {'pkg': f.package, 'class': name, 'params': params, 'fields': fields, 'subs': self.subs_for(f)}
            expr = self.value(f, where, kind)
            if kind == 'int' and c.params and r.random() < 0.4:
                expr = f'($self->{c.params[0]} + {expr}) % 983'
            if kind == 'str' and r.random() < 0.3:
                expr = f'__CLASS__ . ":" . {expr}'
            f.lines += [f'    method {m}({", ".join("$" + p for p in params)}) {{', f'        return {expr};', '    }']
            c.methods[m] = (nparams, kind)
        if not c.params and r.random() < 0.4:
            c.classsub = 'build'
            f.lines += ['    sub build($class) {', '        return $class->new;', '    }']
        elif c.parent is not None and c.parent.classsub and not c.params:
            c.classsub = c.parent.classsub
        f.lines.append('}')
        f.classes.append(c)
        return c

    def role(self, f, name):
        r = self.r
        m = 'role_' + name.replace('::', '').lower()
        kind = r.choice(['int', 'str'])
        where = {'pkg': f.package, 'class': name, 'params': ['x'], 'fields': ['rk'], 'subs': self.subs_for(f)}
        f.lines += [f'role {name} {{', f'    field $rk = {r.randint(1, 9)};', f'    method {m}($x) {{']
        if f.has_count and r.random() < 0.6:
            f.lines.append('        $count = ($count + $rk) % 1000;')
        expr = self.value(f, where, kind)
        if kind == 'str':
            expr = f'__PACKAGE__ . "/" . {expr}'
        f.lines += [f'        return {expr};', '    }', '}']
        f.roles.append((name, m, kind))
        self.roles = True

    # ---- statements at a file's top level
    def statements(self, f, n):
        r = self.r
        where = {'pkg': f.package, 'class': None, 'params': [], 'fields': [], 'subs': self.subs_for(f), 'bare': f.package == 'main' and f.path != 'main.pl'}
        for _ in range(n):
            k = r.choice(['say', 'say', 'saytext', 'count', 'object', 'object', 'loop', 'try', 'warn', 'ref', 'closure', 'where'])
            if k == 'say':
                f.lines.append(f'say "{f.name}: ", {self.num(f, where)};')
            elif k == 'saytext':
                f.lines.append(f'say "", {self.text(f, where)};')
            elif k == 'count' and f.has_count:
                f.lines.append(f'$count = {self.num(f, where)};')
            elif k == 'object' and self.classes_for(f):
                c = r.choice(self.classes_for(f))
                f.tmp += 1
                v = f'o{f.tmp}'
                f.lines.append(f'my ${v} = {self.new(f, c, where)};')
                for m, (nparams, kind) in r.sample(sorted(c.methods.items()), min(len(c.methods), r.randint(1, 3))):
                    f.lines.append(f'say "{c.name}->{m}: ", ${v}->{m}({self.num(f, where, 1) if nparams else ""});')
                if r.random() < 0.4:
                    other = r.choice(self.classes_for(f))
                    f.lines.append(f'say ${v} isa {other.name} ? "isa {other.name}" : "not {other.name}";')
                if r.random() < 0.3:
                    f.lines.append(f'say ref(${v});')
            elif k == 'loop' and f.has_count:
                f.lines += [f'for my $i (1 .. {r.randint(2, 4)}) {{', f'    $count = ($count + {self.num(f, {**where, "params": ["i"]})}) % 1000;', '}']
            elif k == 'try':
                f.lines += ['try {', f'    die "caught in {f.name}\\n" if {self.num(f, where)} >= 0;', '}', 'catch ($e) {', '    print "try: $e";', '}']
            elif k == 'warn':
                f.lines.append(f'warn "warned in {f.name}\\n";')
            elif k == 'ref' and where['subs']:
                s = r.choice(where['subs'])
                if s.pkg != 'main' or f.package == 'main':
                    f.tmp += 1
                    name = s.whole if s.pkg != 'main' else ('main::' + s.plain if r.random() < 0.5 else s.plain)
                    if f.imports.get(s.plain) is s and r.random() < 0.7:
                        name = s.plain
                    if s.pkg == f.package and s.pkg != 'main' and r.random() < 0.5:
                        name = s.plain
                    args = ', '.join(str(r.randint(0, 9)) for _ in range(s.nparams))
                    f.lines += [f'my $r{f.tmp} = \\&{name};', f'say "ref: ", $r{f.tmp}->({args});']
            elif k == 'closure' and f.has_count:
                f.tmp += 1
                f.lines += [f'my $c{f.tmp} = sub ($d) {{', '    $count = ($count + $d) % 1000;', '    return $count;', '};', f'say "closure: ", $c{f.tmp}->({r.randint(1, 9)});']
            elif k == 'where':
                f.lines.append('say __FILE__, " ", __LINE__' + ('' if where['bare'] else ', " ", __PACKAGE__') + ';')

    def file(self, f, main=False):
        r = self.r
        kind = 'pkg' if main and r.random() < 0.15 else 'plain' if main else r.choice(['pkg', 'pkg', 'pkg', 'cls', 'cls', 'role'])
        f.kind = kind
        if kind == 'pkg':
            f.package = 'App' if main else f.name
        # What the file imports (step 18d): some of what each file it uses
        # exports, a name once; no sub of the file then has such a name.
        for u in f.uses:
            for s in u.subs:
                if s.exported and s.plain not in f.imports and r.random() < 0.6:
                    f.imports[s.plain] = s
        free = [x for x in SUBS if x not in f.imports]
        f.has_count = r.random() < 0.8
        if f.has_count:
            f.lines += [f'my $count = {r.randint(0, 20)};', 'my @log = ();']
        if r.random() < 0.6:
            f.lines.append(f'say "loading {f.name}";')
        if kind == 'role':
            self.role(f, f.name)
            if r.random() < 0.5:
                self.cls(f, f.name + '::Impl')
        # A file of classes has no package line, so its subs are in blocks.
        plains = r.sample(free, min(len(free), r.randint(1, 4)))
        if kind in ('pkg', 'plain'):
            for p in plains:
                self.sub(f, f.package, p)
                if r.random() < 0.25:
                    self.statements(f, 1)
        if kind == 'cls' or (kind in ('pkg', 'plain') and r.random() < 0.45):
            names = [f.name] if kind == 'cls' else []
            names += [f'{f.name if not main else "Local"}::{x}' for x in r.sample(['Item', 'Part', 'Node'], r.randint(0 if names else 1, 2))]
            for n in names:
                if not (kind == 'pkg' and n == f.package):
                    self.cls(f, n)
        if r.random() < (0.7 if kind == 'cls' else 0.3):
            pkg = f'{f.name if not main else "Local"}::Fn'
            f.lines.append(f'package {pkg} {{')
            for p in r.sample(free, min(len(free), r.randint(1, 2))):
                self.sub(f, pkg, p, '    ')
            f.lines.append('}')
        if f.has_count and kind in ('pkg', 'plain') and 'tally' not in f.imports and 'tally' not in [s.plain for s in f.subs]:
            exported = not main and kind == 'pkg' and r.random() < 0.5
            f.lines += [f'sub tally{" :export " if exported else ""}() {{', '    return $count . "/" . scalar(@log);', '}']
            f.subs.append(Sub('tally' if f.package == 'main' else f'{f.package}::tally', f.package, 'tally', 0, 'str', f, exported))
        self.statements(f, r.randint(2, 6) if not main else r.randint(5, 12))
        if main:
            where = {'pkg': f.package, 'class': None, 'params': [], 'fields': [], 'subs': self.subs_for(f)}
            for s in self.subs_for(f):
                if s.plain == 'tally':
                    f.lines.append(f'say "{s.whole}: ", {self.call(f, s, where, 0)};')
            if r.random() < 0.15:
                f.lines.append(r.choice(['die "the end\\n";', 'die "the end";', 'exit 3;']))

    def use_line(self, f, u):
        names = [n for n, s in f.imports.items() if s.file is u]
        if not names:
            return f'use {u.name};' if self.r.random() < 0.9 else f'use {u.name} ();'
        k = self.r.choice(['qw', 'qw', 'qw', 'str', 'bracket'])
        if k == 'qw':
            return f'use {u.name} qw({" ".join(names)});'
        quoted = ', '.join(f"'{n}'" if self.r.random() < 0.5 else f'"{n}"' for n in names)
        return f'use {u.name} {quoted};' if k == 'str' else f'use {u.name} ({quoted});'

    def render(self, f, main=False):
        head = ['use v5.42;']
        if self.open:
            head.append("use open ':std', ':encoding(UTF-8)';")
        if f.classes or f.roles or any(l.startswith(('class ', 'role ')) for l in f.lines):
            head.append("use experimental 'class';")
        pkg = [f'package {f.package};'] if f.package != 'main' else []
        uses = [self.use_line(f, u) for u in f.uses]
        # perl takes the package line before or after the `use` lines.
        top = pkg + uses if self.r.random() < 0.5 else uses + pkg
        return '\n'.join(head + top + f.lines) + '\n'

    def program(self):
        r = self.r
        n = r.choice([1, 2, 2, 3, 3, 4, 5, 6, 8])
        mods = [File(name, 'lib/' + name.replace('::', '/') + '.pm') for name in r.sample(NAMES, n)]
        main = File('main', 'main.pl')
        self.open = r.random() < 0.1
        # A file uses files after it in the list: no cycle.
        for i, f in enumerate(mods):
            later = mods[i + 1:]
            f.uses = r.sample(later, r.randint(0, min(len(later), 3))) if later else []
        main.uses = r.sample(mods, r.randint(1, len(mods)))
        for j, f in enumerate(mods):
            if not any(f in g.uses for g in mods[:j]) and f not in main.uses:
                main.uses.append(f)
        # Written leaf first, so that a file knows what the files it uses hold.
        for f in reversed(mods):
            self.file(f)
        self.file(main, main=True)
        self.mods, self.main = mods, main
        files = {f.path: self.render(f) for f in mods}
        files['main.pl'] = self.render(main, main=True)
        return files

    # ---- the mutations: a program the rules of 18a are about
    def mutate(self, files):
        r = self.r
        incs = ['lib']
        done = []
        mods = self.mods
        paths = [f.path for f in mods]
        def lines(p):
            return files[p].split('\n')
        def put(p, ls):
            files[p] = '\n'.join(ls)
        def uses_in(p):
            return [i for i, l in enumerate(lines(p)) if l.startswith('use ') and l[4:5].isupper()]
        for _ in range(r.choice([1, 1, 2])):
            k = r.choice(['drop-use', 'use-below', 'cycle', 'swap-uses', 'shadow', 'rename-package', 'drop-package', 'sub-as-class',
                          'names-main', 'bare-call', 'tail', 'open-in-one', 'unseen', 'die-at-load', 'reopen-package', 'same-plain-name', 'use-list', 'second-package',
                          # Step 18d's (D350).
                          'drop-export', 'import-more', 'import-less', 'import-clash', 'import-clash-method', 'export-tight', 'export-elsewhere', 'import-twice', 'list-odd',
                          'drop-export', 'import-more', 'import-less', 'import-clash', 'import-twice'])
            p = r.choice(paths + ['main.pl'])
            ls = lines(p)
            if k == 'drop-use' and uses_in(p):
                del ls[r.choice(uses_in(p))]
            elif k == 'use-below' and uses_in(p):
                ls.insert(len(ls) - 1, ls.pop(r.choice(uses_in(p))))
            elif k == 'cycle' and len(mods) > 1:
                i = r.randrange(1, len(mods))
                p = mods[i].path
                ls = lines(p)
                ls.insert(1, f'use {r.choice(mods[:i]).name};')
            elif k == 'swap-uses' and len(uses_in(p)) > 1:
                at = uses_in(p)
                moved = [ls[i] for i in at]
                r.shuffle(moved)
                for i, l in zip(at, moved):
                    ls[i] = l
            elif k == 'shadow' and paths:
                p = r.choice(paths)
                files['lib2/' + p[4:]] = files[p].replace('loading ', 'shadow of ').replace('"red"', '"RED"')
                incs = ['lib2', 'lib'] if r.random() < 0.5 else ['lib', 'lib2']
                done.append(k)
                continue
            elif k == 'rename-package' and any(l.startswith('package ') and l.endswith(';') for l in ls):
                i = [i for i, l in enumerate(ls) if l.startswith('package ') and l.endswith(';')][0]
                ls[i] = 'package Renamed;'
            elif k == 'drop-package' and any(l.startswith('package ') and l.endswith(';') for l in ls):
                del ls[[i for i, l in enumerate(ls) if l.startswith('package ') and l.endswith(';')][0]]
            elif k == 'sub-as-class':
                classes = [c.name for f in mods + [self.main] for c in f.classes]
                if len(classes) > 1:
                    a, b = r.sample(classes, 2)
                    ls.insert(len(ls) - 1, f'sub {a.split("::")[-1]}() {{\n    return "{b}";\n}}')
            elif k == 'names-main' and p != 'main.pl' and self.main.subs:
                s = r.choice(self.main.subs)
                ls.insert(len(ls) - 1, f'say "main\'s: ", main::{s.plain}({", ".join("1" for _ in range(s.nparams))});')
            elif k == 'bare-call':
                at = [i for i, l in enumerate(ls) if '::' in l and '(' in l and not l.startswith(('use ', 'package ', 'class ', 'role '))]
                if at:
                    i = r.choice(at)
                    import re
                    ls[i] = re.sub(r'\b(?:[A-Z]\w*::)+([a-z]\w*)\(', r'\1(', ls[i], count=1)
            elif k == 'tail' and p != 'main.pl':
                ls.insert(len(ls) - 1, r.choice(['1;', '__END__\nnot perl at all {{{', '# the end', '0;', 'return;']))
            elif k == 'open-in-one':
                if not any('use open' in l for l in ls):
                    ls.insert(1, "use open ':std', ':encoding(UTF-8)';")
            elif k == 'unseen':
                far = [f for f in mods if f not in self.main.uses]
                if far:
                    f = r.choice(far)
                    p = 'main.pl'
                    ls = lines(p)
                    if f.subs and r.random() < 0.6:
                        s = r.choice(f.subs)
                        ls.insert(len(ls) - 1, f'say "far: ", {s.whole}({", ".join("1" for _ in range(s.nparams))});')
                    elif f.classes:
                        c = r.choice(f.classes)
                        ls.insert(len(ls) - 1, f'say "far: ", ref({c.name}->new({", ".join(f"{q} => 1" for q in c.params)}));')
            elif k == 'die-at-load' and p != 'main.pl':
                ls.insert(len(ls) - 1, r.choice([f'die "died in {p}";', f'die "died in {p}\\n";', 'exit 4;', f'warn "late in {p}";']))
            elif k == 'reopen-package':
                ls.insert(len(ls) - 1, f'package {r.choice(mods).name if r.random() < 0.5 else "Extra::Fn"} {{\n    sub extra() {{\n        return 1;\n    }}\n}}')
            elif k == 'same-plain-name' and any(f.subs for f in mods):
                s = r.choice([s for f in mods for s in f.subs])
                p = 'main.pl'
                ls = lines(p)
                at = max(uses_in(p) + [1]) + 1
                ls.insert(at, f'sub {s.plain}_m() {{\n    return "main\'s own";\n}}')
                ls.insert(len(ls) - 1, f'say {s.plain}_m();')
            elif k == 'use-list' and uses_in(p):
                i = r.choice(uses_in(p))
                ls[i] = ls[i][:-1] + r.choice([' ();', ' qw(calc);', ' 1.0;'])
            elif k == 'drop-export' and any(' :export ' in l for l in ls):
                # A sub some file may list is no longer marked.
                i = r.choice([i for i, l in enumerate(ls) if ' :export ' in l])
                ls[i] = ls[i].replace(' :export ', '')
            elif k == 'import-more' and uses_in(p):
                # A name added to a list: a sub of the module that is not
                # marked, one that is, or one that is not there.
                i = r.choice(uses_in(p))
                mod = ls[i].split()[1].rstrip(';')
                f = next((f for f in mods if f.name == mod), None)
                pool = [s.plain for s in f.subs] if f and f.subs else []
                name = r.choice(pool + ['nope']) if pool else 'nope'
                ls[i] = f'use {mod} qw({name});' if ls[i].rstrip().endswith((mod + ';', '();')) else ls[i].replace(mod + ' ', f"{mod} '{name}', ", 1)
            elif k == 'import-less' and any('qw(' in ls[i] for i in uses_in(p)):
                # A name taken out of a list: its bare calls are no sub's,
                # or another's.
                i = r.choice([i for i in uses_in(p) if 'qw(' in ls[i]])
                head, rest = ls[i].split('qw(', 1)
                names = rest.split(')')[0].split()
                names.pop(r.randrange(len(names)))
                ls[i] = f'{head}qw({" ".join(names)});'
            elif k in ('import-clash', 'import-clash-method') and any('qw(' in ls[i] for i in uses_in(p)):
                # A sub or a method of the file with an import's name (T881).
                i = r.choice([i for i in uses_in(p) if 'qw(' in ls[i]])
                names = ls[i].split('qw(', 1)[1].split(')')[0].split()
                if not names:
                    continue
                name = r.choice(names)
                at = max(uses_in(p) + [i for i, l in enumerate(ls) if l.startswith('package ') and l.endswith(';')]) + 1
                if k == 'import-clash':
                    ls.insert(at, r.choice([f'sub {name}($x, $y, $z) {{\n    return "the file\'s own";\n}}', f'package Clash::Fn {{\n    sub {name}() {{\n        return 5;\n    }}\n}}']))
                else:
                    if not any('experimental' in l for l in ls):
                        ls.insert(1, "use experimental 'class';")
                        at += 1
                    ls.insert(at, f'class Clash::K {{\n    method {name} {{\n        return 5;\n    }}\n}}')
            elif k == 'export-tight' and any(' :export (' in l for l in ls):
                # The signature read as the attribute's argument (T882).
                i = r.choice([i for i, l in enumerate(ls) if ' :export (' in l])
                ls[i] = ls[i].replace(' :export (', ' :export(')
            elif k == 'export-elsewhere':
                # :export where it does not belong: a sub of the main file,
                # of a block, or a class's.
                at = [i for i, l in enumerate(ls) if l.lstrip().startswith('sub ') and ':export' not in l and '(' in l]
                if not at:
                    continue
                i = r.choice(at)
                ls[i] = ls[i].replace('(', ' :export (', 1)
            elif k == 'import-twice' and uses_in(p):
                # One name from two modules, or one module's twice.
                at = [i for i in uses_in(p) if 'qw(' in ls[i]]
                if not at:
                    continue
                i = r.choice(at)
                name = r.choice(ls[i].split('qw(', 1)[1].split(')')[0].split() or ['calc'])
                j = r.choice(uses_in(p))
                mod = ls[j].split()[1].rstrip(';')
                ls.insert(max(uses_in(p)) + 1, f'use {mod} qw({name});')
            elif k == 'list-odd' and uses_in(p):
                i = r.choice(uses_in(p))
                mod = ls[i].split()[1].rstrip(';')
                ls[i] = f'use {mod} ' + r.choice(['@ARGV;', 'qw(:all);', "'1.0';", '1.0 qw(calc);', '"calc\\n";', 'qw(Calc::calc);', "'calc' x 2;", 'qw();', "('calc',);"])
            elif k == 'second-package':
                ls.insert(len(ls) - 1, 'package Second;\nsub second() {\n    return 2;\n}')
            else:
                continue
            put(p, ls)
            done.append(k)
        return files, incs, done


def generate(seed):
    """(files, incs, mutations, roles): a program's files by path, the -I
    directories, the mutations made, and whether it wants the roles perl."""
    g = Gen(seed)
    files = g.program()
    incs, done = ['lib'], []
    if seed % 3:
        files, incs, done = g.mutate(files)
    return files, incs, done, g.roles


if __name__ == '__main__':
    import os
    files, incs, done, roles = generate(int(sys.argv[1]))
    if len(sys.argv) > 2:
        for p, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(sys.argv[2], p)) or '.', exist_ok=True)
            open(os.path.join(sys.argv[2], p), 'w').write(text)
    for p, text in files.items():
        print(f'==> {p}\n{text}')
    print(f'# -I {" -I ".join(incs)}; mutations: {done}; roles: {roles}')

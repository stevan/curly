#!/usr/bin/env python3
"""make guts: build/guts.html, the runtime's memory and execution drawn,
from docs/guts/page.html and what this script finds out by running things.

Every fact the page draws that the build can learn, it learns here and
hands the page as GUTS, a JSON object; a fact it cannot learn, the page
states in its `guts-assumes` block and the build compares. The build
fails, and writes nothing, when:

  - an example program (tools/guts/examples/) does not compile, or prints
    what its oracle does not: perl 5.42, the roles perl for a program with
    a role (D334), the referee of representations for one with :repr (D338);
  - a line of a listing (tools/guts/listings/) is not in the C it says it
    quotes, the example's generated C or a runtime file, once RT_UNUSED is
    dropped and blanks are squeezed (a line that is a comment, `//`, is the
    page's own and is not looked for);
  - an assumption of the page's is no longer true of the build;
  - the page names an example or a listing that does not exist.

What it does not check: the steppers' scripts, the state each step shows,
which are written by hand from the listings; and the prose. Those are
read, not run.

    python3 tools/guts/build.py [-o build/guts.html] [--fragment PATH]

--fragment also writes the page without its document wrapper, as the
Artifact tool publishes it.
"""
import argparse, html, json, os, re, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.join(ROOT, 'tools', 'guts')
WORK = os.path.join(ROOT, 'build', 'guts')
PAGE = os.path.join(ROOT, 'docs', 'guts', 'page.html')
PERL = shutil.which(os.environ.get('CURLY_PERL', 'perl')) or os.environ.get('CURLY_PERL', 'perl')
PERL_ROLES = os.environ.get('CURLY_PERL_ROLES', '/opt/perl-5.42-roles/bin/perl')
CC = os.environ.get('CURLY_CC', 'cc').split()
# As t/checks.py tells them apart.
ROLE_DECLARED = re.compile(r'^role\s+[A-Z]', re.M)
REPR_DECLARED = re.compile(r'^class\s+[A-Z][\w:]*[^{\n]*:repr\(', re.M)
# The lines of an example the page leaves out of what it shows.
PRAGMA = re.compile(r'^use (v5\.\d+|experimental\b|strict\b|warnings\b)[^\n]*;\n', re.M)

failures = []

def fail(msg):
    failures.append(msg)

def run(cmd, cwd=ROOT, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=120, **kw)

def layout():
    exe = os.path.join(WORK, 'layout')
    r = run([*CC, '-O0', '-Wall', '-I', os.path.join(ROOT, 'runtime'), os.path.join(HERE, 'layout.c'), '-o', exe, '-lm'])
    if r.returncode != 0:
        sys.exit(f'guts: tools/guts/layout.c does not compile:\n{r.stderr}')
    r = run([exe])
    return json.loads(r.stdout)

def slots_of(c):
    """Each generated function's frame: its name, and how many slots."""
    out, fn = {}, None
    for line in c.splitlines():
        m = re.match(r'^(?:static )?[\w ]*?\b(\w+)\(rt_ctx \*cx\b.*\) \{$', line)
        if m:
            fn = m.group(1)
            continue
        m = re.match(r'^\s*rt_enter\(cx, &frame, f, (\d+)\);', line)
        if m and fn and fn not in out:
            out[fn] = int(m.group(1))
    return out

# As t/checks.py's oracle has it: the referee of imports (D350) for a
# program with an export in any of its files.
EXPORT_DECLARED = re.compile(r'\bsub\s+\w+\s*:\s*export\b')

def oracle(name, texts, inc):
    """The command that referees an example, and what to call it. `texts`
    is every file of the program, its modules' too (step 18a)."""
    every = '\n'.join(texts)
    if REPR_DECLARED.search(every):
        if inc:
            fail(f'examples/{name}: the referee of representations takes no -I, and this example has modules')
        return ['sh', os.path.join(ROOT, 'tools', 'repr-referee', 'run.sh'), name], 'the referee of representations'
    flags = ['-I' + os.path.join(ROOT, 't', 'oracle'), '-Mimporter'] if EXPORT_DECLARED.search(every) else []
    flags += [x for d in inc for x in ('-I', d)]
    if ROLE_DECLARED.search(every):
        return [PERL_ROLES, *flags, name], 'the roles perl'
    return [PERL, *flags, name], 'perl with the referee of imports' if EXPORT_DECLARED.search(every) else 'perl'

def examples():
    out = {}
    env = {**os.environ, 'CURLY_PERL': PERL, 'CURLY_PERL_ROLES': PERL_ROLES,
           'CURLY_RT_OBJ': os.path.join(WORK, 'rt.o')}
    # Compiled and run from their own directory, so that the C names a
    # file `call.pl` or `modules.lib/Util.pm`, as a listing quotes it,
    # wherever the checkout is.
    here = os.path.join(HERE, 'examples')
    for name in sorted(os.listdir(here)):
        if not name.endswith('.pl'):
            continue
        n = name[:-3]
        text = open(os.path.join(here, name), encoding='utf-8').read()
        # NAME.lib/ beside NAME.pl holds the example's modules (step 18a).
        inc = [n + '.lib'] if os.path.isdir(os.path.join(here, n + '.lib')) else []
        files = {}
        for d in inc:
            for at, _, fs in os.walk(os.path.join(here, d)):
                for f in sorted(fs):
                    full = os.path.join(at, f)
                    files[os.path.relpath(full, here)] = open(full, encoding='utf-8').read()
        exe = os.path.join(WORK, n)
        r = run(['node', os.path.join(ROOT, 'bin', 'curlyc.ts'), *[x for d in inc for x in ('-I', d)], '-o', exe, name], cwd=here, env=env)
        if r.returncode != 0:
            fail(f'examples/{name}: does not compile:\n{r.stderr.strip()}')
            continue
        mine = run([exe], cwd=here)
        cmd, who = oracle(name, [text, *files.values()], inc)
        theirs = run(cmd, cwd=here, env=env)
        # stderr too: a die's message, and the lines a module's adds, are
        # what some plates draw.
        if (mine.stdout, mine.stderr, mine.returncode) != (theirs.stdout, theirs.stderr, theirs.returncode):
            fail(f'examples/{name}: prints {mine.stdout!r}, stderr {mine.stderr!r}, exit {mine.returncode}; '
                 f'{who} prints {theirs.stdout!r}, stderr {theirs.stderr!r}, exit {theirs.returncode}')
        c = open(exe + '.c', encoding='utf-8').read()
        out[n] = {'source': PRAGMA.sub('', text).strip('\n'), 'whole': text, 'files': files,
                  'output': mine.stdout, 'stderr': mine.stderr, 'exit': mine.returncode, 'oracle': who,
                  'slots': slots_of(c), 'c': c}
    return out

def squeeze(s):
    return re.sub(r'\s+', ' ', s.replace(' RT_UNUSED', '')).strip()

def listings(ex):
    out = {}
    for name in sorted(os.listdir(os.path.join(HERE, 'listings'))):
        if not name.endswith('.txt'):
            continue
        n = name[:-4]
        lines = open(os.path.join(HERE, 'listings', name), encoding='utf-8').read().split('\n')
        head = lines[0]
        m = re.match(r'^# source: (example (\w+)|(runtime/[\w.]+))$', head)
        if not m:
            fail(f'listings/{name}: the first line is not `# source: example NAME` or `# source: runtime/FILE`')
            continue
        if m.group(2):
            if m.group(2) not in ex:
                fail(f'listings/{name}: quotes example {m.group(2)}, which did not compile or does not exist')
                continue
            src = ex[m.group(2)]['c']
        else:
            src = open(os.path.join(ROOT, m.group(3)), encoding='utf-8').read()
        hay = squeeze(src)
        rows = []
        for k, line in enumerate(lines[1:], start=2):
            if line == '':
                continue
            id_, _, text = line.partition('\t')
            rows.append([id_, text])
            code = squeeze(text)
            if code == '' or code.startswith('//'):
                continue
            # A comment at the end of a line is the listing's when the
            # source has the code without it.
            if code not in hay:
                bare = squeeze(re.sub(r'\s*//.*$', '', text))
                if bare and bare in hay and re.search(r'//', text):
                    continue
                fail(f'listings/{name}:{k}: not in {m.group(1)}: {text.strip()}')
        out[n] = rows
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('-o', default=os.path.join(ROOT, 'build', 'guts.html'))
    ap.add_argument('--fragment')
    a = ap.parse_args()
    os.makedirs(WORK, exist_ok=True)
    # The runtime is compiled once for the examples, and again each build:
    # the driver would reuse a stale one.
    rt = os.path.join(WORK, 'rt.o')
    if os.path.exists(rt):
        os.remove(rt)
    lay = layout()
    ex = examples()
    lst = listings(ex)
    page = open(PAGE, encoding='utf-8').read()

    m = re.search(r'<script type="application/json" id="guts-assumes">(.*?)</script>', page, re.S)
    if not m:
        fail('docs/guts/page.html has no guts-assumes block')
    else:
        for key, want in json.loads(m.group(1)).items():
            if key.startswith('slots.'):
                _, exname, fn = key.split('.')
                have = ex.get(exname, {}).get('slots', {}).get(fn)
            elif key.startswith('output.'):
                have = ex.get(key[len('output.'):], {}).get('output')
            else:
                have = lay.get(key)
            if have != want:
                fail(f'the page assumes {key} is {want!r}, and the build has {have!r}: redraw what depends on it, then change the assumption')

    def example_block(mm):
        n, file = mm.group(1), mm.group(2)
        if n not in ex:
            fail(f'docs/guts/page.html shows example {n}, which did not compile or does not exist')
            return mm.group(0)
        if file is None:
            return f'<pre><code data-example="{n}">{html.escape(ex[n]["source"])}</code></pre>'
        # A file shown whole, numbered, since a plate names its lines.
        text = ex[n]['whole'] if file == n + '.pl' else ex[n]['files'].get(file)
        if text is None:
            fail(f'docs/guts/page.html shows {file} of example {n}, which has no such file')
            return mm.group(0)
        lines = text.rstrip('\n').split('\n')
        numbered = '\n'.join(f'{k:>2}  {line}' for k, line in enumerate(lines, start=1))
        return f'<pre class="file"><span class="fname">{html.escape(file)}</span>\n<code data-example="{n}" data-file="{html.escape(file)}">{html.escape(numbered)}</code></pre>'
    page = re.sub(r'<pre><code data-example="(\w+)"(?: data-file="([^"]+)")?></code></pre>', example_block, page)
    for n in re.findall(r'data-listing="(\w+)"', page):
        if n not in lst:
            fail(f'docs/guts/page.html shows listing {n}, which does not exist')
    for n in re.findall(r'GUTS\.listings\.(\w+)', page):
        if n not in lst:
            fail(f'docs/guts/page.html reads listing {n}, which does not exist')
    for n in set(re.findall(r'GUTS\.examples\.(\w+)', page)) | set(re.findall(r'data-output="(\w+)"', page)):
        if n not in ex:
            fail(f'docs/guts/page.html reads example {n}, which does not exist')

    if failures:
        print(f'guts: {len(failures)} problem(s); nothing written', file=sys.stderr)
        for f in failures:
            print(f'  {f}', file=sys.stderr)
        sys.exit(1)

    rev = run(['git', 'log', '-1', '--format=%h %cs']).stdout.strip()
    guts = {'layout': lay, 'listings': lst, 'commit': rev,
            'examples': {n: {k: v for k, v in e.items() if k not in ('c', 'whole', 'files')} for n, e in ex.items()}}
    # `</` would end the script element the JSON sits in.
    page = page.replace('/*GUTS*/null', json.dumps(guts, ensure_ascii=False).replace('</', '<\\/'))
    if a.fragment:
        open(a.fragment, 'w', encoding='utf-8').write(page)
    doc = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
           '<style>body { margin: 0; } img { max-width: 100%; } [hidden] { display: none !important; }</style>\n'
           '</head>\n<body>\n' + page + '\n</body>\n</html>\n')
    open(a.o, 'w', encoding='utf-8').write(doc)
    print(f'guts: {os.path.relpath(a.o, ROOT)}: {len(ex)} examples held to their oracles, '
          f'{sum(len(v) for v in lst.values())} listing lines found in their sources, at {rev}')

if __name__ == '__main__':
    main()

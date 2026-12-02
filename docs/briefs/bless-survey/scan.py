# The census's programs with `bless` in them, read by patterns (README.md):
# each program's constructs and its way of blessing, as JSON.
#
#     python3 docs/briefs/bless-survey/scan.py OUT.json
import re, os, json, subprocess, collections, sys
ROOT = '/home/user/curly'
os.chdir(ROOT)
files = []
for base in ('t/census/by-design', 't/census/run'):
    for d, _, fs in os.walk(base):
        for f in fs:
            if f.endswith('.pl'):
                p = os.path.join(d, f)
                try: s = open(p, encoding='utf-8', errors='replace').read()
                except Exception: continue
                if re.search(r'\bbless\b', s): files.append((p, s))
first = {}
for line in open('t/census/BY-DESIGN.tsv', encoding='utf-8'):
    if line.startswith('#'): continue
    parts = line.rstrip('\n').split('\t')
    if len(parts) >= 3: first['t/census/by-design/' + parts[0]] = (parts[1], parts[2])
def strip(s):
    s = re.sub(r'(?m)^=\w.*?^=cut\b.*?$', '', s, flags=re.S)
    s = re.sub(r'(?m)^__(END|DATA)__.*', '', s, flags=re.S)
    s = re.sub(r'(?m)(^|\s)#.*$', r'\1', s)
    return s
F = {
  'package variable (our/use vars/$Pkg::x)': r'\bour\s+[\$@%]|\buse\s+vars\b|[\$@%]\w+(?:::\w+)+\b(?!\s*\()',
  '@ISA / use parent / use base': r'@ISA\b|\buse\s+(?:parent|base)\b',
  'local': r'\blocal\b',
  'DESTROY': r'\bsub\s+DESTROY\b',
  'AUTOLOAD': r'\bAUTOLOAD\b',
  'use overload': r'\buse\s+overload\b',
  '->can / UNIVERSAL::can': r'->can\b|UNIVERSAL::can',
  '->isa / UNIVERSAL::isa': r'->isa\b|UNIVERSAL::isa',
  '$obj->$method / ->$coderef': r'->\s*\$\w+\s*\(|->\s*\$\w+\b(?!\s*[\[{])',
  'indirect object (new Foo)': r'\bnew\s+[A-Z]\w*(?:::\w+)*\s*[\(;]',
  'typeglob / symbol table (*name, %{"..::"})': r'(?<![\w$@%\\*])\*\{|(?<![\w$@%\\*)\]}])\*[A-Za-z_]\w*(?:::\w+)*\s*=|%\{\s*["\']?\w*::|no\s+strict\s+["\']?refs',
  'string eval': r'\beval\s*["\'$q]|\beval\s+qq|\beval\s*\(\s*["\']',
  'require / use of a non-pragma module': r'\brequire\s+[A-Z]|\buse\s+(?!v?5|strict|warnings|utf8|feature|experimental|integer|open|parent|base|vars|overload|constant|lib\b)[A-Z]\w*',
  'use constant': r'\buse\s+constant\b',
  'Exporter': r'\bExporter\b',
  'ref($x) || $x': r'ref\s*\(\s*\$\w+\s*\)\s*\|\|\s*\$\w+',
  'SUPER::': r'SUPER::',
  'wantarray': r'\bwantarray\b',
  'tie': r'\btie\b',
  'sprintf/print of an object or ref as a string (overload-ish)': r'""\s*=>|\bq\{""\}',
  'prototype': r'\bsub\s+\w+\s*\([\$@%;\\&*]*\)\s*\{',
  'goto &sub': r'\bgoto\s*&',
  'caller': r'\bcaller\b',
  'ref() of an object compared with a class name': r'ref\s*\(?\s*\$\w+\s*\)?\s*(?:eq|ne)\s*["\']',
  'Scalar::Util / blessed / reftype': r'Scalar::Util|\bblessed\b|\breftype\b',
  'package block or statement': r'\bpackage\s+\w',
  'class (5.38+)': r'^\s*class\s+[A-Z]',
}
B = {
  'bless of a literal {..}/[..]/sub/\\(..)': r'\bbless\s*\(?\s*(?:\{|\[|sub\b|\\\s*\()',
  'bless of a variable or other expression': r'\bbless\s*\(?\s*(?!\{|\[|sub\b|\\\s*\()[\$@%]',
  'one-argument bless': r'\bbless\s*\(?\s*(?:\{[^{}]*\}|\[[^\[\]]*\]|\$\w+)\s*\)?\s*;',
  'class arg: literal string': r'\bbless\b[^;]*,\s*["\'][A-Z]',
  'class arg: __PACKAGE__': r'\bbless\b[^;]*,\s*__PACKAGE__',
  'class arg: a variable': r'\bbless\b[^;]*,\s*\$\w+\s*\)?\s*;',
  'class arg: ref($x) || $x': r'\bbless\b[^;]*,\s*ref\s*\(',
  'class arg: shift / other': r'\bbless\b[^;]*,\s*(?:shift|\(?\s*shift)',
}
rows = []
for p, s in files:
    c = strip(s)
    feats = [k for k, rx in F.items() if re.search(rx, c, re.M)]
    bl = [k for k, rx in B.items() if re.search(rx, c, re.S)]
    blesses = len(re.findall(r'\bbless\b', c))
    rows.append({'path': p, 'lines': s.count('\n'), 'feats': feats, 'bless': bl, 'n_bless': blesses, 'first': first.get(p)})
json.dump(rows, open(sys.argv[1] if len(sys.argv) > 1 else 'rows.json', 'w'), indent=1)
print(len(rows), 'files')

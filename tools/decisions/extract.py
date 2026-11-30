#!/usr/bin/env python3
"""Read a decision log in the workbench's format (docs/PROCESS.md, "The
decision log"; the entry format at the top of docs/DECISIONS.md) and
write it as JSON, for page.py.

    python3 tools/decisions/extract.py DECISIONS.md -o decisions.json

An entry starts at a line `**Dn. Title.**` and runs to the next entry or
`## ` section. After the title comes the attribution, an italic span
`*(...)*`, sometimes after a parenthetical note. Everything else is the
body, kept as Markdown. What's taken out of it is best effort and keeps
the text it came from: the numbers mentioned (a range `D8–D10` is each
of them; nothing inside a code span), retirements, the `Rejected:`
passage, and golden test numbers.

The project's other documents can come too, `--doc PLAN.md` and so on:
each is cut at its headings, and a section keeps the numbers it cites,
a status if its heading ends with one ("(done)", "(proposed, open)"),
and the decisions it cites that a later one retired or changed, with
the sentence, unless the sentence says so itself (drift, for a person
to judge). `--other` is a document shown with them that isn't about
this log (the workbench's PROCESS.md in a project that copied it): its
Dn are another log's, and are left as text. A quoted section title after a document's name, `PLAN.md's
"Floats without boxes"`, is resolved to that section where it can be,
and a label a table defines in its first cell (TRAPS.md's `| T12 |`) to
the section that has the row.

The output is deterministic, so it can be committed and diffed. The
count of entries parsed must equal a plain count of `**D` lines, or the
extractor fails rather than drop one quietly.
"""

import argparse
import json
import os
import re
import sys

ENTRY = re.compile(r'^\*\*D(\d+)\.')
# A head over several entries, `**D106 to D113. Title.** *(attribution)*`,
# the entries following it at once: what it says is said of each.
GROUP = re.compile(r'^\*\*D(\d+) (?:to|and) D(\d+)\.')
CODE = re.compile(r'(`+)(.+?)\1', re.S)
# A range, D8–D10 or D8-D10, or D8 to D10 when it's short: "D8 to D167"
# is a chain of two, not 160 mentions.
RANGE = re.compile(r'\bD(\d+)\s*(?:[–—-]|\bto\b)\s*D(\d+)\b')
RANGE_TO_MAX = 20
MENTION = re.compile(r'\bD(\d+)\b')
RETIRE = re.compile(r'\b(retir\w*|supersed\w*|withdr[ae]w\w*|replaced by|replaces|undoes|reverses|no longer holds|overturn\w*)', re.I)
BY = re.compile(r'(retired|superseded|replaced|withdrawn|reversed|overturned) by\b', re.I)
TESTS = re.compile(r'\b(?:golden )?tests? ((?:\d{3}(?:\s*(?:to|–|-)\s*\d{3})?(?:,? and |, |,? or )?)+)')
TESTS_T = re.compile(r'(?<![\w/])t/(\d{3})\b')

def strip_code(s):
    return CODE.sub(' ', s)

def mentions(text):
    """The numbers a text mentions, outside code spans, ranges expanded."""
    s = strip_code(text)
    out = set(int(m) for m in MENTION.findall(s))
    for a, b in RANGE.findall(s):
        a, b = int(a), int(b)
        dash = not re.search(rf'D{a}\s*to\s*D{b}', s)
        if a < b and (dash or b - a <= RANGE_TO_MAX):
            out.update(range(a, b + 1))
    return out

def sentences(text):
    """The clauses of a text, split at a sentence's end or a semicolon,
    not inside a code span, whitespace as one space."""
    spans = []
    def hide(m):
        spans.append(m.group(0))
        return f'\0{len(spans) - 1}\0'
    s = re.sub(r'\s+', ' ', CODE.sub(hide, text))
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z(*\0-])|(?<=;)\s+', s)
    return [re.sub(r'\0(\d+)\0', lambda m: re.sub(r'\s+', ' ', spans[int(m.group(1))]), p) for p in parts]

def retirements(n, text):
    """(retires, retired_by): [{n, phrase}], from the clauses that use
    retiring language. An active verb (retires, replaces, `Retired:`)
    takes the numbers after it, a passive one ("D76 is retired", "no
    longer holds") those before it, and "retired by Dm" names the one
    that retired this. Otherwise the direction is the numbers' order,
    since numbers are time: an entry retires earlier ones and is retired
    by later ones named in a note added to it."""
    retires, by = {}, {}
    for s in (s for t in text for s in sentences(t)):
        for v in RETIRE.finditer(s):
            word, after = v.group(1).lower(), s[v.end():]
            if BY.match(s, v.start()):
                hit, forward = mentions(after[:40]), True
            elif (re.search(r'(es|s|ing)$', word) and not word.startswith('no ')) or after.startswith(':'):
                hit, forward = mentions(after), False
            else:
                hit, forward = mentions(s[:v.start()]), False
            for m in sorted(hit - {n}):
                (by if forward or m > n else retires).setdefault(m, s.strip())
    return retires, by

def rejected(body):
    """The `Rejected:` passage, to the end of its paragraph, and its
    alternatives split at the semicolons outside code and brackets."""
    m = re.search(r'Rejected:\s*(.*?)(?:\n\s*\n|\Z)', body, re.S)
    if not m:
        return None
    text = re.sub(r'\s+', ' ', m.group(1)).strip()
    alts, depth, cur, code = [], 0, '', False
    for c in text:
        if c == '`':
            code = not code
        elif not code and c in '([':
            depth += 1
        elif not code and c in ')]':
            depth -= 1
        if c == ';' and depth == 0 and not code:
            alts.append(cur)
            cur = ''
        else:
            cur += c
    alts.append(cur)
    alts = [re.sub(r'^(and|or)\s+', '', a.strip()) for a in alts if a.strip()]
    return {'text': text, 'alternatives': alts}

def tests(text):
    s = strip_code(text)
    out = set(int(t) for t in TESTS_T.findall(s))
    for run in TESTS.findall(s):
        for a, b in re.findall(r'(\d{3})(?:\s*(?:to|–|-)\s*(\d{3}))?', run):
            a = int(a)
            out.update(range(a, int(b) + 1) if b and int(b) > a else [a])
    return sorted(out)

def group_head(head, person):
    """A group's head read as an entry's is: its range, title,
    attribution and what follows."""
    m = GROUP.match(head)
    lo, hi = int(m.group(1)), int(m.group(2))
    _, title, attr, rest = attribution(f'**D{lo}.' + head[m.end():], person)
    return {'first': lo, 'last': hi, 'title': title, 'attribution': attr, 'text': rest}

def attribution(head, person):
    """Split `**Dn. Title.** (note) *(attribution)* body` into its parts.
    The class is the attribution's first word: User or the person's name
    is user, Default is default, anything else other."""
    # The title runs to the first `**` outside a code span (`a ** 0` is in one).
    m = re.match(r'\*\*D(\d+)\.\s*((?:`[^`]*`|[^`])*?)\*\*\s*(\([^)]*\)\s*)?(?:\*\((.*?)\)\*)?', head, re.S)
    n, title, note, attr = int(m.group(1)), m.group(2), m.group(3), m.group(4)
    title = re.sub(r'\s+', ' ', title).strip()
    rest = head[m.end():].lstrip()
    if note:
        rest = note.strip() + ' ' + rest
    users = {'user'} | ({person.lower()} if person else set())
    def cls(a):
        word = re.match(r'[\w\[\]]*', a).group(0).lower()
        return 'user' if word in users else 'default' if word == 'default' else 'other'
    if attr is not None:
        attr = re.sub(r'\s+', ' ', attr).strip()
        return n, title, {'class': cls(attr), 'text': attr}, rest
    # No attribution of its own: an entry of several points, each with its
    # own, is the points' class if they agree, and other if not.
    inner = [re.sub(r'\s+', ' ', a).strip() for a in re.findall(r'\*\((.*?)\)\*', strip_code(rest), re.S)]
    classes = set(map(cls, inner))
    c = classes.pop() if len(classes) == 1 else 'other' if inner else 'none'
    return n, title, {'class': c, 'text': ' / '.join(inner), 'points': True}, rest

# A heading's trailing parenthesis, read as a status by its words, the
# first class that matches winning: "(agreed and built, D286)" is done,
# "(Oct 2026: (a) measured slower, stopped, D260; ... step 1 done)" stopped.
STATUS = [
    ('retired', r'retired'),
    ('idea', r'idea'),
    ('proposed', r'proposed|open'),
    ('stopped', r'stopped|rests|dropped|withdrawn|parked'),
    ('begun', r'begun|under way|in progress'),
    ('done', r'done|built'),
    ('agreed', r'agreed'),
]
# A sentence that says a decision was retired, or speaks of it in the past,
# isn't drift.
DRIFT_OK = re.compile(r'\b(retir\w*|replac\w*|supersed\w*|withdr\w*|since|till|until|was|were|used to|no longer|instead|in place of|now|gone|before|earlier|then)\b', re.I)

def trailing_paren(title):
    """(title without it, the text inside) for a balanced (...) at the end."""
    t = title.rstrip()
    if not t.endswith(')'):
        return title, None
    depth = 0
    for i in range(len(t) - 1, -1, -1):
        depth += {')': 1, '(': -1}.get(t[i], 0)
        if depth == 0:
            return t[:i].rstrip(), t[i + 1:-1]
    return title, None

def status(title):
    bare, inside = trailing_paren(title)
    if inside is not None and not inside.startswith('@'):
        for cls, words in STATUS:
            if re.search(rf'\b(?:{words})\b', inside, re.I):
                return bare, {'class': cls, 'text': re.sub(r'\s+', ' ', inside)}
    return title, None

def slug(s):
    s = re.sub(r'[^a-z0-9]+', '-', strip_code(s).lower() + ' ' + ''.join(re.findall(r'`([^`]*)`', s)).lower()).strip('-')
    return s[:60].rstrip('-') or 'section'

def prose(body):
    """A section's text without its code blocks, fenced or indented, for
    counting what it cites: code in a document is an example, not a
    citation."""
    out, fence, prev = [], False, ''
    for line in body.split('\n'):
        if line.lstrip().startswith('```'):
            fence = not fence
        elif not fence and not (line.startswith('    ') and not prev.strip() and not re.match(r'\s*([-*+]|\d+[.)])\s', line)):
            out.append(line)
            prev = line
        elif not fence:
            prev = ''   # an indented block continues while it's indented
    return '\n'.join(out)

RESERVED = {'bar', 'tabs', 'search', 'count', 'theme', 'log', 'docs', 'open', 'graph', 'around', 'arcs', 'attrs', 'order',
            'sections', 'entries', 'doclist', 'dstatus', 'toc', 'doc', 'openbody', 'nstage', 'ncols', 'ncentre', 'nlinks', 'astage', 'atip',
            'data', 'preamble', 'nomatch', 'steps', 'step'}

def read_doc(path, text):
    """A Markdown document cut at its headings, ## and deeper, outside fences."""
    name = os.path.basename(path)
    key = slug(os.path.splitext(name)[0])
    # A section's id is also an element's id and a link in the page, so a
    # document can't take a name the page uses.
    if key in RESERVED or re.fullmatch(r'd\d+|s\d+|s-.*|step-.*|graph.*|around.*|arcs.*', key):
        key += '-doc'
    title, secs, cur, fence, used = name, [], None, False, set()
    stack = []          # (level, index) of the headings above
    def start(level, heading):
        nonlocal cur
        while stack and stack[-1][0] >= level:
            stack.pop()
        bare, st = status(heading)
        sid = key + '-' + slug(bare)
        k = 2
        while sid in used:
            sid, k = f'{key}-{slug(bare)}-{k}', k + 1
        used.add(sid)
        parent = stack[-1][1] if stack else None
        if st is None and any(re.fullmatch(r'Parked', secs[i]['title']) for _, i in stack):
            st = {'class': 'parked', 'text': 'parked'}
        cur = {'id': sid, 'level': level, 'title': bare, 'status': st, 'parent': parent, 'lines': []}
        secs.append(cur)
        stack.append((level, len(secs) - 1))
    start(1, title)
    for line in text.split('\n'):
        if line.lstrip().startswith('```'):
            fence = not fence
        m = None if fence else re.match(r'(#{1,6}) +(.*?)\s*#*\s*$', line)
        if m and len(m.group(1)) == 1 and len(secs) == 1 and not secs[0]['lines']:
            title = secs[0]['title'] = m.group(2)
        elif m and len(m.group(1)) > 1:
            start(len(m.group(1)), m.group(2))
        else:
            cur['lines'].append(line)
    for s in secs:
        # Leading blank lines go, not a first line's indent: it may be code.
        s['body'] = re.sub(r'^(\s*\n)+', '', '\n'.join(s.pop('lines'))).rstrip()
    secs[0]['id'] = key
    return {'name': name, 'key': key, 'title': title, 'sections': secs}

def heading_retirements(docs, entries):
    """A heading whose status says "retired by Dm" retires the other
    decisions its status names: PLAN.md's "Tasks and actors (agreed, D243;
    built, with D244; retired by D277)", which the log doesn't say."""
    by_n = {e['n']: e for e in entries}
    for d in docs:
        for s in d['sections']:
            st = s['status']
            m = st and st['class'] == 'retired' and re.search(r'retired by D(\d+)', st['text'])
            if not m or int(m.group(1)) not in by_n:
                continue
            by = int(m.group(1))
            phrase = f"{d['name']}: {s['title']} ({st['text']})"
            for n in sorted(set(int(x) for x in MENTION.findall(st['text'])) - {by}):
                if n not in by_n or n > by:
                    continue
                if all(r['n'] != by for r in by_n[n]['retired_by']):
                    by_n[n]['retired_by'].append({'n': by, 'phrase': phrase})
                    by_n[n]['retired_by'].sort(key=lambda r: r['n'])
                if all(r['n'] != n for r in by_n[by]['retires']):
                    by_n[by]['retires'].append({'n': n, 'phrase': phrase})
                    by_n[by]['retires'].sort(key=lambda r: r['n'])

def join_docs(docs, entries):
    """What each section cites, its drift, and each entry's citations in
    the documents."""
    by_n = {e['n']: e for e in entries}
    for e in entries:
        e['cited_in'] = []
    for d in docs:
        for s in d['sections']:
            # A document from elsewhere has its own D12, or none: it cites nothing here.
            text = '' if d.get('apart') else prose(s['body'])
            s['mentions'] = sorted(m for m in mentions(text) if m in by_n)
            for m in s['mentions']:
                by_n[m]['cited_in'].append(s['id'])
            drift = {}
            for sent in (x for u in units(text) for x in sentences(u)):
                if DRIFT_OK.search(sent):
                    continue
                # Only a number written out: D151–D155 is a range, not a
                # claim about D152 to D154.
                cited = set(int(m) for m in MENTION.findall(strip_code(sent)))
                for m in sorted(cited):
                    e = by_n.get(m)
                    # A retirement that was itself retired (D243 by D277)
                    # doesn't count.
                    by = [r['n'] for r in (e['retired_by'] if e else []) if not by_n[r['n']]['retired_by']]
                    if by and not cited & set(by):
                        drift.setdefault(m, {'n': m, 'by': by, 'sentence': sent.strip()})
            s['drift'] = [drift[m] for m in sorted(drift)]

def units(text):
    """Paragraphs, list items and table cells: a sentence never runs from
    one into the next."""
    out, cur = [], []
    for line in text.split('\n'):
        if line.lstrip().startswith('|'):
            out.append(' '.join(cur)); cur = []
            out.extend(line.strip().strip('|').split('|'))
        elif not line.strip() or re.match(r'\s*([-*+]|\d+[.)])\s', line):
            out.append(' '.join(cur)); cur = [line]
        else:
            cur.append(line)
    out.append(' '.join(cur))
    return [u for u in out if u.strip()]

LABEL_ROW = re.compile(r'\s*\|\s*([A-Z]\d+)\s*\|(.*)')

def labels(docs):
    """A table row whose first cell is a label, a letter and a number
    (TRAPS.md's `| T12 | program | ... |`), names it: each label to the
    section that has its row, and the row's next cell, so that a T12
    anywhere in the page goes there and says what it is. The first row
    wins. D is the log's own."""
    out = {}
    for d in docs:
        for s in ([] if d.get('apart') else d['sections']):
            fence = False
            for line in s['body'].split('\n'):
                if line.lstrip().startswith('```'):
                    fence = not fence
                m = None if fence else LABEL_ROW.match(line)
                if not m or m.group(1).startswith('D') or m.group(1) in out:
                    continue
                # The next cell ends at the first pipe outside a code span.
                cell, code = '', False
                for c in m.group(2):
                    if c == '`':
                        code = not code
                    if c == '|' and not code:
                        break
                    cell += c
                cell = re.sub(r'\s+', ' ', cell).strip()
                out[m.group(1)] = {'id': s['id'], 'text': cell if len(cell) <= 240 else cell[:240].rsplit(' ', 1)[0] + ' …'}
    return dict(sorted(out.items(), key=lambda kv: (kv[0][0], int(kv[0][1:]))))

QUOTED = re.compile(r'\b([\w-]+\.md)(?:\'s)?,? ["\u201c]([^"\u201d\n]{3,80}?)["\u201d]')

def doc_refs(docs, texts):
    """Quoted section titles after a document's name, each to the section
    whose title it is, or begins; those that match none are left out."""
    named = {d['name']: d for d in docs}
    refs = {}
    for t in texts:
        for name, quote in QUOTED.findall(re.sub(r'\s+', ' ', t)):
            d = named.get(name)
            if not d:
                continue
            q = quote.strip().rstrip('.,').lower()
            hit = next((s['id'] for s in d['sections'] if strip_code(s['title']).lower().strip() == q), None) \
                or next((s['id'] for s in d['sections'] if s['title'].lower().startswith(q)), None)
            if hit:
                refs.setdefault(name, {})[quote.strip()] = hit
    return {k: dict(sorted(v.items())) for k, v in sorted(refs.items())}

# ---- Where each step stands (curly's D331) ----
# The source is a table, in any document, whose header starts `Step` and has
# a `State` column: one row for each part of a step, built or not as a whole.
STATES = ['built', 'begun', 'proposed', 'next', 'outlined']
# Without such a table, a step's heading with a status, a64-slight's way:
# "### 12. Hashes (done)". What a status class is as a state.
FROM_STATUS = {'done': 'built', 'begun': 'begun', 'proposed': 'proposed', 'agreed': 'proposed', 'idea': 'outlined'}
# A step's heading: "17. Classes", "19, 20. Regexes", "11a. Interpolation".
STEP_HEAD = re.compile(r'^(\d+[a-z]?(?:,\s*\d+[a-z]?)*)\.\s+\S')
# A step named in running text, and in a table's Step cell, where a
# decision's or a label's number isn't one.
STEP_WORD = re.compile(r'\b[Ss]teps? (\d+)([a-z])?\b')
STEP_KEY = re.compile(r'(?<![\w.])(\d+)([a-z])?(?![\w.])')
# A sentence that hands a step something, rather than recalls it.
FORWARD = re.compile(r"\b(left (?:for|to|as)|leaves? (?:\w+ )?(?:for|to)|waits?(?: for| on)?|wait until|until|till|to come|later|"
                     r"once|when|is to|are to|will|would|takes? up|proposes?|decides?|not built|not yet)\b", re.I)

def row_cells(line):
    """A table row's cells, split at the pipes outside code spans; `\\|` is a pipe in a cell."""
    out, cur, code, s = [], '', False, line.strip()
    s = s[1:] if s.startswith('|') else s
    s = s[:-1] if s.endswith('|') and not s.endswith('\\|') else s
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and s[i + 1:i + 2] == '|':
            cur += '|'; i += 2; continue
        if c == '`':
            code = not code
        if c == '|' and not code:
            out.append(cur.strip()); cur = ''
        else:
            cur += c
        i += 1
    out.append(cur.strip())
    return out

def tables(body):
    """Each table of a section, outside fences: (header cells, rows of cells)."""
    out, fence, lines = [], False, body.split('\n')
    i = 0
    while i < len(lines):
        l = lines[i]
        if l.lstrip().startswith('```'):
            fence = not fence
        if not fence and l.lstrip().startswith('|') and i + 1 < len(lines) and re.match(r'\s*\|?\s*:?-{3,}', lines[i + 1]):
            head, rows = row_cells(l), []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith('|'):
                rows.append(row_cells(lines[i])); i += 1
            out.append((head, rows))
            continue
        i += 1
    return out

def step_int(key):
    return int(re.match(r'\d+', key).group(0))

def step_parts(docs):
    """[{key, what, state}] and the id of the section they came from."""
    for d in docs:
        if d.get('apart'):
            continue
        for s in d['sections']:
            for head, rows in tables(s['body']):
                h = [strip_code(x).strip().lower() for x in head]
                if not h or h[0] != 'step' or 'state' not in h:
                    continue
                st, what = h.index('state'), next((i for i, x in enumerate(h) if i not in (0, h.index('state'))), None)
                parts, seen = [], set()
                for r in rows:
                    key = strip_code(r[0]).strip().strip('`')
                    state = (r[st] if st < len(r) else '').strip().strip('*').lower()
                    if not re.fullmatch(r'\d+[a-z]?', key):
                        sys.exit(f"extract: {d['name']}'s step table has a row whose step is {key!r}, not a number")
                    if state not in STATES:
                        sys.exit(f"extract: {d['name']}'s step table gives {key} the state {state!r}, not one of {', '.join(STATES)}")
                    if key in seen:
                        sys.exit(f"extract: {d['name']}'s step table has {key} twice")
                    seen.add(key)
                    parts.append({'key': key, 'what': r[what] if what is not None and what < len(r) else '', 'state': state})
                return parts, s['id']
    # No table: the steps' headings that carry a status.
    parts = []
    for d in docs:
        for s in ([] if d.get('apart') else d['sections']):
            m = STEP_HEAD.match(s['title'])
            if m and s['status'] and s['status']['class'] in FROM_STATUS:
                for key in re.split(r',\s*', m.group(1)):
                    if all(p['key'] != key for p in parts):
                        parts.append({'key': key, 'what': s['title'][m.end() - 1:].strip(), 'state': FROM_STATUS[s['status']['class']]})
    parts.sort(key=lambda p: (step_int(p['key']), p['key']))
    return parts, None

def steps(data, docs, census):
    """Each step, with what the documents say of it: the decisions its
    headings cite and the log's sections about it, the rows of a table
    with a Step column, the sections that are about it, the sentences
    that hand it something, and the census's probes that wait for it.
    Only the parts and their states are the project's word; the rest is
    read from prose."""
    parts, source = step_parts(docs)
    if not parts:
        return None
    part = {p['key']: p for p in parts}
    groups = {}
    for p in parts:
        p['group'] = step_int(p['key'])
        groups.setdefault(p['group'], {'n': p['group'], 'parts': [], 'heads': [], 'decisions': set(), 'log_sections': [],
                                       'about': [], 'rows': [], 'debts': [], 'census': None})['parts'].append(p['key'])
    def resolve(key):
        """A key as a part: itself, or its step when the step is one part
        (13a is step 13's); None when the step has several and the key
        names none of them (17, while 17a and 17b differ)."""
        if key in part:
            return part[key]
        g = groups.get(step_int(key))
        return part[g['parts'][0]] if g and len(g['parts']) == 1 else None
    def unbuilt(key):
        """Whether the key, a part or a whole step, still has something to build."""
        p = resolve(key)
        if p:
            return p['state'] != 'built'
        g = groups.get(step_int(key))
        return bool(g) and any(part[k]['state'] != 'built' for k in g['parts'])
    for g in groups.values():
        states = [part[k]['state'] for k in g['parts']]
        g['state'] = 'built' if all(s == 'built' for s in states) else \
            'begun' if any(s in ('built', 'begun') for s in states) else min(states, key=STATES.index)

    # Headings of a step, and what they and the sections under them cite.
    inside = set()
    for d in docs:
        if d.get('apart'):
            continue
        secs = d['sections']
        for i, s in enumerate(secs):
            m = STEP_HEAD.match(s['title']) if s['level'] <= 3 else None
            if not m:
                continue
            nums = {step_int(k) for k in re.split(r',\s*', m.group(1))}
            under = [s]
            for t in secs[i + 1:]:
                if t['level'] <= s['level']:
                    break
                under.append(t)
            for n in nums & groups.keys():
                groups[n]['heads'].append(s['id'])
                for t in under:
                    groups[n]['decisions'].update(t['mentions'])
            inside.update(t['id'] for t in under)
    # The log's sections about a step: "Step 17: classes", "The merge of step 21".
    for si, sec in enumerate(data['sections']):
        m = STEP_WORD.search(sec['title'])
        if m and int(m.group(1)) in groups:
            groups[int(m.group(1))]['log_sections'].append(si)
            groups[int(m.group(1))]['decisions'].update(sec['entries'])
    # Sections about a step that aren't under its heading: TRAPS.md's
    # "Found proposing step 21b", with how many labels their tables define.
    per_sec = {}
    for lab in data.get('labels', {}).values():
        per_sec[lab['id']] = per_sec.get(lab['id'], 0) + 1
    for d in docs:
        for s in ([] if d.get('apart') else d['sections']):
            m = STEP_WORD.search(s['title'])
            if m and s['id'] not in inside and int(m.group(1)) in groups:
                groups[int(m.group(1))]['about'].append({'id': s['id'], 'key': m.group(1) + (m.group(2) or ''), 'labels': per_sec.get(s['id'], 0)})
    # Rows of a table with a Step column (SURFACE.md's), by the steps the cell names.
    loose = []
    for d in docs:
        for s in ([] if d.get('apart') else d['sections']):
            if s['id'] == source:
                continue
            for head, rows in tables(s['body']):
                h = [strip_code(x).strip().lower() for x in head]
                if 'step' not in h or h[0] == 'step':
                    continue
                col = h.index('step')
                # What the row is: SURFACE.md's Here (In, Fault, Later). TRAPS.md's
                # Way out is prose, and a row there is only its label.
                kind_col = next((h.index(k) for k in ('here', 'state', 'status', 'kind') if k in h), None)
                for r in rows:
                    if col >= len(r):
                        continue
                    cell = strip_code(r[col])
                    keys = list(dict.fromkeys(a + b for a, b in STEP_KEY.findall(re.sub(r'\bD\d+\b', ' ', cell))))
                    kind = re.sub(r'[^\w].*$', '', strip_code(r[kind_col]).strip().strip('*')) if kind_col is not None and kind_col < len(r) else ''
                    row = {'doc': d['name'], 'id': s['id'], 'what': r[0], 'kind': kind, 'step': r[col]}
                    hit = [k for k in keys if step_int(k) in groups]
                    for n in dict.fromkeys(step_int(k) for k in hit):
                        groups[n]['rows'].append(row)
                    row['keys'] = hit
                    if not hit:
                        loose.append(row)
                    else:
                        rs = [resolve(k) for k in hit]
                        row['built'] = True if all(p and p['state'] == 'built' for p in rs) else \
                            False if any(unbuilt(k) and resolve(k) for k in hit) else None
    # Sentences that hand a step something, where the step isn't built:
    # from the documents and the log alike.
    seen = set()
    def debts(where, text):
        for sent in (x for u in units(text) for x in sentences(u)):
            bare = strip_code(sent)
            for m in STEP_WORD.finditer(bare):
                key, n = m.group(1) + (m.group(2) or ''), int(m.group(1))
                # The word that looks forward is near the step it hands to,
                # not anywhere in a long sentence that lists things.
                if not FORWARD.search(bare[max(0, m.start() - 50):m.end() + 30]):
                    continue
                if n in groups and unbuilt(key) and (n, sent) not in seen:
                    seen.add((n, sent))
                    groups[n]['debts'].append({'from': where, 'key': key, 'sentence': re.sub(r'^(?:[-*+]|\d+[.)])\s+', '', sent.strip())})
    for e in data['entries']:
        debts(f"D{e['n']}", e['body'])
    for d in docs:
        for s in ([] if d.get('apart') else d['sections']):
            if s['id'] != source:
                debts(s['id'], prose(s['body']))
    # The census: each probe refused until a step lands, "later 20".
    cen = None
    if census is not None:
        refused = [p for p in census['probes'].values() if p.get('verdict') == 'REFUSED']
        reasons = {}
        for p in refused:
            reasons[p.get('reason', '')] = reasons.get(p.get('reason', ''), 0) + 1
        for n, g in groups.items():
            mine = [p for p in refused if re.fullmatch(rf'later {n}', p.get('reason', ''))]
            if mine:
                why = {}
                for p in mine:
                    why[p.get('why', '')] = why.get(p.get('why', ''), 0) + 1
                g['census'] = {'n': len(mine), 'why': sorted(why.items(), key=lambda kv: (-kv[1], kv[0]))[:12]}
        cen = {'counts': census['counts'], 'refused': dict(sorted(reasons.items(), key=lambda kv: (-kv[1], kv[0])))}
    out = []
    for n in sorted(groups):
        g = groups[n]
        g['decisions'] = sorted(m for m in g['decisions'])
        out.append(g)
    uniq = list({id(r): r for g in out for r in g['rows']}.values())
    by_doc = {}
    for r in uniq + loose:
        t = by_doc.setdefault(r['doc'], {'built': {}, 'waiting': {}, 'unclear': {}, 'no_step': {}})
        b = 'no_step' if not r['keys'] else {True: 'built', False: 'waiting', None: 'unclear'}[r.get('built')]
        t[b][r['kind']] = t[b].get(r['kind'], 0) + 1
    totals = {'parts': {s: sum(1 for p in parts if p['state'] == s) for s in STATES}, 'rows': by_doc}
    return {'source': source, 'states': STATES, 'parts': parts, 'groups': out, 'totals': totals, 'census': cen}

def extract(text):
    lines = text.split('\n')
    plain = sum(1 for l in lines if l.startswith('**D'))
    heads = 0
    pm = re.search(r'\*\*User\*\* means (.+?) decided', text)
    person = pm.group(1) if pm and not pm.group(1).startswith('[') else None

    preamble, sections, entries = [], [], []
    cur = None          # lines of the entry, or of the group's head, being read
    group = None        # the group the entries being read are in
    def close():
        nonlocal cur
        if cur is not None:
            if entries and entries[-1].get('_raw') is None:
                entries[-1]['_raw'] = '\n'.join(cur).strip()
            else:
                group['_raw'] = '\n'.join(cur).strip()
            cur = None
    def end_group():
        nonlocal group
        if group is not None and not group['_members']:
            sys.exit(f'extract: no entries follow the head of D{group["first"]} to D{group["last"]}')
        group = None
    for line in lines:
        if line.startswith('## '):
            close()
            end_group()
            sections.append({'title': line[3:].strip(), 'intro': [], 'entries': []})
        elif GROUP.match(line):
            close()
            end_group()
            heads += 1
            m = GROUP.match(line)
            group = {'first': int(m.group(1)), 'last': int(m.group(2)), '_members': []}
            cur = [line]
        elif ENTRY.match(line):
            close()
            n = int(ENTRY.match(line).group(1))
            if group is not None and not group['first'] <= n <= group['last']:
                end_group()
            if not sections:
                sections.append({'title': '', 'intro': [], 'entries': []})
            entries.append({'section': len(sections) - 1, '_raw': None, '_group': group})
            if group is not None:
                group['_members'].append(n)
            cur = [line]
        elif cur is not None:
            cur.append(line)
        elif sections:
            sections[-1]['intro'].append(line)
        elif not line.startswith('# '):
            preamble.append(line)
    close()
    end_group()

    if len(entries) + heads != plain:
        sys.exit(f'extract: parsed {len(entries)} entries and {heads} heads of groups, but {plain} lines start **D')

    out, numbers = [], set()
    for order, e in enumerate(entries):
        n, title, attr, body = attribution(e['_raw'], person)
        if n in numbers:
            sys.exit(f'extract: D{n} appears twice')
        numbers.add(n)
        grp = None
        if e['_group'] is not None:
            g = group_head(e['_group']['_raw'], person)
            grp = {'first': g['first'], 'last': g['last'], 'title': g['title'], 'text': g['text']}
            # An entry with no attribution of its own has its group's.
            if attr['class'] == 'none':
                attr = dict(g['attribution'], group=True)
        sections[e['section']]['entries'].append(n)
        whole = title + '\n' + attr['text'] + '\n' + body
        retires, retired_by = retirements(n, (title, attr['text'], body))
        out.append({
            'n': n, 'title': title, 'section': e['section'], 'order': order,
            'attribution': attr, 'body': body,
            'mentions': sorted(mentions(whole) - {n}),
            'mentioned_by': [],
            'retires': [{'n': m, 'phrase': p} for m, p in sorted(retires.items())],
            'retired_by': [{'n': m, 'phrase': p} for m, p in sorted(retired_by.items())],
            'rejected': rejected(body),
            'tests': tests(whole),
            'first_seen': None, 'edits': None,
            **({'group': grp} if grp else {}),
        })

    by_n = {e['n']: e for e in out}
    unresolved = []
    for e in out:
        for m in e['mentions']:
            if m in by_n:
                by_n[m]['mentioned_by'].append(e['n'])
            else:
                unresolved.append({'from': e['n'], 'mention': m})
        e['mentions'] = [m for m in e['mentions'] if m in by_n]
        # Each side of a retirement says so, the phrase from where it was written.
        for r in e['retires']:
            if r['n'] in by_n:
                t = by_n[r['n']]['retired_by']
                if all(x['n'] != e['n'] for x in t):
                    t.append({'n': e['n'], 'phrase': r['phrase']})
        for r in e['retired_by']:
            if r['n'] in by_n:
                t = by_n[r['n']]['retires']
                if all(x['n'] != e['n'] for x in t):
                    t.append({'n': e['n'], 'phrase': r['phrase']})
    for e in out:
        e['mentioned_by'].sort()
        e['retires'].sort(key=lambda r: r['n'])
        e['retired_by'].sort(key=lambda r: r['n'])
        e['retires'] = [r for r in e['retires'] if r['n'] in by_n]
        e['retired_by'] = [r for r in e['retired_by'] if r['n'] in by_n]

    return {
        'format': 1,
        'person': person,
        'preamble': '\n'.join(preamble).strip(),
        'sections': [{'title': s['title'], 'intro': '\n'.join(s['intro']).strip(), 'entries': s['entries']}
                     for s in sections],
        'entries': out,
        'unresolved': unresolved,
        'counts': {
            'entries': len(out),
            'sections': len(sections),
            'mentions': sum(len(e['mentions']) for e in out),
            'attribution': {c: sum(1 for e in out if e['attribution']['class'] == c)
                            for c in ('user', 'default', 'other', 'none')},
            'retirements': sum(len(e['retires']) for e in out),
        },
    }

def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('log', help='a DECISIONS.md')
    ap.add_argument('-o', '--out', help='the JSON to write (stdout without it)')
    ap.add_argument('--doc', action='append', default=[], help='another document of the project (repeatable)')
    ap.add_argument('--other', action='append', default=[], help="a document shown beside them whose Dn aren't this log's (repeatable)")
    ap.add_argument('--census', help="a census.json, whose probes refused as `later N` wait for step N")
    args = ap.parse_args(argv)
    with open(args.log, encoding='utf-8') as f:
        data = extract(f.read())
    docs = []
    for path in args.doc + args.other:
        with open(path, encoding='utf-8') as f:
            docs.append(read_doc(path, f.read()))
        if path in args.other:
            docs[-1]['apart'] = True
    heading_retirements([d for d in docs if not d.get('apart')], data['entries'])
    data['counts']['retirements'] = sum(len(e['retires']) for e in data['entries'])
    join_docs(docs, data['entries'])
    texts = [data['preamble']] + [e['title'] + '\n' + e['attribution']['text'] + '\n' + e['body'] for e in data['entries']] \
        + [s['body'] for d in docs for s in d['sections']]
    data['docs'] = docs
    data['doc_refs'] = doc_refs(docs, texts)
    data['labels'] = labels(docs)
    census = None
    if args.census:
        with open(args.census, encoding='utf-8') as f:
            census = json.load(f)
    data['steps'] = steps(data, docs, census)
    data['counts']['docs'] = {d['name']: {
        'sections': len(d['sections']),
        'cites': len({m for s in d['sections'] for m in s['mentions']}),
        'drift': sum(len(s['drift']) for s in d['sections']),
        'status': {c: sum(1 for s in d['sections'] if s['status'] and s['status']['class'] == c)
                   for c, _ in STATUS + [('parked', '')] if any(s['status'] and s['status']['class'] == c for s in d['sections'])},
    } for d in docs}
    s = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(s)
    else:
        sys.stdout.write(s)
    c = data['counts']
    print(f"{args.log}: {c['entries']} entries in {c['sections']} sections, {c['mentions']} mentions, "
          f"{c['retirements']} retirements, {len(data['unresolved'])} unresolved", file=sys.stderr)
    for name, k in c['docs'].items():
        print(f"  {name}: {k['sections']} sections citing {k['cites']} decisions, {k['drift']} drift"
              + (f", status {k['status']}" if k['status'] else ''), file=sys.stderr)
    print(f"  quoted sections resolved: {sum(len(v) for v in data['doc_refs'].values())}; labels: {len(data['labels'])}", file=sys.stderr)
    if data['steps']:
        st = data['steps']
        print(f"  steps: {len(st['groups'])}, in {len(st['parts'])} parts "
              + ', '.join(f'{n} {s}' for s, n in st['totals']['parts'].items() if n)
              + ('' if st['source'] else ', from headings'), file=sys.stderr)

if __name__ == '__main__':
    main(sys.argv[1:])

#!/usr/bin/env python3
# measure.py's fast(), imported as it is, applied to one C file in place.
# Prints how many calls it renamed, to stderr only when asked (FAST_COUNT).
import os, re, sys
sys.path.insert(0, 'docs/briefs/step22e')
import measure
path = sys.argv[1]
text = open(path).read()
new = measure.fast(text)
if os.environ.get('FAST_COUNT'):
    n = sum(len(re.findall(r'\b' + f + r'_f\(cx, ', new)) for f in measure.FAST)
    print(f'{path}: {n}', file=sys.stderr)
open(path, 'w').write(new)

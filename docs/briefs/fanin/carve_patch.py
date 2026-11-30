"""The prototype of docs/briefs/fanin/README.md: the perl-core report's T8
(freed blocks on lists by size class, ../perl-core/alloc_patch.py), and
blocks of 256 bytes or less carved from 64 KB chunks of their own class,
never given back. A copy of the runtime, never the runtime itself:

    cp -r runtime /tmp/rt && python3 docs/briefs/fanin/carve_patch.py /tmp/rt

Each replacement must match once. Not a design: the chunks are never
freed, and the sweep still walks the list of every block."""
import os
import subprocess
import sys

dst = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(here, '..', 'perl-core', 'alloc_patch.py'), dst], check=True)


def sub(path, old, new):
    p = os.path.join(dst, path)
    s = open(p).read()
    n = s.count(old)
    assert n == 1, (path, old[:70], n)
    open(p, 'w').write(s.replace(old, new))


sub('rt.h', "    struct rt_block *free_blocks[17];\n",
    "    struct rt_block *free_blocks[17];\n    char *carve[17];\n    char *carve_end[17];\n")
sub('rt.c', """        uint64_t asked = cls <= 16 ? cls * 16 : size;
        block = malloc(asked);""", """        uint64_t asked = cls <= 16 ? cls * 16 : size;
        if (cls <= 16) {
            // A size class's blocks carved from chunks of their own, so that
            // they lie together, as jemalloc's do.
            if (cx->carve[cls] == NULL || cx->carve[cls] + asked > cx->carve_end[cls]) {
                cx->carve[cls] = malloc(65536);
                cx->carve_end[cls] = cx->carve[cls] ? cx->carve[cls] + 65536 : NULL;
            }
            block = cx->carve[cls] ? (rt_block *)cx->carve[cls] : NULL;
            if (block) cx->carve[cls] += asked;
        } else
        block = malloc(asked);""")
# The teardown frees every block; a carved one is not malloc's to free.
sub('rt.c', """        free(list);
        list = next;""", """        if (((list->marked >> 8) & 31) == 0) free(list);
        list = next;""")
print('ok')

import sys, os
dst = sys.argv[1]
def sub(path, old, new, count=1):
    p = os.path.join(dst, path); s = open(p).read(); n = s.count(old)
    assert n == count, (path, old[:70], n); open(p, 'w').write(s.replace(old, new))
# perl's arenas (sv.c new_SV / S_more_bodies): freed blocks of a size class kept on a list, handed out again
sub('rt.h', "\n} rt_ctx;", "\n    struct rt_block *free_blocks[17];\n} rt_ctx;")
sub('rt.c', "    block->marked = IS_ARRAY;", "    block->marked |= IS_ARRAY;")
sub('rt.c', """    rt_block *block = malloc(size);
    if (block == NULL && !collected) {
        rt_collect(cx);
        block = malloc(size);
    }
    if (block == NULL) rt_fault(cx, "out of memory");
    block->size = size;
    block->marked = 0;""", """    uint64_t cls = (size + 15) / 16;
    rt_block *block;
    if (cls <= 16 && cx->free_blocks[cls] != NULL) {
        block = cx->free_blocks[cls];
        cx->free_blocks[cls] = block->next;
    } else {
        uint64_t asked = cls <= 16 ? cls * 16 : size;
        block = malloc(asked);
        if (block == NULL && !collected) {
            rt_collect(cx);
            block = malloc(asked);
        }
        if (block == NULL) rt_fault(cx, "out of memory");
    }
    block->size = size;
    block->marked = cls <= 16 ? cls << 8 : 0;""")
sub('rt.c', """        } else {
            cx->held -= block->size;
            free(block);
        }
    }
    cx->since = 0;""", """        } else {
            cx->held -= block->size;
            uint64_t cls = (block->marked >> 8) & 31;
            if (cls != 0) {
                block->next = cx->free_blocks[cls];
                cx->free_blocks[cls] = block;
            } else {
                free(block);
            }
        }
    }
    cx->since = 0;""")
print('ok')

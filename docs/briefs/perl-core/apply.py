# Apply named experimental patches to a copy of the Curly runtime.
import sys, os, shutil
src, dst, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
def sub(path, old, new, count=1):
    p = os.path.join(dst, path)
    s = open(p).read()
    n = s.count(old)
    assert n == count, (path, old[:70], n)
    open(p, 'w').write(s.replace(old, new))
INT2 = "a.tag == RT_TAG_INT && b.tag == RT_TAG_INT"
def shift():
    sub('rt.h', "    uint64_t gone;          // how many of its pairs are holes, deleted\n} rt_array;",
                "    uint64_t gone;          // how many of its pairs are holes, deleted\n    uint64_t front;\n} rt_array;")
    sub('rt.c', "    return a->room * sizeof(rt_value) + a->slots * sizeof(uint32_t);",
                "    return (a->room + a->front) * sizeof(rt_value) + a->slots * sizeof(uint32_t);")
    sub('rt.c', "            free(((rt_array *)(list + 1))->items);",
                "            free(((rt_array *)(list + 1))->items == NULL ? NULL : ((rt_array *)(list + 1))->items - ((rt_array *)(list + 1))->front);")
    sub('rt.c', "            free(a->items);\n            free(a->index);\n            a->items = NULL;",
                "            free(a->items == NULL ? NULL : a->items - a->front);\n            free(a->index);\n            a->items = NULL;\n            a->front = 0;")
    sub('rt.c', "    a->count = a->room = a->slots = a->gone = 0;\n    a->items = NULL;",
                "    a->count = a->room = a->slots = a->gone = a->front = 0;\n    a->items = NULL;")
    sub('rt.c', "    if (count <= a->room) return;\n    if (count > ARRAY_MAX)",
        "    if (count <= a->room) return;\n    if (a->front != 0) {\n        memmove(a->items - a->front, a->items, a->count * sizeof(rt_value));\n        a->items -= a->front;\n        a->room += a->front;\n        a->front = 0;\n        if (count <= a->room) return;\n    }\n    if (count > ARRAY_MAX)")
    sub('rt.c', "    a->count -= 1;\n    shift_values(a, 0, 1, a->count);\n    return first;",
                "    a->count -= 1;\n    a->items += 1;\n    a->room -= 1;\n    a->front += 1;\n    return first;")
    sub('rt.c', "    uint64_t more = from->count;\n    reserve(cx, a, a->count + more);\n    shift_values(a, more, 0, a->count);",
        "    uint64_t more = from->count;\n    if (more <= a->front && from != a) {\n        a->items -= more;\n        a->front -= more;\n        a->room += more;\n        for (uint64_t n = 0; n < more; n++) a->items[n] = from->items[n];\n        a->count += more;\n        return rt_count(cx, array);\n    }\n    reserve(cx, a, a->count + more);\n    shift_values(a, more, 0, a->count);")
def itoa():
    sub('rt.c', 'static int format_number(rt_ctx *cx, rt_value v, char buf[32]) {\n    if (v.tag == RT_TAG_INT) return snprintf(buf, 32, "%" PRId64, v.as.i);',
'''static const char DIGIT_PAIRS[201] =
    "00010203040506070809101112131415161718192021222324252627282930313233343536373839"
    "40414243444546474849505152535455565758596061626364656667686970717273747576777879"
    "8081828384858687888990919293949596979899";
static int format_int(int64_t v, char *buf) {
    uint64_t u = v < 0 ? 0 - (uint64_t)v : (uint64_t)v;
    int neg = v < 0, n = 1;
    for (uint64_t t = u; t >= 10; t /= 10) n++;
    char *p = buf + neg + n;
    *p = '\\0';
    while (u >= 100) { unsigned r = (unsigned)(u % 100); u /= 100; p -= 2; p[0] = DIGIT_PAIRS[2 * r]; p[1] = DIGIT_PAIRS[2 * r + 1]; }
    if (u < 10) { *--p = (char)('0' + u); } else { p -= 2; p[0] = DIGIT_PAIRS[2 * u]; p[1] = DIGIT_PAIRS[2 * u + 1]; }
    if (neg) buf[0] = '-';
    return neg + n;
}
static int format_number(rt_ctx *cx, rt_value v, char buf[32]) {
    if (v.tag == RT_TAG_INT) return format_int(v.as.i, buf);''')
def sortkeys():
    sub('sort.c', "    int64_t answer;             // what the last comparison gave\n",
                  "    int64_t answer;             // what the last comparison gave\n    int64_t ia, ib;\n")
    sub('sort.c', "        s->where = N; \\\n        *a = s->list->items[X]; \\\n        *b = s->list->items[Y]; \\",
                  "        s->where = N; \\\n        s->ia = X; \\\n        s->ib = Y; \\\n        *a = s->list->items[s->ia]; \\\n        *b = s->list->items[s->ib]; \\")
    sub('sort.c', "                s->where = 1;\n                *a = s->list->items[0];",
                  "                s->where = 1;\n                s->ia = s->ib = 0;\n                *a = s->list->items[0];")
    sub('sort.c', """    rt_sort *s = rt_sort_begin(cx, list, 0);
    rt_value a, b;
    while (rt_sort_next(cx, s, &a, &b)) rt_sort_answer(cx, s, rt_str_cmp(cx, a, b));
    rt_sort_end(cx, s, into);""", """    uint64_t n = given->count;
    const rt_str **keys = n > 0 ? malloc(n * sizeof *keys) : NULL;
    scratch *numbers = n > 0 ? malloc(n * sizeof *numbers) : NULL;
    if (n > 0 && (keys == NULL || numbers == NULL)) rt_fault(cx, "out of memory");
    for (uint64_t k = 0; k < n; k++) keys[k] = to_str(cx, given->items[k], &numbers[k]);
    rt_sort *s = rt_sort_begin(cx, list, 0);
    rt_value a, b;
    while (rt_sort_next(cx, s, &a, &b)) {
        const rt_str *p = keys[s->ia], *q = keys[s->ib];
        int c = memcmp(p->bytes, q->bytes, p->len < q->len ? p->len : q->len);
        if (c == 0) c = (p->len > q->len) - (p->len < q->len);
        s->answer = (c > 0) - (c < 0);
    }
    free(keys);
    free(numbers);
    rt_sort_end(cx, s, into);""")
def intfast():
    for op, b in (('add', 'add'), ('sub', 'sub'), ('mul', 'mul')):
        sub('rt.c', f"rt_value rt_{op}(rt_ctx *cx, rt_value a, rt_value b) {{\n    number x",
            f"rt_value rt_{op}(rt_ctx *cx, rt_value a, rt_value b) {{\n    if ({INT2}) {{\n        int64_t r;\n        if (__builtin_{b}_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, \"integer overflow\");\n        return rt_int(r);\n    }}\n    number x")
    sub('rt.c', "rt_value rt_mod(rt_ctx *cx, rt_value a, rt_value b) {\n    number left",
        f"rt_value rt_mod(rt_ctx *cx, rt_value a, rt_value b) {{\n    if ({INT2}) {{\n        int64_t x = a.as.i, y = b.as.i;\n        if (y == 0) rt_fault(cx, \"modulus by zero\");\n        if (y == -1) return rt_int(0);\n        int64_t r = x % y;\n        if (r != 0 && (r < 0) != (y < 0)) r += y;\n        return rt_int(r);\n    }}\n    number left")
    sub('rt.c', "static int compare_numbers(rt_ctx *cx, rt_value a, rt_value b) {\n    number x",
        f"static int compare_numbers(rt_ctx *cx, rt_value a, rt_value b) {{\n    if ({INT2}) return (a.as.i > b.as.i) - (a.as.i < b.as.i);\n    number x")
    sub('rt.c', "static int64_t whole_of(rt_ctx *cx, rt_value v) {\n    number x",
        "static int64_t whole_of(rt_ctx *cx, rt_value v) {\n    if (v.tag == RT_TAG_INT) return v.as.i;\n    number x")
def emitint():
    sub('rt.c', "static void emit_checked(rt_ctx *cx, rt_value v, int newline, int write) {\n    char buf[32];",
                "static void emit_checked(rt_ctx *cx, rt_value v, int newline, int write) {\n    if (!write && v.tag == RT_TAG_INT) return;\n    char buf[32];")
def readline():
    sub('io.c', """    size_t n = 0;
    int c = EOF;
    while (!*ended) {
        c = getc(in);
        if (c == EOF) {
            if (ferror(in)) rt_fault(cx, "read of a file failed");
            *ended = 1;
            cx->perl_errno = 0;
            cx->open_failed = 0;
            cx->underflowed = 0;
            break;
        }
        if (n == cx->read_room) {
            size_t room = cx->read_room ? 2 * cx->read_room : 256;
            char *grown = realloc(cx->read_buf, room);
            if (grown == NULL) rt_fault(cx, "out of memory");
            cx->read_buf = grown;
            cx->read_room = room;
        }
        cx->read_buf[n++] = (char)c;
        if (c == '\\n') break;
    }""", """    size_t n = 0;
    if (!*ended) {
        ssize_t got = getdelim(&cx->read_buf, &cx->read_room, '\\n', in);
        if (got < 0 && ferror(in)) rt_fault(cx, "read of a file failed");
        if (got > 0) n = (size_t)got;
        if (got < 0 || cx->read_buf[n - 1] != '\\n') {
            if (ferror(in)) rt_fault(cx, "read of a file failed");
            *ended = 1;
            cx->perl_errno = 0;
            cx->open_failed = 0;
            cx->underflowed = 0;
        }
    }""")
def ascii():
    sub('io.c', """    const rt_str *s = str_new(cx, n + high, n, &out);
    for (size_t k = 0; k < n; k++) {""", """    const rt_str *s = str_new(cx, n + high, n, &out);
    if (high == 0) {
        if (n) memcpy(out, b, n);
        return rt_string(s);
    }
    for (size_t k = 0; k < n; k++) {""")
def rebuf():
    sub('rt.h', "    rt_array *last_file;\n} rt_ctx;", "    rt_array *last_file;\n    int64_t *re_caps, *re_stack, *re_found;\n    uint8_t *re_tried;\n    uint64_t re_caps_cap, re_stack_cap, re_found_cap, re_tried_cap;\n} rt_ctx;")
    sub('regex.c', "static void re_free(re_run *m) {\n    free(m->caps);\n    free(m->stack);\n    free(m->found);\n    free(m->tried);\n",
                   "static void re_free(re_run *m) {\n    m->caps = m->stack = m->found = NULL;\n    m->tried = NULL;\n")
    sub('regex.c', """static void re_push(re_run *m, int64_t a, int64_t b) {
    if (m->sp + 2 > m->room) {
        uint64_t room = m->room ? m->room * 2 : 192;
        re_count(m, (room - m->room) * sizeof(int64_t));
        int64_t *grown = realloc(m->stack, room * sizeof(int64_t));
        if (grown == NULL) re_fault(m, "out of memory");
        m->stack = grown;
        m->room = room;
    }""", """static int64_t *re_keep(re_run *m, int64_t **buf, uint64_t *cap, uint64_t n) {
    if (n > *cap) {
        int64_t *grown = realloc(*buf, n * sizeof(int64_t));
        if (grown == NULL) re_fault(m, "out of memory");
        *buf = grown;
        *cap = n;
    }
    return *buf;
}

static void re_push(re_run *m, int64_t a, int64_t b) {
    if (m->sp + 2 > m->room) {
        uint64_t room = m->room ? m->room * 2 : 192;
        re_count(m, (room - m->room) * sizeof(int64_t));
        m->stack = re_keep(m, &m->cx->re_stack, &m->cx->re_stack_cap, room);
        m->room = room;
    }""")
    sub('regex.c', """        m->tried = calloc(m->tried_bytes, 1);
        if (m->tried != NULL) return 1;""", """        rt_ctx *cx = m->cx;
        if (m->tried_bytes > cx->re_tried_cap) {
            free(cx->re_tried);
            cx->re_tried = malloc(m->tried_bytes);
            cx->re_tried_cap = cx->re_tried == NULL ? 0 : m->tried_bytes;
        }
        m->tried = cx->re_tried;
        if (m->tried != NULL) {
            memset(m->tried, 0, m->tried_bytes);
            return 1;
        }""")
    sub('regex.c', """    m->caps = malloc(sizeof(int64_t) * 2 * (size_t)(re->groups + 1));
    if (m->caps == NULL) re_fault(m, "out of memory");""", """    m->caps = re_keep(m, &cx->re_caps, &cx->re_caps_cap, 2 * (uint64_t)(re->groups + 1));""")
    sub('regex.c', """            int64_t *grown = realloc(m.found, room * sizeof(int64_t));
            if (grown == NULL) re_fault(&m, "out of memory");
            m.found = grown;
            m.found_room = room;""", """            m.found = re_keep(&m, &cx->re_found, &cx->re_found_cap, room);
            m.found_room = room;""")
    sub('regex.c', "free(found);", "(void)found;", 2)
def reclass():
    sub('regex.c', "static int re_in(const uint32_t *t, size_t n, uint32_t c) {\n    size_t lo = 0, hi = n;",
        "static int re_in(const uint32_t *t, size_t n, uint32_t c) {\n    if (c < 0x80) {\n        for (size_t k = 0; k < n && t[2 * k] <= c; k++) if (c <= t[2 * k + 1]) return 1;\n        return 0;\n    }\n    size_t lo = 0, hi = n;")
for n in names:
    if n: globals()[n]()
print('applied', names)

// Step 20a: a transliteration, `tr///` and `y///` (D351, D358). Its two
// lists were made a table as the program compiled (compiler/src/trans.ts):
// ranges of characters, sorted and apart, each with what its characters
// become. No pattern and no matcher: one walk of the string to count, and
// one to make the new string, each character looked up by halving.
// rt.c includes this file after regex.c; it uses utf8_put and utf8_size
// from more16d.c.

// The range that holds c, or NULL.
static const int32_t *trans_find(const rt_trans *t, uint32_t c) {
    int32_t lo = 0, hi = t->count;
    while (lo < hi) {
        int32_t mid = lo + (hi - lo) / 2;
        const int32_t *r = t->ranges + 4 * mid;
        if (c < (uint32_t)r[0]) hi = mid;
        else if (c > (uint32_t)r[1]) lo = mid + 1;
        else return r;
    }
    return NULL;
}

// Whether the table takes c, which is what is counted, and if so what c
// becomes: itself, another character, or nothing. Under /c the table
// takes what no range holds (T903).
#define TR_SAME (-1)
#define TR_GONE (-2)
static int trans_one(const rt_trans *t, uint32_t c, int64_t *to) {
    const int32_t *r = trans_find(t, c);
    int32_t kind, base;
    if (t->complement) {
        if (r != NULL) return 0;
        kind = t->ckind;
        base = t->cto;
    } else {
        if (r == NULL) return 0;
        kind = r[2];
        base = r[3];
    }
    switch (kind) {
    case RT_TR_IDENTITY: *to = TR_SAME; break;
    case RT_TR_LINEAR: *to = (int64_t)base + ((int64_t)c - r[0]); break;
    case RT_TR_CONSTANT: *to = base; break;
    default: *to = TR_GONE; break;
    }
    return 1;
}

// One walk of the string: what it makes is written at `out` when that is
// not NULL, and its bytes and characters counted. Under /s a run of one
// character the table made is one character; a character the table
// deleted does not end the run, and one it did not take does (T925).
static void trans_walk(const rt_trans *t, const rt_str *s, char *out, uint64_t *bytes, uint64_t *chars) {
    int64_t last = -1;   // the character the table made last, or none
    int size;
    for (uint64_t at = 0; at < s->len; at += (uint64_t)size) {
        uint32_t c = decode(s->bytes + at, &size);
        int64_t to;
        if (!trans_one(t, c, &to)) {
            if (out != NULL) memcpy(out + *bytes, s->bytes + at, (size_t)size);
            *bytes += (uint64_t)size;
            *chars += 1;
            last = -1;
            continue;
        }
        if (to == TR_GONE) continue;
        uint32_t now = to == TR_SAME ? c : (uint32_t)to;
        if (t->squeeze && (int64_t)now == last) continue;
        last = now;
        if (out != NULL) utf8_put(out + *bytes, now);
        *bytes += (uint64_t)utf8_size(now);
        *chars += 1;
    }
}

// How many characters of the value the table takes: a `tr`'s value, an
// Int, 0 for none (T896). The value is made a string as `=~` makes one.
rt_value rt_trans_count(rt_ctx *cx, const rt_trans *t, rt_value subject) {
    scratch x;
    const rt_str *s = to_str(cx, subject, &x);
    int64_t n = 0, to;
    int size;
    for (uint64_t at = 0; at < s->len; at += (uint64_t)size) n += trans_one(t, decode(s->bytes + at, &size), &to);
    return rt_int(n);
}

// The new string: always a string, changed or not (T911). Its length is
// measured first, so that it is made once.
rt_value rt_trans_apply(rt_ctx *cx, const rt_trans *t, rt_value subject) {
    scratch x;
    const rt_str *s = to_str(cx, subject, &x);
    uint64_t bytes = 0, chars = 0;
    trans_walk(t, s, NULL, &bytes, &chars);
    char *out;
    const rt_str *made = str_new(cx, bytes, chars, &out);
    // Making it may have set a collection off; the value is the caller's,
    // still held, and read again.
    if (s->where != RT_STR_SCRATCH) s = alive(cx, s);
    uint64_t wrote = 0, counted = 0;
    trans_walk(t, s, out, &wrote, &counted);
    if (wrote != bytes) rt_internal(cx, "a transliteration made another length than it measured");
    return rt_string(made);
}

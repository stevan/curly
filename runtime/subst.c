// Step 20c: `s///` (D352 to D355), on step 19's matcher. The generated
// code drives it, since the runtime never calls a block (D83): every match
// is found first, in one run of the matcher over the string, which is the
// same throughout (T900), so that what the matcher remembers (D240) and its
// limit (D244) are the whole substitution's, as they are a list `/g`'s; the
// matches' bounds are kept in a list a slot holds, and nothing of the
// matcher's is held while the replacement, the program's own code, runs.
// Then, once a match and in order, the generated code works the replacement
// out and adds it, with the text before its match, to the new string, which
// grows in a buffer as a `.=`'s does (D326); and at the end the text after
// the last match. rt.c includes this file after split.c.

// The value an s/// works on, made a string as `=~` makes one (D48, D112,
// D36): a Str is itself, and a number or a boolean is made a string here,
// which the slot it is put in keeps while the replacements are worked out.
rt_value rt_subst_subject(rt_ctx *cx, rt_value v) {
    if (v.tag == RT_TAG_STR) return v;
    scratch x;
    const rt_str *s = to_str(cx, v, &x);
    char *bytes;
    // (What `to_str` gave is on this stack, or a constant: not the heap's.)
    const rt_str *made = str_new(cx, s->len, s->chars, &bytes);
    memcpy(bytes, s->bytes, s->len);
    return rt_string(made);
}

// Every match the s/// replaces, added to `found`: under /g the matches a
// list `/g` finds (T897), and otherwise the first. Each is where it and each
// group begin and end, two Ints apiece, -1 for a group that took no part.
void rt_subst_find(rt_ctx *cx, rt_value found, const rt_regex *re, rt_value subject) {
    scratch x;
    const rt_str *s = to_str(cx, subject, &x);
    re_run m;
    re_begin(cx, &m, re, s);
    int32_t width = 2 * (re->groups + 1);
    int64_t from = 0, notempty = -1;
    while (re_search(&m, from, notempty)) {
        if (m.nfound + (uint64_t)width > m.found_room) {
            uint64_t room = m.found_room ? m.found_room * 2 : 16 * (uint64_t)width;
            re_count(&m, (room - m.found_room) * sizeof(int64_t));
            int64_t *grown = realloc(m.found, room * sizeof(int64_t));
            if (grown == NULL) re_fault(&m, "out of memory");
            m.found = grown;
            m.found_room = room;
        }
        for (int32_t k = 0; k < width; k++) m.found[m.nfound++] = m.caps[k];
        if (!re->global) break;
        from = m.caps[1];
        notempty = m.caps[0] == m.caps[1] ? m.caps[1] : -1;
        if (from > m.len) break;
        re_forget(&m, from);
    }
    // (The machine's own memory goes first, but for the bounds, which stay
    // counted until they are in the list.)
    int64_t *bounds = m.found;
    uint64_t n = m.nfound, kept = m.found_room * sizeof(int64_t);
    m.found = NULL;
    m.counted -= kept;
    re_free(&m);
    // The list grows once, and may set a collection off: the subject and
    // the list are in their caller's slots, and the bounds are no values.
    rt_array *a = array_of(cx, found);
    reserve(cx, a, a->count + n);
    for (uint64_t k = 0; k < n; k++) a->items[a->count++] = rt_int(bounds[k]);
    free(bounds);
    cx->held -= kept;
}

static int64_t subst_bound(rt_ctx *cx, const rt_regex *re, rt_value found, int64_t k, int64_t which) {
    rt_array *a = array_of(cx, found);
    uint64_t at = (uint64_t)k * 2 * (uint64_t)(re->groups + 1) + (uint64_t)which;
    if (at >= a->count || a->items[at].tag != RT_TAG_INT) rt_internal(cx, "a substitution read past its matches");
    return a->items[at].as.i;
}

// How many matches there are to replace.
int64_t rt_subst_count(rt_ctx *cx, const rt_regex *re, rt_value found) {
    return (int64_t)(array_of(cx, found)->count / (2 * (uint64_t)(re->groups + 1)));
}

// `$n` of match `k` (D352): what its group `n` captured, undef when it took
// no part (T898); `$&`, `n` 0, the whole of it.
rt_value rt_subst_group(rt_ctx *cx, const rt_regex *re, rt_value subject, rt_value found, int64_t k, int64_t n) {
    int64_t from = subst_bound(cx, re, found, k, 2 * n);
    int64_t to = subst_bound(cx, re, found, k, 2 * n + 1);
    return re_piece(cx, alive(cx, subject.as.s), from, to);
}

// The new string so far, `made` (undef before the first), with the bytes
// `from` to `to` of the subject and then `t` after it: one allocation, as
// `.=` makes one (D326), the room of the buffer it is in used when it ends
// where the buffer's bytes do. The subject is in its caller's slot, and `t`
// is too, or on its caller's stack.
static rt_value subst_append(rt_ctx *cx, rt_value made, const rt_str *subject, int64_t from, int64_t to, const rt_str *t) {
    const rt_str *s = made.tag == RT_TAG_UNDEF ? &STR_FALSE : alive(cx, made.as.s);
    uint64_t gap = (uint64_t)(to - from), gap_chars = 0;
    for (int64_t k = from; k < to; k++) gap_chars += !continues(subject->bytes[k]);
    uint64_t more = gap + t->len, len = s->len + more, chars = s->chars + gap_chars + t->chars;
    char *bytes;
    if (len < SMALLEST) {
        const rt_str *joined = str_new(cx, len, chars, &bytes);
        memcpy(bytes, alive(cx, s)->bytes, s->len);
        memcpy(bytes + s->len, alive(cx, subject)->bytes + from, gap);
        memcpy(bytes + s->len + gap, t->bytes, t->len);
        return rt_string(joined);
    }
    if (s->where == RT_STR_SLICE) {
        rt_block *owner = *owner_of(s);
        rt_room *r = room_of(owner);
        if (s->len == r->used && r->room - r->used >= more) {
            rt_block *block = block_new(cx, sizeof(rt_block) + sizeof(rt_str) + sizeof(rt_block *));
            bytes = (char *)(r + 1);
            memcpy(bytes + r->used, alive(cx, subject)->bytes + from, gap);
            memcpy(bytes + r->used + gap, t->bytes, t->len);
            r->used += more;
            return rt_string(slice_new(block, owner, bytes, len, chars));
        }
    }
    uint64_t room = 2 * len;
    rt_block *block = block_new(cx, sizeof(rt_block) + sizeof(rt_str) + sizeof(rt_block *) + sizeof(rt_room) + room);
    block->marked |= IS_BUFFER;
    rt_room *r = room_of(block);
    r->room = room;
    r->used = len;
    bytes = (char *)(r + 1);
    memcpy(bytes, alive(cx, s)->bytes, s->len);
    memcpy(bytes + s->len, alive(cx, subject)->bytes + from, gap);
    memcpy(bytes + s->len + gap, t->bytes, t->len);
    return rt_string(slice_new(block, block, bytes, len, chars));
}

// Match `k` replaced: the text between the last match and this one, then
// the replacement, made a string as `.` makes one (undef, a reference and
// a whole Num from 10^15 fault, D48, D112, D36).
rt_value rt_subst_add(rt_ctx *cx, rt_value made, const rt_regex *re, rt_value subject, rt_value found, int64_t k, rt_value replacement) {
    scratch y;
    const rt_str *t = to_str(cx, replacement, &y);
    int64_t from = k == 0 ? 0 : subst_bound(cx, re, found, k - 1, 1);
    int64_t to = subst_bound(cx, re, found, k, 0);
    return subst_append(cx, made, alive(cx, subject.as.s), from, to, t);
}

// The new string, whole: the text after the last match added.
rt_value rt_subst_rest(rt_ctx *cx, rt_value made, const rt_regex *re, rt_value subject, rt_value found) {
    int64_t n = rt_subst_count(cx, re, found);
    const rt_str *s = alive(cx, subject.as.s);
    int64_t from = n == 0 ? 0 : subst_bound(cx, re, found, n - 1, 1);
    return subst_append(cx, made, s, from, (int64_t)s->len, &STR_FALSE);
}

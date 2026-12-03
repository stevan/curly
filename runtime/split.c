// Step 20b: `split` (D356, D357, D359), on step 19's matcher. perl's own
// walk (pp_split): from where a field begins, the next match that ends
// past it, so that a match of no length is never where a field begins and
// the matcher backtracks for a longer one there (T894; the matcher's
// `notempty` is that place, every time); the field before the match, then
// what each group captured, undef for one that took no part; the field
// after the last match, kept when the string goes on past it or when a
// limit was given; and with none, or 0, every trailing value that is the
// empty string or undef taken away, a field's or a group's (T895, T914).
// Awk's way first skips the blanks the string begins with, by perl's \s,
// and then splits on \s+ (T893, T924). rt.c includes this file after
// regex.c.

#define RT_SPLIT_AWK 1      // awk's way: the blanks first skipped
#define RT_SPLIT_LIMIT 2    // a limit given, or the unseen one (T891)

// The bounds of every value the split gives, two a value, -1 for undef,
// in `*found`, which the caller frees; and how many there are.
static uint64_t split_walk(rt_ctx *cx, const rt_regex *re, const rt_str *s, rt_value limit, int64_t how, int64_t **found, uint64_t *room_bytes) {
    // A limit is an Int: perl takes "2.7" and 2.7 for 2, in silence (T908).
    int64_t given = 0;
    if (how & RT_SPLIT_LIMIT) {
        if (limit.tag != RT_TAG_INT) rt_fault(cx, "split's limit is not a whole number: perl takes it for one, in silence");
        given = limit.as.i;
    }
    // Above 0, at most that many fields; at 0 or below, no bound.
    int64_t left = given > 0 ? given : INT64_MAX;
    int64_t len = (int64_t)s->len, at = 0;
    if (how & RT_SPLIT_AWK) {
        int size;
        while (at < len && re_in(RE_TABLE(RE_S), decode(s->bytes + at, &size))) at += size;
    }
    re_run m;
    re_begin(cx, &m, re, s);
    int32_t groups = re->groups;
    uint64_t n = 0;
    // Room for one more field and every group's capture.
    uint64_t width = 2 * (uint64_t)(groups + 1);
    while (at < len && --left) {
        if (!re_search(&m, at, at)) break;
        if (m.nfound + width + 2 > m.found_room) {
            uint64_t room = m.found_room ? m.found_room * 2 : 16 * width + 2;
            re_count(&m, (room - m.found_room) * sizeof(int64_t));
            int64_t *grown = realloc(m.found, room * sizeof(int64_t));
            if (grown == NULL) re_fault(&m, "out of memory");
            m.found = grown;
            m.found_room = room;
        }
        m.found[m.nfound++] = at;
        m.found[m.nfound++] = m.caps[0];
        for (int32_t k = 1; k <= groups; k++) {
            m.found[m.nfound++] = m.caps[2 * k];
            m.found[m.nfound++] = m.caps[2 * k + 1];
        }
        n += 1 + (uint64_t)groups;
        at = m.caps[1];
        re_forget(&m, at);
    }
    // The field after the last match.
    if (at < len || (n > 0 && given != 0)) {
        if (m.nfound + 2 > m.found_room) {
            uint64_t room = m.found_room + 2;
            re_count(&m, (room - m.found_room) * sizeof(int64_t));
            int64_t *grown = realloc(m.found, room * sizeof(int64_t));
            if (grown == NULL) re_fault(&m, "out of memory");
            m.found = grown;
            m.found_room = room;
        }
        m.found[m.nfound++] = at;
        m.found[m.nfound++] = len;
        n += 1;
    } else if (given == 0) {
        while (n > 0 && (m.found[2 * n - 2] < 0 || m.found[2 * n - 1] <= m.found[2 * n - 2])) n -= 1;
    }
    *found = m.found;
    *room_bytes = m.found_room * sizeof(int64_t);
    m.found = NULL;
    m.counted -= *room_bytes;
    re_free(&m);
    return n;
}

// Where a list is wanted: the fields, and between them the captures.
void rt_split(rt_ctx *cx, rt_value list, const rt_regex *re, rt_value subject, rt_value limit, int64_t how) {
    scratch x;
    const rt_str *s = to_str(cx, subject, &x);
    int64_t *found;
    uint64_t kept;
    uint64_t n = split_walk(cx, re, s, limit, how, &found, &kept);
    // A string made here may set a collection off: the list is in a slot,
    // and each piece goes into it as it is made.
    for (uint64_t k = 0; k < n; k++) {
        rt_value piece = re_piece(cx, s, found[2 * k], found[2 * k + 1]);
        rt_list_add(cx, list, piece);
    }
    free(found);
    cx->held -= kept;
}

// Where one value is wanted: how many values the list has (D359). A
// pattern that captures is refused there as the program compiles, perl's
// count taking a group a quantifier gave back for one that holds
// something (T912); given back by a sub to a caller that wants one value,
// it is a fault.
rt_value rt_split_count(rt_ctx *cx, const rt_regex *re, rt_value subject, rt_value limit, int64_t how) {
    if (re->groups > 0) rt_fault(cx, "split where one value is wanted, with a pattern that captures: perl's count is not its list's (T912)");
    scratch x;
    const rt_str *s = to_str(cx, subject, &x);
    int64_t *found;
    uint64_t kept;
    uint64_t n = split_walk(cx, re, s, limit, how, &found, &kept);
    free(found);
    cx->held -= kept;
    return rt_int((int64_t)n);
}

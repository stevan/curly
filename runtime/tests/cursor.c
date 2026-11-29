// The character cursor (D322, review R6): where the last string past
// ASCII was indexed, so that a loop over one walks it once. It is a place
// to start and never a reference, keyed on the string's bytes, its length
// and the collection it was read in; these cases show that key at work.
// The argument says which case.
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#include "rt.h"

static const char *which;
static const rt_str AB = { 2, 2, "ab", RT_STR_CONSTANT };

static int is(const char *name) {
    return strcmp(which, name) == 0;
}

static void show(const char *what, rt_value v) {
    printf("%s: ", what);
    fwrite(v.as.s->bytes, 1, (size_t)v.as.s->len, stdout);
    printf("\n");
}

static rt_value chr(rt_ctx *cx, int c) {
    return rt_chr(cx, rt_int(c));
}

static void body(rt_ctx *cx) {
    rt_value slots[9];
    rt_frame frame;
    rt_enter(cx, &frame, slots, 9);
    cx->line = 1;
    // "ab☺♥é", ten bytes: a@0 b@1 ☺@2 ♥@5 é@8. And "ééééab", ten bytes too,
    // whose fourth character begins at byte 6, inside the ♥ of the other.
    // Every piece is in a slot before the next allocation, which may
    // collect (CURLY_GC_STRESS).
    slots[6] = chr(cx, 9786);
    slots[7] = chr(cx, 9829);
    slots[8] = chr(cx, 233);
    slots[0] = rt_concat(cx, rt_string(&AB), slots[6]);
    slots[1] = rt_concat(cx, slots[7], slots[8]);
    slots[2] = rt_repeat(cx, slots[8], rt_int(4));
    if (is("stale") || is("current")) {
        // A cursor left by some other string at this string's own bytes and
        // length, as one freed in a collection would leave it: in an older
        // generation it is not used, and character 2 is the ☺. (In the
        // current one it would be believed, and give the ♥: so the
        // generation is all that keeps it out. "current" shows that, and is
        // the case the key exists to make impossible.)
        slots[3] = rt_concat(cx, slots[0], slots[1]);
        const rt_str *b = slots[3].as.s;
        cx->cursor_bytes = b->bytes;
        cx->cursor_len = b->len;
        cx->cursor_generation = is("stale") ? cx->generation - 1 : cx->generation;
        cx->cursor_k = 3;
        cx->cursor_at = 6;
        show("character 2", rt_substr3(cx, slots[3], rt_int(2), rt_int(1)));
    }
    if (is("reused")) {
        // The same, made by the collector: "ééééab" indexed at character 2,
        // which leaves the cursor at character 3, byte 6; then dropped and
        // collected, and "ab☺♥é" made by one allocation of the same size,
        // which the C library will often put where the first was.
        slots[4] = rt_concat(cx, slots[2], rt_string(&AB));
        show("first, character 2", rt_substr3(cx, slots[4], rt_int(2), rt_int(1)));
        const char *was = slots[4].as.s->bytes;
        slots[4] = rt_undef();
        rt_collect(cx);
        slots[5] = rt_concat(cx, slots[0], slots[1]);
        printf("at the same place: %s\n", slots[5].as.s->bytes == was ? "yes" : "no");
        show("second, character 2", rt_substr3(cx, slots[5], rt_int(2), rt_int(1)));
        printf("index of the heart: %" PRId64 "\n", rt_index2(cx, slots[5], slots[1]).as.i);
    }
    if (is("alternate")) {
        // Two strings in turn: each finds the cursor on the other, and
        // starts again; slower, and the same answers.
        slots[3] = rt_concat(cx, slots[0], slots[1]);
        slots[4] = rt_concat(cx, slots[2], rt_string(&AB));
        for (int64_t k = 0; k < 5; k++) {
            rt_value x = rt_substr3(cx, slots[3], rt_int(k), rt_int(1));
            printf("%" PRId64 ": ", k);
            fwrite(x.as.s->bytes, 1, (size_t)x.as.s->len, stdout);
            rt_value y = rt_substr3(cx, slots[4], rt_int(5 - k), rt_int(1));
            printf(" ");
            fwrite(y.as.s->bytes, 1, (size_t)y.as.s->len, stdout);
            printf(" %" PRId64 " %" PRId64 "\n", rt_index3(cx, slots[4], slots[8], rt_int(k)).as.i,
                rt_rindex3(cx, slots[3], slots[1], rt_int(k)).as.i);
        }
    }
    rt_leave(cx, &frame);
}

int main(int argc, char **argv) {
    which = argc > 1 ? argv[1] : "";
    return rt_run(body, "cursor.pl");
}

// The runtime's layout as JSON, for the guts page (tools/guts/build.py).
// The page draws structs field by field, with offsets and sizes; every
// such number is read from here, so a field added to the runtime moves
// the drawing instead of leaving it wrong. rt.c is included whole, since
// rt_block, rt_room and the class layout are its own and not rt.h's.
#include "rt.c"

#include <stdio.h>

static int guts_first = 1;
static void guts_key(const char *k) { printf("%s\n  \"%s\": ", guts_first ? "" : ",", k); guts_first = 0; }
static void guts_num(const char *k, uint64_t n) { guts_key(k); printf("%llu", (unsigned long long)n); }

#define SIZE(t) guts_num("sizeof." #t, sizeof(t))
#define OFF(t, f) guts_num("offsetof." #t "." #f, offsetof(t, f))

int main(void) {
    printf("{");
    SIZE(rt_value); OFF(rt_value, tag); OFF(rt_value, as);
    SIZE(rt_str); OFF(rt_str, len); OFF(rt_str, chars); OFF(rt_str, bytes); OFF(rt_str, where);
    SIZE(rt_block); OFF(rt_block, next); OFF(rt_block, size); OFF(rt_block, marked);
    SIZE(rt_room); OFF(rt_room, used); OFF(rt_room, room);
    SIZE(rt_array); OFF(rt_array, count); OFF(rt_array, room); OFF(rt_array, items); OFF(rt_array, dead);
    OFF(rt_array, frozen); OFF(rt_array, index); OFF(rt_array, slots); OFF(rt_array, gone); OFF(rt_array, front);
    OFF(rt_array, blessed);
    SIZE(rt_frame); OFF(rt_frame, prev); OFF(rt_frame, count); OFF(rt_frame, slots); OFF(rt_frame, live);
    OFF(rt_frame, base); OFF(rt_frame, top);
    SIZE(rt_ctx); SIZE(rt_try);
    guts_num("sizeof.pointer", sizeof(void *));
    guts_num("tag.INT", RT_TAG_INT); guts_num("tag.NUM", RT_TAG_NUM); guts_num("tag.STR", RT_TAG_STR); guts_num("tag.UNDEF", RT_TAG_UNDEF);
    guts_num("tag.BOOL", RT_TAG_BOOL); guts_num("tag.ARRAY", RT_TAG_ARRAY); guts_num("tag.ABSENT", RT_TAG_ABSENT); guts_num("tag.HASH", RT_TAG_HASH);
    guts_num("tag.AREF", RT_TAG_AREF); guts_num("tag.HREF", RT_TAG_HREF); guts_num("tag.CELL", RT_TAG_CELL); guts_num("tag.SREF", RT_TAG_SREF);
    guts_num("tag.CODE", RT_TAG_CODE); guts_num("tag.FN", RT_TAG_FN); guts_num("tag.OBJ", RT_TAG_OBJ); guts_num("tag.GLOB", RT_TAG_GLOB);
    guts_num("where.CONSTANT", RT_STR_CONSTANT); guts_num("where.HEAP", RT_STR_HEAP); guts_num("where.SCRATCH", RT_STR_SCRATCH);
    guts_num("where.DEAD", RT_STR_DEAD); guts_num("where.SLICE", RT_STR_SLICE);
    guts_num("const.RT_CALL_BYTES", RT_CALL_BYTES); guts_num("const.RT_DEPTH_LIMIT", RT_DEPTH_LIMIT);
    guts_num("const.FIRST_COLLECTION", FIRST_COLLECTION); guts_num("const.SMALLEST", SMALLEST);
    guts_num("class.OF", CLASS_OF); guts_num("class.NAME", CLASS_NAME); guts_num("class.PARENT", CLASS_PARENT);
    guts_num("class.FIELDS", CLASS_FIELDS); guts_num("class.MAKER", CLASS_MAKER); guts_num("class.DOES", CLASS_DOES);
    guts_num("class.TABLE", CLASS_TABLE);
    guts_num("core.OBJECT", RT_CORE_OBJECT); guts_num("core.ROLE", RT_CORE_ROLE); guts_num("core.CLASS", RT_CORE_CLASS);
    printf("\n}\n");
    return 0;
}

// Step 25a (D365 to D372): a value held to a type where the checker could
// not prove it, and everywhere under CURLY_TYPE_CHECK_ALL. rt.c includes
// this file after subst.c.
//
// A type is a value's tag (D367): `mask` has a bit for each tag the place
// may hold, and for a class's or a role's name `cls` is the class or the
// role, asked as `isa` and `does` ask (an instance with a representation
// carries its representation's tag, T954). Nothing is converted, and a
// value that passes is the value it was.

static void stamp_shown(rt_ctx *cx, const rt_array *a, char *into, size_t size);

// What a value is, for the fault: the type's own name where it has one.
static void type_given(rt_ctx *cx, rt_value v, char *into, size_t size) {
    switch (v.tag) {
    case RT_TAG_INT: snprintf(into, size, "an Int"); return;
    case RT_TAG_NUM: snprintf(into, size, "a Num"); return;
    case RT_TAG_STR: snprintf(into, size, "a Str"); return;
    case RT_TAG_UNDEF: snprintf(into, size, "undef"); return;
    case RT_TAG_BOOL: snprintf(into, size, "a Bool"); return;
    case RT_TAG_GLOB: snprintf(into, size, "a file handle"); return;
    default: break;
    }
    if (v.tag == RT_TAG_OBJ || repr_instance(v)) {
        rt_value name = rt_class_name(cx, v);
        const rt_str *s = alive(cx, name.as.s);
        snprintf(into, size, "an object of %.*s", (int)(s->len > 200 ? 200 : s->len), s->bytes);
        return;
    }
    snprintf(into, size, v.tag == RT_TAG_AREF ? "an ArrayRef" : v.tag == RT_TAG_HREF ? "a HashRef" : v.tag == RT_TAG_SREF ? "a reference to a scalar"
        : v.tag == RT_TAG_CODE || v.tag == RT_TAG_FN ? "a CodeRef" : "no value");
}

// And for a place that wants a reference to a typed container (step
// 25b-ii, D377), what the container it was given holds: the fault is
// otherwise `is ArrayRef[Int], and was given an ArrayRef`, which says
// nothing of why.
static void type_given_to(rt_ctx *cx, rt_value v, int how, char *into, size_t size) {
    if (!(how & (RT_TYPE_ARRAY_OF | RT_TYPE_HASH_OF)) || (v.tag != RT_TAG_AREF && v.tag != RT_TAG_HREF) || repr_instance(v)) { type_given(cx, v, into, size); return; }
    const rt_array *a = v.as.a;
    const char *ref = v.tag == RT_TAG_AREF ? "ArrayRef" : "HashRef";
    if (a->holds == 0 && a->holds_of == NULL) { snprintf(into, size, "%s %s whose %s has no type", v.tag == RT_TAG_AREF ? "an" : "a", ref, v.tag == RT_TAG_AREF ? "array" : "hash"); return; }
    char shown[256];
    stamp_shown(cx, a, shown, sizeof shown);
    snprintf(into, size, "%s %s[%.200s]", v.tag == RT_TAG_AREF ? "an" : "a", ref, shown);
}

static int type_holds(rt_ctx *cx, rt_value v, uint32_t mask, rt_value cls, int how) {
    // A reference to a container stamped exactly so (step 25b-ii, D377):
    // one with no stamp is none, an instance with a representation among
    // them, and an Int array is no array of Nums. The stamp is never
    // changed (D374), so a place that passed once holds from then on.
    if (how & (RT_TYPE_ARRAY_OF | RT_TYPE_HASH_OF)) {
        if (v.tag == RT_TAG_UNDEF) return (how & RT_TYPE_OR_UNDEF) != 0;
        if (v.tag != ((how & RT_TYPE_ARRAY_OF) ? RT_TAG_AREF : RT_TAG_HREF)) return 0;
        const rt_array *a = v.as.a;
        // (A role's block is no class's, so which of the two a stamp asks
        // is told by the block.)
        return a->holds == (mask | ((uint32_t)1 << RT_TAG_UNDEF)) && a->holds_of == ((how & 3) ? cls.as.a : NULL);
    }
    if (v.tag < 32 && ((mask >> v.tag) & 1)) return 1;
    // (What is no object is of no class and does no role; `does` would
    // fault of one in its own words.)
    if (how == 0 || (v.tag != RT_TAG_OBJ && !repr_instance(v))) return 0;
    rt_value is = how == 1 ? rt_isa(cx, v, cls) : rt_does(cx, v, cls);
    return is.as.i != 0;
}

// A place that is declared `shown`, holding `v`. `proven`: the checker
// says it cannot fail, so it is looked at only under the knob, and its
// failing is a bug of the compiler's (D368).
void rt_type_test(rt_ctx *cx, rt_value v, uint32_t mask, rt_value cls, int how, const char *shown, const char *what, int proven) {
    if (proven && !cx->type_all) return;
    if (type_holds(cx, v, mask, cls, how)) return;
    char given[256], both[768];
    type_given_to(cx, v, how, given, sizeof given);
    if (proven) {
        snprintf(both, sizeof both, "type: the compiler proved %.200s %.200s, and it holds %s", what, shown, given);
        rt_internal(cx, both);
    }
    snprintf(both, sizeof both, "type: %.200s is %.200s, and was given %s", what, shown, given);
    rt_fault(cx, both);
}

// What a sub with `returns` gives back, at its one way out: one value, of
// the type, wherever it was called (T943, T951). A call for nothing gets
// nothing, and nothing is asked of it. Where a list was wanted `r` is the
// list, or one value or none for a sub with nothing list-shaped in it.
void rt_type_returned(rt_ctx *cx, int want, rt_value r, uint32_t mask, rt_value cls, int how, const char *shown, const char *what) {
    if (want == RT_VOID) return;
    char both[768];
    if (r.tag == RT_TAG_ABSENT || (r.tag == RT_TAG_ARRAY && rt_list_length(cx, r) != 1)) {
        if (r.tag == RT_TAG_ABSENT || rt_list_length(cx, r) == 0) snprintf(both, sizeof both, "type: %.200s returns %.200s, and gave back nothing", what, shown);
        else snprintf(both, sizeof both, "type: %.200s returns %.200s, one value, and gave back %" PRId64, what, shown, rt_list_length(cx, r));
        rt_fault(cx, both);
    }
    rt_value v = r.tag == RT_TAG_ARRAY ? rt_list_item(cx, r, 0) : r;
    if (type_holds(cx, v, mask, cls, how)) return;
    char given[256];
    type_given_to(cx, v, how, given, sizeof given);
    snprintf(both, sizeof both, "type: %.200s returns %.200s, and gave back %s", what, shown, given);
    rt_fault(cx, both);
}

// Step 25b (D374 to D380). What a stamp says, for a fault: the type's
// name, from the tags it has a bit for, or the class's or role's.
static void stamp_shown(rt_ctx *cx, const rt_array *a, char *into, size_t size) {
    if (a->holds_of != NULL) {
        const rt_str *s = alive(cx, a->holds_of->items[CLASS_NAME].as.s);
        snprintf(into, size, "%.*s", (int)(s->len > 200 ? 200 : s->len), s->bytes);
        return;
    }
    uint32_t m = a->holds & ~((uint32_t)1 << RT_TAG_UNDEF);
    const uint32_t I = 1u << RT_TAG_INT, N = 1u << RT_TAG_NUM, S = 1u << RT_TAG_STR;
    snprintf(into, size, "%s", m == I ? "Int" : m == (I | N) ? "Num" : m == (I | N | S) ? "Str" : m == 1u << RT_TAG_BOOL ? "Bool"
        : m == 1u << RT_TAG_AREF ? "ArrayRef" : m == 1u << RT_TAG_HREF ? "HashRef" : m == (1u << RT_TAG_CODE | 1u << RT_TAG_FN) ? "CodeRef" : "typed");
}

// A value that a stamped container does not take (D374): a fault, where
// it was to be stored; and where it was read under the knob (D380),
// `internal:`, since then some store did not look.
static void stamp_fault(rt_ctx *cx, const rt_array *a, rt_value v, int read) {
    char shown[256], given[256], both[768];
    stamp_shown(cx, a, shown, sizeof shown);
    type_given(cx, v, given, sizeof given);
    const char *what = (a->holds_how & 4) ? "a value of" : "an element of";
    const char *kind = (a->holds_how & 4) ? "hash" : "array";
    if (read) {
        snprintf(both, sizeof both, "type: %s %s %.200s %s holds %s, which no store of it was held to", what, (shown[0] == 'A' || shown[0] == 'E' || shown[0] == 'I' || shown[0] == 'O' || shown[0] == 'U') ? "an" : "a", shown, kind, given);
        rt_internal(cx, both);
    }
    snprintf(both, sizeof both, "type: %s %s %.200s %s was given %s", what, (shown[0] == 'A' || shown[0] == 'E' || shown[0] == 'I' || shown[0] == 'O' || shown[0] == 'U') ? "an" : "a", shown, kind, given);
    rt_fault(cx, both);
}

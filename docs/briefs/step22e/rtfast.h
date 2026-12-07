// Step 22e's sketch, for measurement: each numeric operator's branch for
// two Ints (or Bools, whose payload is the Int 1 or 0) inline, and the
// runtime's operator for every other pair. No type proof: the tags decide
// as the program runs, and the answer is the runtime's own for every pair
// (equiv.c holds each to it). always_inline: the program's C is compiled
// at -O0, where gcc and clang inline nothing else.
//
// RTF_MOD_SIGN and RTF_MUL_CHECKED are 1; equiv.c sets one to 0 to see
// itself fail.
#ifndef RTF_MOD_SIGN
#define RTF_MOD_SIGN 1
#endif
#ifndef RTF_MUL_CHECKED
#define RTF_MUL_CHECKED 1
#endif
#include "rt.h"
#define RTF static inline __attribute__((always_inline))
#define RTF_INT(v) ((v).tag == RT_TAG_INT || (v).tag == RT_TAG_BOOL)
RTF rt_value rt_add_f(rt_ctx *cx, rt_value a, rt_value b) {
    int64_t r;
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) { if (__builtin_add_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_add(cx, a, b);
}
RTF rt_value rt_add_to_f(rt_ctx *cx, rt_value a, rt_value b) {
    int64_t r;
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) { if (__builtin_add_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_add_to(cx, a, b);
}
RTF rt_value rt_sub_f(rt_ctx *cx, rt_value a, rt_value b) {
    int64_t r;
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) { if (__builtin_sub_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_sub(cx, a, b);
}
RTF rt_value rt_mul_f(rt_ctx *cx, rt_value a, rt_value b) {
    int64_t r;
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) {
        if (__builtin_mul_overflow(a.as.i, b.as.i, &r) && RTF_MUL_CHECKED) rt_fault(cx, "integer overflow");
        return rt_int(r);
    }
    return rt_mul(cx, a, b);
}
RTF rt_value rt_mod_f(rt_ctx *cx, rt_value a, rt_value b) {
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) {
        int64_t y = b.as.i;
        if (y == 0) rt_fault(cx, "modulus by zero");
        if (y == -1) return rt_int(0);
        int64_t r = a.as.i % y;
        if (RTF_MOD_SIGN && r != 0 && (r < 0) != (y < 0)) r += y;
        return rt_int(r);
    }
    return rt_mod(cx, a, b);
}
RTF rt_value rt_sub_from_f(rt_ctx *cx, rt_value a, rt_value b) {
    int64_t r;
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) { if (__builtin_sub_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_sub_from(cx, a, b);
}
RTF rt_value rt_neg_f(rt_ctx *cx, rt_value a) {
    int64_t r;
    if (__builtin_expect(RTF_INT(a), 1)) { if (__builtin_sub_overflow((int64_t)0, a.as.i, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_neg(cx, a);
}
RTF rt_value rt_dec_f(rt_ctx *cx, rt_value a) {
    int64_t r;
    if (__builtin_expect(a.tag == RT_TAG_INT, 1)) { if (__builtin_sub_overflow(a.as.i, (int64_t)1, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_dec(cx, a);
}
RTF rt_value rt_num_cmp_f(rt_ctx *cx, rt_value a, rt_value b) {
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) return rt_int((a.as.i > b.as.i) - (a.as.i < b.as.i));
    return rt_num_cmp(cx, a, b);
}
RTF rt_value rt_inc_f(rt_ctx *cx, rt_value a) {
    int64_t r;
    if (__builtin_expect(a.tag == RT_TAG_INT, 1)) { if (__builtin_add_overflow(a.as.i, (int64_t)1, &r)) rt_fault(cx, "integer overflow"); return rt_int(r); }
    return rt_inc(cx, a);
}
#define RTF_CMP(name, op, slow) RTF rt_value name(rt_ctx *cx, rt_value a, rt_value b) { \
    if (__builtin_expect(RTF_INT(a) && RTF_INT(b), 1)) return rt_bool(a.as.i op b.as.i); \
    return slow(cx, a, b); }
RTF_CMP(rt_num_lt_f, <, rt_num_lt)
RTF_CMP(rt_num_gt_f, >, rt_num_gt)
RTF_CMP(rt_num_le_f, <=, rt_num_le)
RTF_CMP(rt_num_ge_f, >=, rt_num_ge)
RTF_CMP(rt_num_eq_f, ==, rt_num_eq)
RTF_CMP(rt_num_ne_f, !=, rt_num_ne)
RTF int rt_is_true_f(rt_ctx *cx, rt_value v) {
    if (__builtin_expect(v.tag == RT_TAG_BOOL || v.tag == RT_TAG_INT, 1)) return v.as.i != 0;
    return rt_is_true(cx, v);
}
RTF int rt_is_false_f(rt_ctx *cx, rt_value v) {
    if (__builtin_expect(v.tag == RT_TAG_BOOL || v.tag == RT_TAG_INT, 1)) return v.as.i == 0;
    return rt_is_false(cx, v);
}

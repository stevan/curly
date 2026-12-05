// The alternative step 22e replaced: step 26's first text had the
// generator call these on two values the checker proved Int (or Bool,
// whose payload is the Int 1 or 0, D47). measure.py's part 2 times them
// against rtfast.h, which needs no proof. always_inline: the program's C
// is compiled at -O0, where gcc and clang inline nothing else.
// RT26_GUARD 0: trusted; 1: the tags looked at under CURLY_TYPE_CHECK_ALL
// alone; 2: the tags looked at always.
#include "rt.h"
#define RT26_INLINE static inline __attribute__((always_inline))
RT26_INLINE void rt26_int(rt_ctx *cx, rt_value v) {
#if RT26_GUARD == 1
    if (__builtin_expect(cx->type_all, 0) && v.tag != RT_TAG_INT && v.tag != RT_TAG_BOOL) rt_internal(cx, "type: the compiler proved an Int");
#elif RT26_GUARD == 2
    if (__builtin_expect(v.tag != RT_TAG_INT && v.tag != RT_TAG_BOOL, 0)) rt_internal(cx, "type: the compiler proved an Int");
#else
    (void)cx; (void)v;
#endif
}
RT26_INLINE rt_value rt_int_add(rt_ctx *cx, rt_value a, rt_value b) {
    rt26_int(cx, a); rt26_int(cx, b);
    int64_t r;
    if (__builtin_add_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow");
    return rt_int(r);
}
RT26_INLINE rt_value rt_int_sub(rt_ctx *cx, rt_value a, rt_value b) {
    rt26_int(cx, a); rt26_int(cx, b);
    int64_t r;
    if (__builtin_sub_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow");
    return rt_int(r);
}
RT26_INLINE rt_value rt_int_mul(rt_ctx *cx, rt_value a, rt_value b) {
    rt26_int(cx, a); rt26_int(cx, b);
    int64_t r;
    if (__builtin_mul_overflow(a.as.i, b.as.i, &r)) rt_fault(cx, "integer overflow");
    return rt_int(r);
}
RT26_INLINE rt_value rt_int_mod(rt_ctx *cx, rt_value a, rt_value b) {
    rt26_int(cx, a); rt26_int(cx, b);
    int64_t y = b.as.i;
    if (y == 0) rt_fault(cx, "modulus by zero");
    if (y == -1) return rt_int(0);
    int64_t r = a.as.i % y;
    if (r != 0 && (r < 0) != (y < 0)) r += y;
    return rt_int(r);
}
// A comparison is a C truth, for an `if`, `?:` or `while` to test as it is.
RT26_INLINE int rt_int_lt(rt_ctx *cx, rt_value a, rt_value b) { rt26_int(cx, a); rt26_int(cx, b); return a.as.i < b.as.i; }
RT26_INLINE int rt_int_gt(rt_ctx *cx, rt_value a, rt_value b) { rt26_int(cx, a); rt26_int(cx, b); return a.as.i > b.as.i; }

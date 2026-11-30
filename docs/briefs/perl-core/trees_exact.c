#include "rt.h"

static const rt_str s1 = { 6, 6, "depth " };
static const rt_str s2 = { 2, 2, ": " };
static const rt_str s3 = { 29, 29, "long-lived tree of depth 14: " };

static rt_value sub_make(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED);
static rt_value sub_check(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED);

static rt_value sub_make(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED) {
    rt_value f[10];
    rt_frame frame;
    rt_value r = rt_undef();
    rt_value *g RT_UNUSED = cx->shared;
    if (argc < 1 || argc > 1) rt_fault_arguments(cx, "make", argc, 1, 1);
    rt_value *a0 RT_UNUSED = argc > 0 ? (flat != NULL ? &flat[0] : argv[0]) : NULL;
    rt_enter(cx, &frame, f, 10);
    frame.base = 1;
    f[0] = *a0; // $d
    {
        cx->line = 9;
        rt_value *p1 RT_UNUSED;
        rt_value *av2[1] RT_UNUSED;
        int64_t ac2 RT_UNUSED;
        rt_value *fl2 RT_UNUSED = NULL;
        rt_value *av3[1] RT_UNUSED;
        int64_t ac3 RT_UNUSED;
        rt_value *fl3 RT_UNUSED = NULL;
        f[1] = rt_num_eq(cx, f[0], rt_int(INT64_C(0)));
        if (rt_is_true(cx, f[1])) {
        f[2] = rt_array_new(cx);
        f[3] = rt_aref(cx, f[2]);
        p1 = &f[3];
        } else {
        f[4] = rt_array_new(cx); { void rt_reserve_exact(rt_ctx *, rt_value, uint64_t); rt_reserve_exact(cx, f[4], 2); }
        f[5] = rt_sub(cx, f[0], rt_int(INT64_C(1)));
        ac2 = 0;
        if ((&f[5])->tag != RT_TAG_ABSENT) av2[ac2++] = &f[5];
        frame.live = 1; frame.top = 6;
        f[6] = sub_make(cx, RT_LIST, ac2, av2, fl2, NULL);
        frame.top = 0;
        cx->line = 9;
        rt_list_add(cx, f[4], f[6]);
        f[7] = rt_sub(cx, f[0], rt_int(INT64_C(1)));
        ac3 = 0;
        if ((&f[7])->tag != RT_TAG_ABSENT) av3[ac3++] = &f[7];
        frame.live = 1; frame.top = 8;
        f[8] = sub_make(cx, RT_LIST, ac3, av3, fl3, NULL);
        frame.top = 0;
        cx->line = 9;
        rt_list_add(cx, f[4], f[8]);
        f[9] = rt_aref(cx, f[4]);
        p1 = &f[9];
        }
        r = (*p1);
        goto done;
    }
done: RT_UNUSED;
    rt_leave(cx, &frame);
    return r;
}

static rt_value sub_check(rt_ctx *cx, int want RT_UNUSED, int64_t argc, rt_value **argv RT_UNUSED, rt_value *flat RT_UNUSED, rt_value *self RT_UNUSED) {
    rt_value f[9];
    rt_frame frame;
    rt_value r = rt_undef();
    rt_value *g RT_UNUSED = cx->shared;
    if (argc < 1 || argc > 1) rt_fault_arguments(cx, "check", argc, 1, 1);
    rt_value *a0 RT_UNUSED = argc > 0 ? (flat != NULL ? &flat[0] : argv[0]) : NULL;
    rt_enter(cx, &frame, f, 9);
    frame.base = 1;
    f[0] = *a0; // $t
    {
        cx->line = 12;
        f[1] = rt_deref(cx, f[0], 0);
        f[2] = rt_count(cx, f[1]);
        if (rt_is_false(cx, f[2])) {
            {
                cx->line = 12;
                r = rt_int(INT64_C(1));
                goto done;
            }
        }
    }
    {
        cx->line = 13;
        rt_value *av1[1] RT_UNUSED;
        int64_t ac1 RT_UNUSED;
        rt_value *fl1 RT_UNUSED = NULL;
        rt_value *av2[1] RT_UNUSED;
        int64_t ac2 RT_UNUSED;
        rt_value *fl2 RT_UNUSED = NULL;
        f[1] = rt_deref(cx, f[0], 0);
        f[2] = rt_elem(cx, f[1], rt_int(INT64_C(0)));
        ac1 = 0;
        if ((&f[2])->tag != RT_TAG_ABSENT) av1[ac1++] = &f[2];
        frame.live = 1; frame.top = 3;
        f[3] = sub_check(cx, RT_SCALAR, ac1, av1, fl1, NULL);
        frame.top = 0;
        cx->line = 13;
        f[4] = rt_add(cx, rt_int(INT64_C(1)), f[3]);
        f[5] = rt_deref(cx, f[0], 0);
        f[6] = rt_elem(cx, f[5], rt_int(INT64_C(1)));
        ac2 = 0;
        if ((&f[6])->tag != RT_TAG_ABSENT) av2[ac2++] = &f[6];
        frame.live = 1; frame.top = 7;
        f[7] = sub_check(cx, RT_SCALAR, ac2, av2, fl2, NULL);
        frame.top = 0;
        cx->line = 13;
        f[8] = rt_add(cx, f[4], f[7]);
        r = f[8];
        goto done;
    }
done: RT_UNUSED;
    rt_leave(cx, &frame);
    return r;
}

static void curly_main(rt_ctx *cx) {
    rt_value f[12];
    rt_frame frame;
    rt_enter(cx, &frame, f, 12);
    frame.base = 7;
    f[0] = rt_array_new(cx);
    rt_argv(cx, &f[0]);
    f[1] = rt_undef();
    f[2] = rt_undef();
    f[3] = rt_array_new(cx);
    cx->shared = f;
    {
        cx->line = 16;
        rt_value *p1 RT_UNUSED;
        f[7] = rt_shift(cx, f[0]);
        p1 = &f[7];
        if (rt_is_undef(cx, *p1)) {
        f[8] = rt_int(INT64_C(10));
        p1 = &f[8];
        }
        f[9] = rt_add(cx, rt_int(INT64_C(0)), (*p1));
        f[1] = f[9];
    }
    {
        cx->line = 17;
        rt_value *av1[1] RT_UNUSED;
        int64_t ac1 RT_UNUSED;
        rt_value *fl1 RT_UNUSED = NULL;
        f[7] = rt_int(INT64_C(14));
        ac1 = 0;
        if ((&f[7])->tag != RT_TAG_ABSENT) av1[ac1++] = &f[7];
        frame.live = 4; frame.top = 8;
        f[8] = sub_make(cx, RT_SCALAR, ac1, av1, fl1, NULL);
        frame.top = 0;
        cx->line = 17;
        f[2] = f[8];
    }
    {
        cx->line = 18;
        f[7] = rt_array_new(cx);
        f[8] = rt_array_new(cx);
        rt_list_add(cx, f[8], rt_int(INT64_C(0)));
        rt_list_add_repeat(cx, f[7], f[8], rt_int(INT64_C(11)));
        rt_array_assign(cx, f[3], f[7]);
    }
    {
        cx->line = 19;
        int64_t at_0 = 0, end_0 RT_UNUSED = 0;
        int go_0 RT_UNUSED = 0;
        go_0 = rt_range_ends(cx, rt_int(INT64_C(1)), f[1], &at_0, &end_0);
        if (go_0) for (;; at_0++) {
            f[5] = rt_int(at_0); // $i
            {
                f[6] = rt_undef(); // my $d
                {
                    cx->line = 20;
                    f[7] = rt_mod(cx, f[5], rt_int(INT64_C(7)));
                    f[8] = rt_add(cx, rt_int(INT64_C(4)), f[7]);
                    f[6] = f[8];
                }
                {
                    cx->line = 21;
                    int64_t i1 RT_UNUSED;
                    rt_value *av2[1] RT_UNUSED;
                    int64_t ac2 RT_UNUSED;
                    rt_value *fl2 RT_UNUSED = NULL;
                    rt_value *av3[1] RT_UNUSED;
                    int64_t ac3 RT_UNUSED;
                    rt_value *fl3 RT_UNUSED = NULL;
                    i1 = rt_elem_make(cx, f[3], f[6]);
                    ac3 = 0;
                    if ((&f[6])->tag != RT_TAG_ABSENT) av3[ac3++] = &f[6];
                    frame.live = 7; frame.top = 7;
                    f[7] = sub_make(cx, RT_LIST, ac3, av3, fl3, NULL);
                    frame.top = 0;
                    cx->line = 21;
                    ac2 = 0;
                    if ((&f[7])->tag != RT_TAG_ABSENT) av2[ac2++] = &f[7];
                    frame.live = 7; frame.top = 8;
                    f[8] = sub_check(cx, RT_SCALAR, ac2, av2, fl2, NULL);
                    frame.top = 0;
                    cx->line = 21;
                    f[9] = rt_elem_get(cx, f[3], i1);
                    f[10] = rt_add_to(cx, f[9], f[8]);
                    rt_elem_put(cx, f[3], i1, f[10]);
                }
            }
            next_0: RT_UNUSED;
            if (at_0 == end_0) break;
        }
        last_0: RT_UNUSED;
    }
    {
        cx->line = 23;
        int64_t at_1 = 0, end_1 RT_UNUSED = 0;
        int go_1 RT_UNUSED = 0;
        go_1 = rt_range_ends(cx, rt_int(INT64_C(4)), rt_int(INT64_C(10)), &at_1, &end_1);
        if (go_1) for (;; at_1++) {
            f[5] = rt_int(at_1); // $_
            {
                {
                    cx->line = 23;
                    f[7] = rt_array_new(cx);
                    f[8] = rt_concat(cx, rt_string(&s1), f[5]);
                    f[9] = rt_concat(cx, f[8], rt_string(&s2));
                    f[10] = rt_elem(cx, f[3], f[5]);
                    f[11] = rt_concat(cx, f[9], f[10]);
                    rt_list_add(cx, f[7], f[11]);
                    rt_say_list(cx, f[7]);
                }
            }
            next_1: RT_UNUSED;
            if (at_1 == end_1) break;
        }
        last_1: RT_UNUSED;
    }
    {
        cx->line = 24;
        rt_value *av1[1] RT_UNUSED;
        int64_t ac1 RT_UNUSED;
        rt_value *fl1 RT_UNUSED = NULL;
        f[7] = rt_array_new(cx);
        rt_list_add(cx, f[7], rt_string(&s3));
        ac1 = 0;
        if ((&f[2])->tag != RT_TAG_ABSENT) av1[ac1++] = &f[2];
        frame.live = 4; frame.top = 8;
        f[8] = sub_check(cx, RT_LIST, ac1, av1, fl1, NULL);
        frame.top = 0;
        cx->line = 24;
        rt_list_add(cx, f[7], f[8]);
        rt_say_list(cx, f[7]);
    }
    rt_leave(cx, &frame);
}

int main(int argc, char **argv) {
    return rt_run_args(curly_main, "/home/user/curly/bench/trees.pl", argc, argv);
}

#include "rt.h"
rt_value rt_concat_n(rt_ctx *cx, int n, const rt_value *v);

static const rt_str s1 = { 5, 5, "alpha" };
static const rt_str s2 = { 4, 4, "beta" };
static const rt_str s3 = { 5, 5, "gamma" };
static const rt_str s4 = { 5, 5, "delta" };
static const rt_str s5 = { 7, 7, "epsilon" };
static const rt_str s6 = { 1, 1, "_" };
static const rt_str s7 = { 3, 3, " = " };
static const rt_str s8 = { 8, 8, " # note " };
static const int32_t re9c[] = { 15, 0, 6, 15, 2, 5, 0, 19, 0, 5, 2, 15, 3, 19, 1, 5, 4, 1, 61, 19, 2, 5, 6, 15, 4, 5, 8, 19, 3, 5, 10, 15, 5, 15, 1, 0 }; static const int32_t re9k[] = { 4, 0, 4, 0, 8, 0, 8, 0, 2, 0, 2, 0 }; static const rt_regex re9 = { re9c, re9k, 2, 0, 0, 36, 4, 0 };
static const int32_t re10c[] = { 15, 0, 6, 13, 6, 16, 1, 98, 1, 101, 1, 116, 1, 97, 14, 26, 1, 100, 1, 101, 1, 108, 1, 116, 1, 97, 18, 0, 1, 95, 15, 1, 0 }; static const int32_t re10k[] = { 0 }; static const rt_regex re10 = { re10c, re10k, 0, 0, 0, 33, 1, 0 };
static const int32_t re11c[] = { 15, 0, 15, 2, 5, 0, 19, 0, 5, 4, 15, 3, 15, 1, 0 }; static const int32_t re11k[] = { 0, 1, 97, 122, 0, 1, 97, 122 }; static const rt_regex re11 = { re11c, re11k, 1, 0, 1, 15, 1, 0 };
static const int32_t re12c[] = { 15, 0, 1, 122, 1, 122, 1, 122, 5, 0, 15, 1, 0 }; static const int32_t re12k[] = { 2, 0 }; static const rt_regex re12 = { re12c, re12k, 0, 0, 0, 13, 0, 0 };
static const rt_str s13 = { 0, 0, "" };
static const rt_str s14 = { 1, 1, " " };
static const rt_str s15 = { 1, 1, " " };

static void curly_main(rt_ctx *cx) {
    rt_value f[23];
    rt_frame frame;
    rt_enter(cx, &frame, f, 23);
    frame.base = 12;
    f[0] = rt_array_new(cx);
    rt_argv(cx, &f[0]);
    f[1] = rt_undef();
    f[2] = rt_array_new(cx);
    f[3] = rt_undef();
    f[4] = rt_undef();
    f[5] = rt_undef();
    cx->shared = f;
    {
        cx->line = 7;
        rt_value *p1 RT_UNUSED;
        f[12] = rt_shift(cx, f[0]);
        p1 = &f[12];
        if (rt_is_undef(cx, *p1)) {
        f[13] = rt_int(INT64_C(1000));
        p1 = &f[13];
        }
        f[14] = rt_add(cx, rt_int(INT64_C(0)), (*p1));
        f[1] = f[14];
    }
    {
        cx->line = 8;
        f[12] = rt_array_new(cx);
        rt_list_add(cx, f[12], rt_string(&s1));
        rt_list_add(cx, f[12], rt_string(&s2));
        rt_list_add(cx, f[12], rt_string(&s3));
        rt_list_add(cx, f[12], rt_string(&s4));
        rt_list_add(cx, f[12], rt_string(&s5));
        rt_array_assign(cx, f[2], f[12]);
    }
    {
        cx->line = 9;
        f[12] = rt_array_new(cx);
        rt_list_add(cx, f[12], rt_int(INT64_C(0)));
        rt_list_add(cx, f[12], rt_int(INT64_C(0)));
        rt_list_add(cx, f[12], rt_int(INT64_C(0)));
        f[3] = rt_list_item(cx, f[12], 0);
        f[4] = rt_list_item(cx, f[12], 1);
        f[5] = rt_list_item(cx, f[12], 2);
    }
    {
        cx->line = 10;
        int64_t at_0 = 0, end_0 RT_UNUSED = 0;
        int go_0 RT_UNUSED = 0;
        go_0 = rt_range_ends(cx, rt_int(INT64_C(1)), f[1], &at_0, &end_0);
        if (go_0) for (;; at_0++) {
            f[7] = rt_int(at_0); // $i
            {
                f[8] = rt_undef(); // my $line
                {
                    cx->line = 11;
                    f[12] = rt_mod(cx, f[7], rt_int(INT64_C(5)));
                    f[13] = rt_elem(cx, f[2], f[12]);
                    f[17] = rt_mul(cx, f[7], rt_int(INT64_C(7)));
                    f[18] = rt_mod(cx, f[17], rt_int(INT64_C(1000)));
                    f[21] = rt_mod(cx, f[7], rt_int(INT64_C(13)));
                    { rt_value p[8] = { f[13], rt_string(&s6), f[7], rt_string(&s7), f[18], rt_string(&s8), f[21] }; f[22] = rt_concat_n(cx, 7, p); }
                    f[8] = f[22];
                }
                f[9] = rt_undef(); // my $name
                f[10] = rt_undef(); // my $value
                {
                    cx->line = 12;
                    f[12] = rt_array_new(cx);
                    rt_match_list(cx, f[12], &re9, f[8]);
                    f[9] = rt_list_item(cx, f[12], 0);
                    f[10] = rt_list_item(cx, f[12], 1);
                }
                {
                    cx->line = 13;
                    f[12] = rt_defined(cx, f[10]);
                    if (rt_is_true(cx, f[12])) {
                        {
                            cx->line = 14;
                            f[3] = rt_add_to(cx, f[3], f[10]);
                        }
                        {
                            cx->line = 15;
                            f[12] = rt_match(cx, &re10, f[9]);
                            if (rt_is_true(cx, f[12])) {
                                {
                                    cx->line = 15;
                                    f[12] = rt_before_inc(cx, f[4]);
                                    f[4] = rt_inc(cx, f[4]);
                                }
                            }
                        }
                    }
                }
                f[11] = rt_array_new(cx); // my @w
                {
                    cx->line = 17;
                    f[12] = rt_array_new(cx);
                    rt_match_list(cx, f[12], &re11, f[8]);
                    rt_array_assign(cx, f[11], f[12]);
                }
                {
                    cx->line = 18;
                    f[12] = rt_count(cx, f[11]);
                    f[5] = rt_add_to(cx, f[5], f[12]);
                }
                {
                    cx->line = 19;
                    f[12] = rt_match(cx, &re12, f[8]);
                    if (rt_is_true(cx, f[12])) {
                        {
                            cx->line = 19;
                            f[4] = rt_add_to(cx, f[4], rt_int(INT64_C(100)));
                        }
                    }
                }
            }
            next_0: RT_UNUSED;
            if (at_0 == end_0) break;
        }
        last_0: RT_UNUSED;
    }
    {
        cx->line = 21;
        f[12] = rt_array_new(cx);
        f[13] = rt_concat(cx, f[3], rt_string(&s13));
        f[14] = rt_concat(cx, f[13], rt_string(&s14));
        f[15] = rt_concat(cx, f[14], f[4]);
        f[16] = rt_concat(cx, f[15], rt_string(&s15));
        f[17] = rt_concat(cx, f[16], f[5]);
        rt_list_add(cx, f[12], f[17]);
        rt_say_list(cx, f[12]);
    }
    rt_leave(cx, &frame);
}

int main(int argc, char **argv) {
    return rt_run_args(curly_main, "/home/user/curly/bench/regex.pl", argc, argv);
}

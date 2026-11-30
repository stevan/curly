#include "rt.h"
rt_value rt_concat_n(rt_ctx *cx, int n, const rt_value *v);

static const rt_str s1 = { 12, 12, "bench-io.txt" };
static const rt_str s2 = { 12, 12, "can't write " };
static const rt_str s3 = { 2, 2, ": " };
static const rt_str s4 = { 1, 1, "\012" };
static const rt_str s5 = { 5, 5, "line " };
static const rt_str s6 = { 4, 4, " of " };
static const rt_str s7 = { 2, 2, ": " };
static const rt_str s8 = { 1, 1, "\012" };
static const rt_str s9 = { 12, 12, "can't close " };
static const rt_str s10 = { 2, 2, ": " };
static const rt_str s11 = { 1, 1, "\012" };
static const rt_str s12 = { 11, 11, "can't read " };
static const rt_str s13 = { 2, 2, ": " };
static const rt_str s14 = { 1, 1, "\012" };
static const rt_str s15 = { 1, 1, " " };
static const rt_str s16 = { 0, 0, "" };
static const rt_str s17 = { 1, 1, " " };
static const rt_str s18 = { 1, 1, " " };

static void curly_main(rt_ctx *cx) {
    rt_value f[18];
    rt_frame frame;
    rt_enter(cx, &frame, f, 18);
    frame.base = 10;
    f[0] = rt_array_new(cx);
    rt_argv(cx, &f[0]);
    f[1] = rt_undef();
    f[2] = rt_undef();
    f[3] = rt_undef();
    f[4] = rt_undef();
    f[5] = rt_undef();
    f[6] = rt_undef();
    f[7] = rt_undef();
    cx->shared = f;
    {
        cx->line = 7;
        rt_value *p1 RT_UNUSED;
        f[10] = rt_shift(cx, f[0]);
        p1 = &f[10];
        if (rt_is_undef(cx, *p1)) {
        f[11] = rt_int(INT64_C(1000));
        p1 = &f[11];
        }
        f[12] = rt_add(cx, rt_int(INT64_C(0)), (*p1));
        f[1] = f[12];
    }
    {
        cx->line = 8;
        f[2] = rt_string(&s1);
    }
    {
        cx->line = 9;
        f[10] = rt_handle_new(cx);
        f[3] = f[10];
        frame.live = 8; frame.top = 11;
        f[11] = rt_open_write(cx, f[3], f[2]);
        frame.top = 0;
        if (rt_is_false(cx, f[11])) {
            {
                cx->line = 9;
                f[10] = rt_array_new(cx);
                f[11] = rt_concat(cx, rt_string(&s2), f[2]);
                f[12] = rt_concat(cx, f[11], rt_string(&s3));
                f[13] = rt_errstr(cx);
                f[14] = rt_concat(cx, f[12], f[13]);
                f[15] = rt_concat(cx, f[14], rt_string(&s4));
                rt_list_add(cx, f[10], f[15]);
                rt_die(cx, f[10]);
            }
        }
    }
    {
        cx->line = 10;
        int64_t at_0 = 0, end_0 RT_UNUSED = 0;
        int go_0 RT_UNUSED = 0;
        go_0 = rt_range_ends(cx, rt_int(INT64_C(1)), f[1], &at_0, &end_0);
        if (go_0) for (;; at_0++) {
            f[9] = rt_int(at_0); // $i
            {
                {
                    cx->line = 11;
                    f[10] = rt_array_new(cx);
                    f[11] = rt_handle_out(cx, f[3]);
                    rt_list_add(cx, f[10], f[11]);
                    { rt_value p[5] = { rt_string(&s5), f[9], rt_string(&s6), f[1], rt_string(&s7) }; f[15] = rt_concat_n(cx, 5, p); }
                    rt_list_add(cx, f[10], f[15]);
                    f[16] = rt_mul(cx, f[9], rt_int(INT64_C(17)));
                    f[17] = rt_mod(cx, f[16], rt_int(INT64_C(1000)));
                    rt_list_add(cx, f[10], f[17]);
                    rt_list_add(cx, f[10], rt_string(&s8));
                    rt_print_fh_list(cx, f[10]);
                }
            }
            next_0: RT_UNUSED;
            if (at_0 == end_0) break;
        }
        last_0: RT_UNUSED;
    }
    {
        cx->line = 13;
        f[10] = rt_close(cx, f[3]);
        if (rt_is_false(cx, f[10])) {
            {
                cx->line = 13;
                f[10] = rt_array_new(cx);
                f[11] = rt_concat(cx, rt_string(&s9), f[2]);
                f[12] = rt_concat(cx, f[11], rt_string(&s10));
                f[13] = rt_errstr(cx);
                f[14] = rt_concat(cx, f[12], f[13]);
                f[15] = rt_concat(cx, f[14], rt_string(&s11));
                rt_list_add(cx, f[10], f[15]);
                rt_die(cx, f[10]);
            }
        }
    }
    {
        cx->line = 14;
        f[10] = rt_handle_new(cx);
        f[4] = f[10];
        frame.live = 8; frame.top = 11;
        f[11] = rt_open_read(cx, f[4], f[2]);
        frame.top = 0;
        if (rt_is_false(cx, f[11])) {
            {
                cx->line = 14;
                f[10] = rt_array_new(cx);
                f[11] = rt_concat(cx, rt_string(&s12), f[2]);
                f[12] = rt_concat(cx, f[11], rt_string(&s13));
                f[13] = rt_errstr(cx);
                f[14] = rt_concat(cx, f[12], f[13]);
                f[15] = rt_concat(cx, f[14], rt_string(&s14));
                rt_list_add(cx, f[10], f[15]);
                rt_die(cx, f[10]);
            }
        }
    }
    {
        cx->line = 15;
        f[10] = rt_array_new(cx);
        rt_list_add(cx, f[10], rt_int(INT64_C(0)));
        rt_list_add(cx, f[10], rt_int(INT64_C(0)));
        rt_list_add(cx, f[10], rt_int(INT64_C(0)));
        f[5] = rt_list_item(cx, f[10], 0);
        f[6] = rt_list_item(cx, f[10], 1);
        f[7] = rt_list_item(cx, f[10], 2);
    }
    for (;;) {
        f[8] = rt_undef(); // my $line
        cx->line = 16;
        f[10] = rt_readline_fh(cx, f[4]);
        f[8] = f[10];
        if (rt_is_undef(cx, f[8])) break;
        {
            {
                {
                    cx->line = 17;
                    f[10] = rt_chomp(cx, f[8]);
                    f[8] = f[10];
                }
            }
            {
                cx->line = 18;
                f[10] = rt_before_inc(cx, f[5]);
                f[5] = rt_inc(cx, f[5]);
            }
            {
                cx->line = 19;
                f[10] = rt_length(cx, f[8]);
                f[7] = rt_add_to(cx, f[7], f[10]);
            }
            {
                cx->line = 20;
                f[10] = rt_rindex2(cx, f[8], rt_string(&s15));
                f[11] = rt_add(cx, f[10], rt_int(INT64_C(1)));
                f[12] = rt_substr2(cx, f[8], f[11]);
                f[13] = rt_add(cx, rt_int(INT64_C(0)), f[12]);
                f[6] = rt_add_to(cx, f[6], f[13]);
            }
        }
        next_1: RT_UNUSED;
    }
    last_1: RT_UNUSED;
    {
        cx->line = 22;
        f[10] = rt_close(cx, f[4]);
    }
    {
        cx->line = 23;
        f[10] = rt_array_new(cx);
        f[11] = rt_concat(cx, f[5], rt_string(&s16));
        f[12] = rt_concat(cx, f[11], rt_string(&s17));
        f[13] = rt_concat(cx, f[12], f[6]);
        f[14] = rt_concat(cx, f[13], rt_string(&s18));
        f[15] = rt_concat(cx, f[14], f[7]);
        rt_list_add(cx, f[10], f[15]);
        rt_say_list(cx, f[10]);
    }
    rt_leave(cx, &frame);
}

int main(int argc, char **argv) {
    return rt_run_args(curly_main, "/home/user/curly/bench/io.pl", argc, argv);
}

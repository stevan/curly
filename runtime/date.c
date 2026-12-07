// `gmtime`, `localtime`, `sleep`, `floor` and `ceil` (step 22d; D407 to
// D410). rt.c includes this file, after num.c, whose numbers it uses.

// From the first second of the year 0 through the last of 9999 (D407):
// past them perl goes on to years of nine digits, and at the far ends
// gives a year that is not the time's.
#define DATE_FIRST (-62167219200LL)
#define DATE_LAST 253402300799LL

_Static_assert(sizeof(time_t) == 8, "the dates need a time of 64 bits");

// The time asked of: a Num is cut down to the whole number below it, as
// perl cuts it (T981).
static void date_of(rt_ctx *cx, rt_value v, const char *name, int local, struct tm *tm) {
    number x = numeric(cx, v);
    double d = x.is_int ? 0.0 : floor(x.n);
    if (!x.is_int && isnan(d)) rt_fault(cx, "not a number");
    if (x.is_int ? (x.i < DATE_FIRST || x.i > DATE_LAST) : !(d >= (double)DATE_FIRST && d <= (double)DATE_LAST)) {
        char said[96];
        snprintf(said, sizeof said, "%s of a time outside the years 0 to 9999", name);
        rt_fault(cx, said);
    }
    time_t t = x.is_int ? (time_t)x.i : (time_t)d;
    if (local) {
        // The C library may look for the zone's file the first time, and
        // what that leaves in errno is perl's too (T988, D272).
        errno = 0;
        tzset();
        if (localtime_r(&t, tm) == NULL) rt_fault(cx, "localtime failed");
        if (errno != 0) {
            cx->perl_errno = errno;
            cx->open_failed = 1;
            cx->underflowed = 0;
        }
    } else if (gmtime_r(&t, tm) == NULL) {
        rt_fault(cx, "gmtime failed");
    }
}

// perl's own string of a date: `Thu Jan  1 00:00:00 1970`.
static rt_value date_string(rt_ctx *cx, const struct tm *tm) {
    static const char days[] = "SunMonTueWedThuFriSat";
    static const char months[] = "JanFebMarAprMayJunJulAugSepOctNovDec";
    char said[64];
    int n = snprintf(said, sizeof said, "%.3s %.3s %2d %02d:%02d:%02d %d", days + 3 * tm->tm_wday, months + 3 * tm->tm_mon,
        tm->tm_mday, tm->tm_hour, tm->tm_min, tm->tm_sec, tm->tm_year + 1900);
    return bytes_as_characters(cx, said, (size_t)n);
}

static void date_list(rt_ctx *cx, rt_value list, const struct tm *tm) {
    const int parts[9] = { tm->tm_sec, tm->tm_min, tm->tm_hour, tm->tm_mday, tm->tm_mon, tm->tm_year, tm->tm_wday, tm->tm_yday, tm->tm_isdst };
    for (int k = 0; k < 9; k++) rt_list_add(cx, list, rt_int(parts[k]));
}

rt_value rt_gmtime(rt_ctx *cx, rt_value v) {
    struct tm tm;
    date_of(cx, v, "gmtime", 0, &tm);
    return date_string(cx, &tm);
}

rt_value rt_gmtime0(rt_ctx *cx) {
    return rt_gmtime(cx, rt_time(cx));
}

void rt_list_add_gmtime(rt_ctx *cx, rt_value list, rt_value v) {
    struct tm tm;
    date_of(cx, v, "gmtime", 0, &tm);
    date_list(cx, list, &tm);
}

rt_value rt_localtime(rt_ctx *cx, rt_value v) {
    struct tm tm;
    date_of(cx, v, "localtime", 1, &tm);
    return date_string(cx, &tm);
}

rt_value rt_localtime0(rt_ctx *cx) {
    return rt_localtime(cx, rt_time(cx));
}

void rt_list_add_localtime(rt_ctx *cx, rt_value list, rt_value v) {
    struct tm tm;
    date_of(cx, v, "localtime", 1, &tm);
    date_list(cx, list, &tm);
}

// `sleep` (D409): the whole seconds, which under the virtual clock are
// not waited for; the clock is moved on by them. Without it, what perl
// gives: how far the machine's clock moved.
rt_value rt_sleep(rt_ctx *cx, rt_value v) {
    number x = numeric(cx, v);
    double d = x.is_int ? 0.0 : trunc(x.n);
    if (!x.is_int && isnan(d)) rt_fault(cx, "not a number");
    if (x.is_int ? x.i < 0 : d < 0.0) rt_fault(cx, "sleep of a time below zero");
    if (x.is_int ? x.i > INT32_MAX : d > (double)INT32_MAX) rt_fault(cx, "sleep of 2^31 seconds or more");
    int64_t n = x.is_int ? x.i : (int64_t)d;
    if (cx->clock != 0) {
        cx->clock += (uint64_t)n;
        return rt_int(n);
    }
    time_t before = time(NULL);
    unsigned int left = (unsigned int)n;
    while (left > 0) left = sleep(left);
    return rt_int((int64_t)(time(NULL) - before));
}

// `floor` and `ceil` (D410): the C library's, of the argument as a
// double, as perl's are, and always a float to perl: it prints 1e+15
// where an Int prints its digits (T989). A whole result below 10^15, which
// prints the same either way, is an Int, as perl takes it for one (D35);
// a zero with a minus stays what it is.
static rt_value whole_or_num(rt_ctx *cx, double d) {
    if (d == 0.0 && signbit(d)) return rt_num(d);
    if (d == trunc(d) && fabs(d) < 1e15) return rt_int((int64_t)d);
    return num(cx, d);
}

rt_value rt_floor(rt_ctx *cx, rt_value v) {
    return whole_or_num(cx, floor(float_arg(cx, v, "floor")));
}

rt_value rt_ceil(rt_ctx *cx, rt_value v) {
    return whole_or_num(cx, ceil(float_arg(cx, v, "ceil")));
}

// Step 22e's evidence: each fast operator of rtfast.h against the runtime's
// own, over edge values of every kind the fast branch takes (an Int, a
// Bool) and some it must not (a Num, undef). Each case runs twice, fast
// and slow, each in a child of its own, since a fault exits: what the
// child printed (the value's tag and bits) or its fault's words, and its
// exit status, must be the same. Prints the cases that differ, and a count.
//
//     cc -O0 -I runtime -I docs/briefs/step22e -o equiv equiv.c runtime/rt.c -lm
//     ./equiv          (exit 1 if a case differs)
//
// -DBREAK_MOD builds it with the fast `%`'s sign rule taken out, and
// -DBREAK_OVERFLOW with the fast `*`'s overflow test taken out: each must
// fail (the check made to fail on purpose).
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>
#ifdef BREAK_MOD
#define RTF_MOD_SIGN 0
#endif
#ifdef BREAK_OVERFLOW
#define RTF_MUL_CHECKED 0
#endif
#include "rtfast.h"

enum { ADD, ADD_TO, SUB, SUB_FROM, MUL, MOD, LT, GT, LE, GE, EQ, NE, CMP, INC, DEC, NEG, TRUE_, FALSE_, OPS };
static const char *op_name[OPS] = {"+", "+= (add_to)", "-", "-= (sub_from)", "*", "%", "<", ">", "<=", ">=", "==", "!=", "<=>", "++", "--", "unary -", "truth", "falsity"};

static rt_value values[64];
static int nvalues;
// The case a child runs: a test program's own state, not the runtime's.
static int the_op, the_fast;
static rt_value the_a, the_b;

static void show(rt_value v) {
    printf("%llu %llx\n", (unsigned long long)v.tag, (unsigned long long)v.as.bits);
}

static void body(rt_ctx *cx) {
    rt_value a = the_a, b = the_b;
    int f = the_fast;
    switch (the_op) {
    case ADD: show(f ? rt_add_f(cx, a, b) : rt_add(cx, a, b)); break;
    case ADD_TO: show(f ? rt_add_to_f(cx, a, b) : rt_add_to(cx, a, b)); break;
    case SUB: show(f ? rt_sub_f(cx, a, b) : rt_sub(cx, a, b)); break;
    case SUB_FROM: show(f ? rt_sub_from_f(cx, a, b) : rt_sub_from(cx, a, b)); break;
    case MUL: show(f ? rt_mul_f(cx, a, b) : rt_mul(cx, a, b)); break;
    case MOD: show(f ? rt_mod_f(cx, a, b) : rt_mod(cx, a, b)); break;
    case LT: show(f ? rt_num_lt_f(cx, a, b) : rt_num_lt(cx, a, b)); break;
    case GT: show(f ? rt_num_gt_f(cx, a, b) : rt_num_gt(cx, a, b)); break;
    case LE: show(f ? rt_num_le_f(cx, a, b) : rt_num_le(cx, a, b)); break;
    case GE: show(f ? rt_num_ge_f(cx, a, b) : rt_num_ge(cx, a, b)); break;
    case EQ: show(f ? rt_num_eq_f(cx, a, b) : rt_num_eq(cx, a, b)); break;
    case NE: show(f ? rt_num_ne_f(cx, a, b) : rt_num_ne(cx, a, b)); break;
    case CMP: show(f ? rt_num_cmp_f(cx, a, b) : rt_num_cmp(cx, a, b)); break;
    case INC: show(f ? rt_inc_f(cx, a) : rt_inc(cx, a)); break;
    case DEC: show(f ? rt_dec_f(cx, a) : rt_dec(cx, a)); break;
    case NEG: show(f ? rt_neg_f(cx, a) : rt_neg(cx, a)); break;
    case TRUE_: printf("%d\n", f ? rt_is_true_f(cx, a) : rt_is_true(cx, a)); break;
    case FALSE_: printf("%d\n", f ? rt_is_false_f(cx, a) : rt_is_false(cx, a)); break;
    }
    fflush(stdout);
}

// One case in a child: what it wrote, both streams, and how it ended.
static void one(int op, rt_value a, rt_value b, int fast, char *out, size_t size, int *status) {
    int p[2];
    if (pipe(p) != 0) { perror("pipe"); _exit(2); }
    fflush(stdout);
    pid_t pid = fork();
    if (pid == 0) {
        close(p[0]);
        dup2(p[1], 1);
        dup2(p[1], 2);
        the_op = op; the_a = a; the_b = b; the_fast = fast;
        _exit(rt_run(body, "equiv.pl"));
    }
    close(p[1]);
    size_t got = 0;
    ssize_t n;
    while ((n = read(p[0], out + got, size - 1 - got)) > 0) got += (size_t)n;
    out[got] = 0;
    close(p[0]);
    waitpid(pid, status, 0);
}

int main(void) {
    const int64_t ints[] = {0, 1, -1, 2, -2, 3, -3, 7, -7, 1000003, -1000003, INT64_C(2147483648), INT64_C(3037000499), INT64_C(3037000500),
                            -INT64_C(3037000500), INT64_C(9007199254740992), INT64_C(9007199254740993), INT64_C(4611686018427387904),
                            INT64_MAX, INT64_MAX - 1, INT64_MIN, INT64_MIN + 1};
    for (size_t i = 0; i < sizeof ints / sizeof ints[0]; i++) values[nvalues++] = rt_int(ints[i]);
    values[nvalues++] = rt_bool(1);
    values[nvalues++] = rt_bool(0);
    values[nvalues++] = rt_num(1.5);
    values[nvalues++] = rt_num(3.0);
    values[nvalues++] = rt_num(1e16);
    values[nvalues++] = rt_num(-0.0);
    values[nvalues++] = rt_undef();
    long cases = 0, differ = 0;
    char slow[512], fast[512];
    for (int op = 0; op < OPS; op++) {
        int unary = op == INC || op == DEC || op == NEG || op == TRUE_ || op == FALSE_;
        for (int i = 0; i < nvalues; i++) {
            for (int j = 0; j < (unary ? 1 : nvalues); j++) {
                int s1, s2;
                one(op, values[i], values[j], 0, slow, sizeof slow, &s1);
                one(op, values[i], values[j], 1, fast, sizeof fast, &s2);
                cases++;
                if (s1 != s2 || strcmp(slow, fast) != 0) {
                    differ++;
                    if (differ <= 10) printf("DIFFERS %s, values %d and %d: runtime %d [%s], fast %d [%s]\n", op_name[op], i, j, s1, slow, s2, fast);
                }
            }
        }
    }
    printf("%ld cases, %ld differ\n", cases, differ);
    return differ != 0;
}

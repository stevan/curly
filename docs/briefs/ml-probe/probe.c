// The probe's C side: what curly's runtime would do through a foreign
// call. Every ggml call here is made, in the same order, by probe.pl.
// usage: probe THREADS EPOCHS
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "ggml.h"
#include "ggml-cpu.h"

// Inputs from an integer formula, computed as a double and then stored as
// a float, so that perl, which computes the same double, stores the same.
static void fill(struct ggml_tensor *t, long seed) {
    float *d = ggml_get_data_f32(t);
    long n = ggml_nelements(t);
    for (long i = 0; i < n; i++) {
        double x = (double)((i * 7919 + seed * 104729) % 1000) / 1000.0 - 0.5;
        d[i] = (float)x;
    }
}

static void put(struct ggml_tensor *t, const double *v, long n) {
    float *d = ggml_get_data_f32(t);
    for (long i = 0; i < n; i++) d[i] = (float)v[i];
}

static void show_bits(const char *name, struct ggml_tensor *t) {
    const unsigned char *b = (const unsigned char *)ggml_get_data_f32(t);
    long n = ggml_nelements(t) * 4;
    printf("%s ", name);
    for (long i = 0; i < n; i++) printf("%02x", b[i]);
    printf("\n");
}

int main(int argc, char **argv) {
    int threads = argc > 1 ? atoi(argv[1]) : 1;
    int epochs = argc > 2 ? atoi(argv[2]) : 500;
    struct ggml_init_params params = { 64 * 1024 * 1024, NULL, false };

    // Part 1: a matrix multiply, 64 by 32 times 32 by 16.
    struct ggml_context *ctx = ggml_init(params);
    struct ggml_tensor *a = ggml_new_tensor_2d(ctx, GGML_TYPE_F32, 32, 64);
    struct ggml_tensor *b = ggml_new_tensor_2d(ctx, GGML_TYPE_F32, 32, 16);
    fill(a, 1);
    fill(b, 2);
    struct ggml_tensor *c = ggml_mul_mat(ctx, a, b);
    struct ggml_cgraph *g = ggml_new_graph(ctx);
    ggml_build_forward_expand(g, c);
    ggml_graph_compute_with_ctx(ctx, g, threads);
    show_bits("matmul", c);
    ggml_free(ctx);

    // Part 2: XOR, 2 by 4 by 2, a batch of the four cases, cross-entropy,
    // gradients by ggml's autograd and the step by ggml's SGD.
    ctx = ggml_init(params);
    struct ggml_tensor *x  = ggml_new_tensor_2d(ctx, GGML_TYPE_F32, 2, 4);
    struct ggml_tensor *y  = ggml_new_tensor_2d(ctx, GGML_TYPE_F32, 2, 4);
    struct ggml_tensor *w1 = ggml_new_tensor_2d(ctx, GGML_TYPE_F32, 2, 4);
    struct ggml_tensor *b1 = ggml_new_tensor_1d(ctx, GGML_TYPE_F32, 4);
    struct ggml_tensor *w2 = ggml_new_tensor_2d(ctx, GGML_TYPE_F32, 4, 2);
    struct ggml_tensor *b2 = ggml_new_tensor_1d(ctx, GGML_TYPE_F32, 2);
    struct ggml_tensor *sgd = ggml_new_tensor_1d(ctx, GGML_TYPE_F32, 2);
    double xs[] = { 0, 0,  0, 1,  1, 0,  1, 1 };
    double ys[] = { 1, 0,  0, 1,  0, 1,  1, 0 };
    double hp[] = { 0.5, 0 };
    put(x, xs, 8);
    put(y, ys, 8);
    put(sgd, hp, 2);
    fill(w1, 3);
    fill(b1, 4);
    fill(w2, 5);
    fill(b2, 6);
    ggml_set_param(w1);
    ggml_set_param(b1);
    ggml_set_param(w2);
    ggml_set_param(b2);
    struct ggml_tensor *h = ggml_relu(ctx, ggml_add(ctx, ggml_mul_mat(ctx, w1, x), b1));
    struct ggml_tensor *logits = ggml_add(ctx, ggml_mul_mat(ctx, w2, h), b2);
    struct ggml_tensor *loss = ggml_cross_entropy_loss(ctx, logits, y);
    ggml_set_loss(loss);
    g = ggml_new_graph_custom(ctx, 1024, true);
    ggml_build_forward_expand(g, loss);
    ggml_build_backward_expand(ctx, g, NULL);
    struct ggml_tensor *ps[] = { w1, b1, w2, b2 };
    for (int i = 0; i < 4; i++) {
        ggml_build_forward_expand(g, ggml_opt_step_sgd(ctx, ps[i], ggml_graph_get_grad(g, ps[i]), sgd));
    }
    for (int e = 1; e <= epochs; e++) {
        ggml_graph_reset(g);
        ggml_graph_compute_with_ctx(ctx, g, threads);
        if (e % 100 == 0) printf("epoch %d loss %.9g\n", e, (double)ggml_get_data_f32(loss)[0]);
    }
    show_bits("w1", w1);
    show_bits("w2", w2);
    show_bits("logits", logits);
    ggml_free(ctx);
    return 0;
}

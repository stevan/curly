# The probe's perl side: probe.c's ggml calls, in its order, through
# FFI::Platypus. usage: perl probe.pl LIBDIR THREADS EPOCHS
use v5.42;
use FFI::Platypus 2.00;
use FFI::Platypus::Buffer qw(scalar_to_buffer buffer_to_scalar);
use FFI::Platypus::Memory qw(memcpy);

package GgmlInitParams {
    use FFI::Platypus::Record;
    # struct ggml_init_params { size_t mem_size; void *mem_buffer; bool no_alloc; }
    record_layout_1(qw(size_t mem_size opaque mem_buffer uint8 no_alloc));
}

my ($dir, $threads, $epochs) = @ARGV;
$threads //= 1;
$epochs //= 500;

# A shared library is a .dylib on macOS and a .so elsewhere.
my $so = $^O eq 'darwin' ? 'dylib' : 'so';
my $ffi = FFI::Platypus->new(api => 2);
$ffi->lib("$dir/libggml-base.$so", "$dir/libggml-cpu.$so", "$dir/libggml.$so");
$ffi->type('record(GgmlInitParams)' => 'init_params');
$ffi->attach(ggml_init => ['init_params'] => 'opaque');
$ffi->attach(ggml_free => ['opaque'] => 'void');
$ffi->attach(ggml_new_tensor_1d => ['opaque', 'int', 'sint64'] => 'opaque');
$ffi->attach(ggml_new_tensor_2d => ['opaque', 'int', 'sint64', 'sint64'] => 'opaque');
$ffi->attach(ggml_get_data_f32 => ['opaque'] => 'opaque');
$ffi->attach(ggml_nelements => ['opaque'] => 'sint64');
$ffi->attach(ggml_mul_mat => ['opaque', 'opaque', 'opaque'] => 'opaque');
$ffi->attach(ggml_add => ['opaque', 'opaque', 'opaque'] => 'opaque');
$ffi->attach(ggml_relu => ['opaque', 'opaque'] => 'opaque');
$ffi->attach(ggml_cross_entropy_loss => ['opaque', 'opaque', 'opaque'] => 'opaque');
$ffi->attach(ggml_set_param => ['opaque'] => 'void');
$ffi->attach(ggml_set_loss => ['opaque'] => 'void');
$ffi->attach(ggml_new_graph => ['opaque'] => 'opaque');
$ffi->attach(ggml_new_graph_custom => ['opaque', 'size_t', 'bool'] => 'opaque');
$ffi->attach(ggml_build_forward_expand => ['opaque', 'opaque'] => 'void');
$ffi->attach(ggml_build_backward_expand => ['opaque', 'opaque', 'opaque'] => 'void');
$ffi->attach(ggml_graph_get_grad => ['opaque', 'opaque'] => 'opaque');
$ffi->attach(ggml_opt_step_sgd => ['opaque', 'opaque', 'opaque', 'opaque'] => 'opaque');
$ffi->attach(ggml_graph_reset => ['opaque'] => 'void');
$ffi->attach(ggml_graph_compute_with_ctx => ['opaque', 'opaque', 'int'] => 'int');

use constant F32 => 0;

sub put ($t, @values) {
    my $bytes = pack 'f*', @values;
    my ($ptr, $size) = scalar_to_buffer $bytes;
    memcpy(ggml_get_data_f32($t), $ptr, $size);
}

sub fill ($t, $seed) {
    put($t, map { (($_ * 7919 + $seed * 104729) % 1000) / 1000 - 0.5 } 0 .. ggml_nelements($t) - 1);
}

sub floats ($t) { return unpack 'f*', buffer_to_scalar(ggml_get_data_f32($t), 4 * ggml_nelements($t)) }

sub show_bits ($name, $t) {
    say "$name ", unpack 'H*', buffer_to_scalar(ggml_get_data_f32($t), 4 * ggml_nelements($t));
}

my $params = GgmlInitParams->new(mem_size => 64 * 1024 * 1024, mem_buffer => undef, no_alloc => 0);

# Part 1: a matrix multiply, 64 by 32 times 32 by 16.
my $ctx = ggml_init($params);
my $a = ggml_new_tensor_2d($ctx, F32, 32, 64);
my $b = ggml_new_tensor_2d($ctx, F32, 32, 16);
fill($a, 1);
fill($b, 2);
my $c = ggml_mul_mat($ctx, $a, $b);
my $g = ggml_new_graph($ctx);
ggml_build_forward_expand($g, $c);
ggml_graph_compute_with_ctx($ctx, $g, $threads);
show_bits('matmul', $c);
ggml_free($ctx);

# Part 2: XOR, as probe.c.
$ctx = ggml_init($params);
my $x   = ggml_new_tensor_2d($ctx, F32, 2, 4);
my $y   = ggml_new_tensor_2d($ctx, F32, 2, 4);
my $w1  = ggml_new_tensor_2d($ctx, F32, 2, 4);
my $b1  = ggml_new_tensor_1d($ctx, F32, 4);
my $w2  = ggml_new_tensor_2d($ctx, F32, 4, 2);
my $b2  = ggml_new_tensor_1d($ctx, F32, 2);
my $sgd = ggml_new_tensor_1d($ctx, F32, 2);
put($x, 0, 0,  0, 1,  1, 0,  1, 1);
put($y, 1, 0,  0, 1,  0, 1,  1, 0);
put($sgd, 0.5, 0);
fill($w1, 3);
fill($b1, 4);
fill($w2, 5);
fill($b2, 6);
ggml_set_param($_) for $w1, $b1, $w2, $b2;
my $h = ggml_relu($ctx, ggml_add($ctx, ggml_mul_mat($ctx, $w1, $x), $b1));
my $logits = ggml_add($ctx, ggml_mul_mat($ctx, $w2, $h), $b2);
my $loss = ggml_cross_entropy_loss($ctx, $logits, $y);
ggml_set_loss($loss);
$g = ggml_new_graph_custom($ctx, 1024, 1);
ggml_build_forward_expand($g, $loss);
ggml_build_backward_expand($ctx, $g, undef);
for my $p ($w1, $b1, $w2, $b2) {
    ggml_build_forward_expand($g, ggml_opt_step_sgd($ctx, $p, ggml_graph_get_grad($g, $p), $sgd));
}
for my $e (1 .. $epochs) {
    ggml_graph_reset($g);
    ggml_graph_compute_with_ctx($ctx, $g, $threads);
    printf "epoch %d loss %.9g\n", $e, (floats($loss))[0] if $e % 100 == 0;
}
show_bits('w1', $w1);
show_bits('w2', $w2);
show_bits('logits', $logits);
ggml_free($ctx);

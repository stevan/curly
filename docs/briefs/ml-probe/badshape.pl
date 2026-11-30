#!/usr/bin/env perl
use v5.42;
# A product of mismatched shapes, inside eval: ggml fails a GGML_ASSERT and
# calls abort(), so the process ends with status 134 and eval sees nothing.
# usage: perl badshape.pl LIBDIR; echo $?
use FFI::Platypus 2.00;

package GgmlInitParams {
    use FFI::Platypus::Record;
    record_layout_1(qw(size_t mem_size opaque mem_buffer uint8 no_alloc));
}

my $dir = shift @ARGV;
# A shared library is a .dylib on macOS and a .so elsewhere.
my $so = $^O eq 'darwin' ? 'dylib' : 'so';
my $ffi = FFI::Platypus->new(api => 2);
$ffi->lib("$dir/libggml-base.$so", "$dir/libggml-cpu.$so", "$dir/libggml.$so");
$ffi->type('record(GgmlInitParams)' => 'init_params');
$ffi->attach(ggml_init => ['init_params'] => 'opaque');
$ffi->attach(ggml_new_tensor_2d => ['opaque', 'int', 'sint64', 'sint64'] => 'opaque');
$ffi->attach(ggml_mul_mat => ['opaque', 'opaque', 'opaque'] => 'opaque');
my $ctx = ggml_init(GgmlInitParams->new(mem_size => 1 << 20, no_alloc => 0));
my $ok = eval { ggml_mul_mat($ctx, ggml_new_tensor_2d($ctx, 0, 3, 4), ggml_new_tensor_2d($ctx, 0, 5, 4)); 1 };
say $ok ? 'returned' : "died: $@";

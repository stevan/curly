#!/usr/bin/env perl
use v5.42;
# A foreign call from perl against a perl sub call, a million each: the
# overhead of the boundary. usage: perl calls.pl LIBDIR
use FFI::Platypus 2.00;
use Time::HiRes qw(time);
my $ffi = FFI::Platypus->new(api => 2);
my $so = $^O eq 'darwin' ? 'dylib' : 'so';
$ffi->lib("$ARGV[0]/libggml-base.$so");
$ffi->attach(ggml_tensor_overhead => [] => 'size_t');
$ffi->attach(ggml_blck_size => ['int'] => 'sint64');
sub plain ($x) { return $x + 1 }
my $n = 1_000_000;
my $t = time; ggml_blck_size(0) for 1 .. $n; my $ffi_t = time - $t;
$t = time; plain(0) for 1 .. $n; my $sub_t = time - $t;
printf "perl: %.0f ns per FFI call with one int argument, %.0f ns per call of a perl sub\n", 1e9 * $ffi_t / $n, 1e9 * $sub_t / $n;

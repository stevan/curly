#!/bin/sh
# The ML probe (docs/briefs/ml-probe/README.md), from nothing: FFI::Platypus
# for $CURLY_PERL into WORK/perl5, ggml at a pinned commit built for the CPU
# into WORK/ggml, then probe.c and probe.pl run and compared, at 1 and 4
# threads. Nothing outside WORK is changed; the oracle perl's own library is
# left alone. Needs curl, git, cmake, a C compiler as cc and libffi (on
# Linux its headers too). Run on Linux; written for macOS too, not run there.
# usage: docs/briefs/ml-probe/run.sh WORK
set -eu
WORK=$(mkdir -p "$1" && cd "$1" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
PERL=${CURLY_PERL:-perl}
GGML=bb877c0c51f38c52ee2d5e41d58e3d0c20f3fed4   # ggml 1.1.1, 2026-11-26
case $(uname) in Darwin) SO=dylib ;; *) SO=so ;; esac

if ! PERL5LIB="$WORK/perl5/lib/perl5" "$PERL" -MFFI::Platypus -e 1 2>/dev/null; then
    mkdir -p "$WORK/dl" && cd "$WORK/dl"
    # cpanmin.us is refused by the cloud machine's proxy; cpan.org is not.
    curl -fsSLO https://www.cpan.org/authors/id/M/MI/MIYAGAWA/App-cpanminus-1.7048.tar.gz
    tar xzf App-cpanminus-1.7048.tar.gz
    "$PERL" App-cpanminus-1.7048/bin/cpanm --mirror https://www.cpan.org --mirror-only -l "$WORK/perl5" FFI::Platypus
fi
if [ ! -f "$WORK/ggml/build/src/libggml.$SO" ]; then
    rm -rf "$WORK/ggml" && mkdir -p "$WORK/ggml" && cd "$WORK/ggml"
    git init -q && git fetch -q --depth 1 https://github.com/ggml-org/ggml "$GGML" && git checkout -q FETCH_HEAD
    # The CPU backend alone: on macOS ggml would also build Metal and use
    # Accelerate's BLAS, which this probe does not test.
    cmake -S . -B build -DBUILD_SHARED_LIBS=ON -DGGML_BUILD_TESTS=OFF -DGGML_BUILD_EXAMPLES=OFF \
        -DGGML_METAL=OFF -DGGML_BLAS=OFF -DCMAKE_BUILD_TYPE=Release >/dev/null
    cmake --build build -j4 >/dev/null
fi
LIB="$WORK/ggml/build/src"
cc -O1 -I"$WORK/ggml/include" -o "$WORK/probe" "$HERE/probe.c" -L"$LIB" -lggml -lggml-base -lggml-cpu -Wl,-rpath,"$LIB"
for t in 1 4; do
    "$WORK/probe" $t 500 > "$WORK/c-$t.out"
    PERL5LIB="$WORK/perl5/lib/perl5" "$PERL" "$HERE/probe.pl" "$LIB" $t 500 > "$WORK/perl-$t.out"
    if cmp -s "$WORK/c-$t.out" "$WORK/perl-$t.out"; then echo "$t thread(s): perl and C byte-identical"; else echo "$t thread(s): DIFFER"; exit 1; fi
done
PERL5LIB="$WORK/perl5/lib/perl5" "$PERL" "$HERE/calls.pl" "$LIB"

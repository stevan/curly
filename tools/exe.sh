#!/bin/sh
# make exe SRC="a.pl b.pl" [NAME=n]: each program compiled to
# build/exe/NAME, and a relative symlink NAME in the working directory.
# make exe-clean (this script with -clean): removes build/exe and our links.
# POSIX sh only. Paths may not contain blanks (SRC is split at them).
set -u
exe=build/exe

if [ "${1:-}" = "-clean" ]; then
    if [ -f "$exe/links" ]; then
        while read -r n; do
            if [ -L "$n" ] && [ "$(readlink "$n")" = "$exe/$n" ]; then rm -f "$n"; echo "removed $n"; fi
        done < "$exe/links"
    fi
    rm -rf "$exe"
    exit 0
fi

srcs=$1
name=$2
set -f
# shellcheck disable=SC2086
set -- $srcs
set +f
if [ $# -eq 0 ]; then
    echo "usage: make exe SRC=file.pl [NAME=name]   (several files: SRC=\"a.pl b.pl\", no NAME)" >&2
    exit 2
fi
if [ -n "$name" ] && [ $# -gt 1 ]; then
    echo "make exe: NAME names one executable, and SRC has $# files" >&2
    exit 2
fi

# Check every name before building anything.
seen=" "
for src in "$@"; do
    case $src in
        *.pl) ;;
        *) echo "make exe: $src is not a .pl file" >&2; exit 2 ;;
    esac
    [ -f "$src" ] || { echo "make exe: no such file: $src" >&2; exit 2; }
    if [ -n "$name" ]; then n=$name; else n=$(basename "$src" .pl); fi
    case $n in
        ''|-*|*[!A-Za-z0-9._-]*) echo "make exe: '$n' is not a usable name (letters, digits, . _ - only, not first -)" >&2; exit 2 ;;
    esac
    case $seen in *" $n "*) echo "make exe: two programs would both be called $n" >&2; exit 2 ;; esac
    seen="$seen$n "
    if [ -e "$n" ] || [ -L "$n" ]; then
        if [ ! -L "$n" ] || [ "$(readlink "$n")" != "$exe/$n" ]; then
            echo "make exe: ./$n exists and is not a link made by make exe; not touching it" >&2
            exit 2
        fi
    fi
done

mkdir -p "$exe"
# One runtime for every program, rebuilt when anything under runtime/ is newer.
rt=$PWD/$exe/rt.o
if [ -f "$rt" ] && [ -n "$(find runtime -type f -newer "$rt" | head -n 1)" ]; then rm -f "$rt"; fi
export CURLY_RT_OBJ=$rt

for src in "$@"; do
    if [ -n "$name" ]; then n=$name; else n=$(basename "$src" .pl); fi
    out=$exe/$n
    # Up to date when nothing it is made of is newer than it.
    if [ -x "$out" ] && [ -z "$(find "$src" bin/curlyc.ts compiler/src runtime -type f -newer "$out" | head -n 1)" ]; then
        echo "$out is up to date"
    else
        echo "curlyc $src -> $out"
        if ! node bin/curlyc.ts -o "$out" "$src"; then
            rm -f "$out"
            [ -L "$n" ] && [ "$(readlink "$n")" = "$out" ] && rm -f "$n"
            echo "make exe: $src was not built" >&2
            exit 1
        fi
    fi
    ln -sf "$out" "$n"
    grep -qx "$n" "$exe/links" 2>/dev/null || echo "$n" >> "$exe/links"
    echo "./$n -> $out"
done

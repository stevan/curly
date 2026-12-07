#!/bin/bash
# What step 26 starts from, counted in the C each annotated port compiles to. Every typed place is a call of
# rt_type_test(..., proven): proven=1 is skipped by the runtime unless CURLY_TYPE_CHECK_ALL is set (the call
# stays), proven=0 is a test made as the program runs. A sub's `returns` is rt_type_returned, which has no
# proven flag: made on every call. These are call SITES in the C, not how often each runs.
# Needs the workspaces setup.sh builds, each port already compiled (./check.sh NAME makes build/NAME.c).
# Usage: S26_WORK=/some/dir ./proven.sh
work="${S26_WORK:-/tmp/step26-work}"
printf '%-16s %10s %10s %10s %12s\n' port 'type_test' 'proven' 'tested' 'returned'
tt=0; tp=0; tr=0
for p in "util_functional grey-util" "util_functional grey-functional" "vector grey-vector" "stream grey-stream" "executor grey-executor"; do
  set -- $p; c="$work/$1/build/$2.c"
  [ -f "$c" ] || { echo "$2: no $c; run (cd $work/$1 && ./check.sh $2) first" >&2; exit 2; }
  t=$(grep -c 'rt_type_test(' "$c"); pr=$(grep 'rt_type_test(' "$c" | grep -c ', 1);'); r=$(grep -c 'rt_type_returned(' "$c")
  printf '%-16s %10d %10d %10d %12d\n' "$2" "$t" "$pr" "$((t-pr))" "$r"
  tt=$((tt+t)); tp=$((tp+pr)); tr=$((tr+r))
done
printf '%-16s %10d %10d %10d %12d\n' total "$tt" "$tp" "$((tt-tp))" "$tr"

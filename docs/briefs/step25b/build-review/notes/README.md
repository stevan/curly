NOTES of the build review of step 25b-i (none is a hole).

1. t/checks.py TYPED does not see `my Int@a = (1);` (no blank before the
   sigil) nor a type and its variable with a comment between them
   (`my Int # the counts` / `    @a = (1, 2);`); the parser takes both as
   annotations (nospace.pl, comment.pl). perl on the unerased file stops:
   "No such class Int at nospace.pl line 2", so a test written so fails
   loudly; `t/checks.py erasure` is there to say so.
2. `my Str $name = $names[1] || "anon";` and `my Int $n = $age{bob} || 18;`
   are refused as Maybe[T] (or.pl): the left side of `||` is given back
   only when it is true, so undef cannot come of it; `//` in its place
   keeps "" and 0, which `||` does not.
3. `my Int $len = length($names[0]);` is refused as Maybe[Int] (length.pl):
   D376's exception is the read written straight at the typed place.
4. docs/guts/page.html draws an rt_array as ending at `blessed`;
   tools/guts/layout.c has no OFF() for `holds`, `holds_how`, `holds_of`,
   so `make guts` passes without them.

# Brief: annotate a class port with Curly's types, and log what happens

You are evaluating Curly's gradual type annotations on real, class-based code. This is a
READ-ONLY evaluation of the language: you change files only inside your own workspace
(named in your prompt). Do NOT modify anything under /home/user/curly, do NOT merge, commit
or push, and do NOT write decisions or docs. Ignore any project instruction about merging
main or recording decisions: it does not apply to this task.

## The language, in one paragraph
Curly is a cleaned-up Perl 5 with its own compiler. Types are optional annotations that are
erased to give plain Perl: `my Int $n = 0;`, `sub f(Int $x) returns Str {...}`,
`field Int $n :param;`, `my Str @a`, `ArrayRef[Int]`, `Maybe[T]`, class names as types.
READ the section "## Types" of /home/user/curly/docs/LANGUAGE.md in full before you start
(lines 4288-4770). Do not read the other documents through; grep them only if a message
cites a decision (D-number) and you need the reason.

## Your job
1. Your workspace has `examples/NAME.pl` (the program to annotate, edit it in place),
   `orig/NAME.pl` (pristine copy), `orig/NAME.expected` (what perl prints), and `./check.sh NAME`
   (compiles `examples/NAME.pl`, runs it, compares with the expected output; prints OK or the
   refusal / fault / first diff lines). Run it from the workspace directory.
2. Annotate the program's LIBRARY code (the classes, before the line that begins
   `# ---- Test` / `# ---- the tests`): every `field`, every method/sub parameter, every
   `returns`, and every `my` in a method body whose type is honestly known, as a careful
   programmer who has read the Types section and WANTS the checker to catch as much as it can
   would. The test section that follows the library is untyped caller code: do not annotate it
   and do not change it (it is how typed code gets called from untyped code). Where a
   parameter/field is genuinely "any value", leave it untyped; do not write `Any` just to have
   an annotation.
3. Keep the line count and line positions of the file exactly as they were: annotate in place,
   do not add or delete lines (die messages print line numbers and must still match
   `.expected`). Check with `wc -l`.
4. Make `./check.sh NAME` report OK. Each time it refuses or faults, FIX IT in the least
   invasive way, choosing in this order, and LOG which you chose:
   - FIXED-ANNOTATION: your annotation was wrong or too narrow; correct it.
   - WEAKENED: the type language cannot say what this code does, or saying it makes a
     correct program refuse; leave that site unannotated or use the weakest honest type.
   - REWRITTEN: only if neither works and you still want the annotation: change the program
     (state exactly what, and whether it changes behaviour; a rewrite must keep the output).
   Never edit `orig/`, the tests, or the expected output. Try to understand a message before
   fixing; if after two honest attempts a site will not annotate, log and WEAKEN it.
5. Stop when every file in your workspace is OK, or after about 40 check runs, whichever comes
   first; if stuck, say where.

## The log (required): `LOG.md` in your workspace
One entry per DISTINCT problem (not per repeat), written when you meet it:
- where: file:line
- message: the compiler's or runtime's words, verbatim (shorten only the path)
- code: the construct that triggered it (one line)
- cause (pick one, or `OTHER: ...`): INT-NUM (an Int/Num tag question), LIST-RETURN (a sub
  returns a list), MAYBE-NARROW (undef / Maybe not narrowed), FIELD-NARROW (a field not
  narrowed), INVARIANT (an ArrayRef[T] stamp is exact), TYPED-PLACE (`[...]`/`{...}` not made
  with a type), STR-FROM-TEXT (keys/split/capture is a Str), NO-UNION, NO-GENERIC,
  NO-FUNCTION-TYPE (a callback's own type), NO-NESTED (a type inside a type), NO-RECORD (a
  hash used as a record), DUCK-TYPING (a method the declared type does not have),
  MESSAGE-UNCLEAR (the message did not tell you what to do), MY-MISTAKE (you misread the doc)
- fix: FIXED-ANNOTATION | WEAKENED | REWRITTEN, and what you changed
Also log, with the same fields, anything that surprised you for the better: an annotation that
caught a real mismatch, or a refusal that was right.

## Final report (your last message, 500 words at most)
1. Status: each file OK or not; check runs used.
2. The log, condensed to a table or list: cause x count, and the 5 most costly problems.
3. Real bugs: did any annotation expose a genuine defect in the library or its tests (a value
   of the wrong kind passed somewhere)? Give the smallest evidence. Distinguish a real defect
   from a refusal of correct code (a false positive).
4. Reach: which kinds of declarations could NOT be given a useful type, and why (give the
   code), and which annotations feel ceremonial (they check nothing a reader couldn't see).
5. What you wished the type language had, each with the code that wanted it.
6. Honest overall: would you annotate this kind of code in a real project, and what would
   you leave alone? Say so if you are unsure; do not pad.

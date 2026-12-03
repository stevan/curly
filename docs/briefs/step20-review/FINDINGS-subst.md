# Step 20's proposal, reviewed: `s///`

This is the adversarial review of `s///` in step 20's proposal (`PLAN.md`, "20, the proposal (2026-12-03)"), by a reader who did not write it. It covers the replacement and `$1`/`$&` in it (Q2), `/e` (Q3), the place (Q4), the value and D76 (Q5), `/g`, `/r`, the delimiters and lexing, and `$_` (Q10). `split` and `tr` are in `FINDINGS-split-tr.md`. T891 to T909 and `briefs/claims20.py` were already known and are not reported again.

(The reviewer could not write this file itself; the proposer saved it from the reviewer's report, unchanged, and reran every finding's program under perl 5.42.0 before doing so.)

Every program is in a directory `ss-NAME/` beside this file. Every output below is perl 5.42.0's, run as the oracle runs it:

    env -i PATH=/usr/bin:/bin PERL_HASH_SEED=1 /opt/perl-5.42/bin/perl FILE

"The build" means a build of exactly the proposal's words, as far as they go. Where they stop, "the obvious build" is the one that the proposal's own picture and the compiler as it stands lead to. The picture: the generated loop, "stores the new string in the place", "a double-quoted string by the rules a string has". Step 20 is not built, so what such a build prints is reasoned, not run. Where the rule it leans on already exists (11a's string lexer, D76, the "only has a value" check, D131), that rule was compiled and run.

## The findings, most severe first

| # | Kind | Program | perl 5.42 | What the rules imply | Way out |
|---|---|---|---|---|---|
| 1 | WRONG; and Q2 misstates perl | `ss-closure/closure.pl`: `s{(.)}{push(@f, sub { $1 }) ? "x" : "y"}ge` on `"ab"`, then `map { $_->() } @f`; then `s{(q)}{$f[0]->()}e` | `xx`, `b,b`, `q` | Accepted: one expression, no `;`, no `my`, no match, the place unchanged. A sub made in the replacement reads `$1` when it is *called*, from whatever match is current then. A build that gives it "the match it is on" prints `a,b`. One that keeps the s///'s own last match prints `b,b`, then `b` where perl says `q`. Q2's "`$1` outliving its block ... cannot be seen from inside one" is false: a sub carries it out | Refuse `$1` to `$9` and `$&` inside a `sub { }` in a replacement (or `sub { }` in an `/e` at all), as D17 refused a closure over `$_` until step 14 said what it meant |
| 2 | WRONG by the words; the proposal misstates perl | `ss-r-copy/copy.pl`: `my $r = $z =~ s/z/y/r` with `$z = 1/3`, then `$r * 3`; the same on `0.1 + 0.2`, then `== 0.3`; and `s/0/0/r`, which matches | `1`; `not`; `same` | "Under `/r` the new string, made whether or not anything matched". With no match perl gives a copy of the value, a Num still. The compiler's own arithmetic on the string gives `0.999999999999999` and `same` (both checked by compiling). Seen first by the reader of split and tr (`st-aside-subst-r`) | Agree: under `/r` with no match the value is the left side's value as it is; with a match, the new string |
| 3 | WRONG (the build the proposal describes) | `ss-place-once/index.pl`: `$a[$i] =~ s/x/$i++/e` with `$i` 0; `$h{$k} =~ s/x/($k = "b")/e`. `ss-place-once/twice.pl`: `$a[at()] =~ s/x/y/`, no `/e`, where `at` counts its calls | `0 x 1`; `b x b`; `x y x 1` | Accepted: `$i` and `$k` are neither the place nor what it names (D76's `named` gives `@a` and `%h`), and `twice.pl` has no code in its replacement at all. "At the end the generated code stores the new string in the place": if the place is worked out again there, the store goes to `$a[1]` and `$h{b}` (`x 0 1`, `x b b`), and `at` runs twice (`x y x 2`) | Say it: the place's indexes and keys, and the calls in them, are worked out once, before the first match, as `OP=` works out I first (D80); the store at the end goes to that element |
| 4 | WRONG ("the rules a string has") | `ss-bracket-backslash/element.pl`: `s{a}{$h\{k\}}` with `%h = (k => "V")`, `$h = "S"`; `s[a][$x\[0\]]` | `V`; `E` | This is T278 in a replacement. perl removes the backslash before a bracket of the replacement's own delimiters first, then interpolates, so `$h\{k\}` is `$h{k}`. By 11a's rules for a string, `$h\{` is the scalar and a brace: `S{k}`, `S[0]` | D131's rule, as `qq` has it: a backslash before a bracket of the replacement's own delimiter is refused (`s(a)($h\{k\})` stays `S{k}` to perl, `other.pl`) |
| 5 | WRONG (the obvious build) | `ss-e-delimiter/delimiter.pl`: `s/x/'\/'/e`; `s/x/q(\/)/e`; `s{x}{'\}'}e`; `s{x}{'\{'}e` | `a/b`, `a/b`, `a}b`, `a{b`; and `s/x/'a\\b'/e` gives `aa\bb` | The proposal says nothing of a backslash before the delimiter in an `/e`. The lexer keeps it in a pattern's body (`pattern()` skips `\x` pairs and keeps them). Handed to the parser as written, `'\/'` is the two characters `\/`: `a\/b`, `a\}b` | Say perl's rule: in the replacement's text a backslash before the delimiter (either bracket, for brackets) is removed before the code is read; every other backslash stays |
| 6 | WRONG (the obvious build); perl warns | `ss-group-subscript/subscript.pl`: `s/(a)/[$1[0]]/`, `[$1{k}]`, `[$&[0]]`, `[$&{k}]` | `Use of uninitialized value $1[0] in concatenation (.) or string at ... line 6.` (and `$1{"k"}`, `$&[0]`, `$&{"k"}`), then `[]b` four times | A build that takes `$1` and `$&` for the groups and what follows for text prints `[a[0]]b`. The project met this trap for `$!` (T689, D273), and the proposal does not carry it over. `$1->[0]` dies under strict refs (`arrow.pl`), so a fault would do there | Refuse `[`, `{`, `->[` and `->{` hard after `$1` to `$9` and `$&`, with `\[` as the way to write the text. After `${1}`, and after `::`, `->x` or a word following `$1`, perl reads text (`braced.pl`: `[a[0]]b`, `[a::x]b`, `[a->x]b`, `[ax]b`, `Bar::Foo`). 11a's refusal of `::` would refuse `s/(\w+)::(\w+)/$2::$1/`, with a message that is wrong for a digit |
| 7 | WRONG (the obvious build) | `ss-dollar-zero/zero.pl`: `s/(a)/[$0]/`, `s/(a)/[${0}]/` | `[ss-dollar-zero/zero.pl]b` twice: the program's name | The rules list `$1` to `$9` and refuse "a group past the pattern's". 0 is not past them, and group 0 is the whole match to the matcher. The lexer today files `$0` with the variables a match sets (`lexer.ts:482`). A build that reads `$N` as group N prints `[a]b`. `$01` does not compile in perl (`zero-one.pl`: `Numeric variables with more than one digit may not start with '0'`) | Refuse `$0`, `${0}` and a number with a leading 0 in a replacement, by name |
| 8 | WRONG by the words; perl warns | `ss-backslash-digit/digit.pl`: `s/(a)(b)/[\2\1]/` | `\2 better written as $2 at ... line 5.`, `\1 better written as $1 at ... line 5.`, `[ba]` | The rules refuse `\1` and read the rest by a string's rules, where `"\2"` is the character 2 (the compiler prints `a\002b` for `"a\2b"` today) | Refuse `\1` to `\9` with no digit after, as perl reads them. `\10`, `\12` and `\0` are octal there as in a string, in silence (`octal.pl`: 8, newline, NUL), and agree |
| 9 | WRONG (the obvious build) | `ss-group-readonly/assign.pl`: `s/(a)/$1 = "x"/e`; `step.pl`: `$1 .= "x"` | `Modification of a read-only value attempted at ... line 7.`, exit 255 | The rules forbid changing the place, and `$1` is no variable of the program. A build that holds a group in a temporary the code can store into prints `xb` | `$1` to `$9` and `$&` are read-only: every position that changes one (D17's list: assignment, `++`, `.=`, ...) is refused |
| 10 | perl dies; the rules say nothing | `ss-not-match/not-r.pl`: `$s !~ s/a/X/r`; `not-tr-r.pl`: `$s !~ tr/a/X/r` | `Using !~ with s///r doesn't make sense at ... line 4, near "s/a/X/r)"`, exit 255; the same for `tr///r` | `!~` is in the language (step 19). Read as `!($s =~ ...)`, the build prints `[] abc`. Without `/r` perl makes the substitution and negates the count (`not.pl`: `[] Xbc`, `[1] Xbc`) | Refuse `!~` with `s///` and `tr` (simplest), or agree without `/r` and refuse with it |
| 11 | perl warns; the rules say nothing | `ss-void-r/void.pl`: `$s =~ s/a/X/r;`, `... if length $s;`, in a `for` body; `topic.pl`: `for ("abc") { s/a/X/r; say }` | `Useless use of non-destructive substitution (s///r) in void context at ... line 7.` (and 8, 9), then `abc` | The checker's "only has a value" refusal works from a list of what does something (`checker.ts` `does`). An `s///` node put on that list whole lets `s///r;` through, and Q10 points `$_`'s users at `/r`. `tr///r` is the split/tr review's F14 | `s///r` and `tr///r` whose value nothing takes are refused, as any value is; `s///` without `/r` is a change |
| 12 | perl dies; a build may accept | `ss-e-brackets/brackets.pl`: `s{x}{ "}" }e`; `brackets2.pl`: `s{x}{"a{"}e`; `brackets3.pl`: a `}` in a `#` comment in the replacement | `Can't find string terminator '"' anywhere before EOF at ... line 6.`; `Substitution replacement not terminated at ... line 4.`; `Unmatched right curly bracket at ... line 6, at end of line` | perl finds the end of a bracketed replacement by counting brackets in the raw text, without seeing quotes or comments, and only then reads the code. A build that reads an `/e` as code to find its end takes `"}"` for a string and prints `a}b` | Say it: the replacement's text is found as perl finds it, with brackets counted in the raw text (the lexer's `closing()` does this for a pattern), and then read |
| 13 | WRONG (a build that skips comments) | `ss-comment-delimiter/hash.pl`: `$x =~ s{a}#X#;` then a line `{ say "hi" };` | `hi`, `Xbc` | A `#` hard after the pattern's bracket is the replacement's delimiter to perl. The proposal allows "blanks and newlines" between the parts, but the lexer's `past(k, true)`, used for `=>`, skips comments too. With it the build takes `{ say "hi" }` for the replacement and prints ` say "hi" bc`. After a blank, `#` is a comment to perl (`blank.pl`: `bbc`) | Allow blanks and newlines only between the parts, as written, and refuse a `#` there by name rather than skipping it |
| 14 | the compiler misstates perl (aside) | `ss-one-while/commify.pl`: `1 while $n =~ s/^(\d+)(\d{3})/$1,$2/;` | `1,234,567`, in silence | The commify idiom is refused today with "this statement only has a value ... perl warns that it is useless". perl does not warn of the constants 0 and 1 in void context (`2 while ...` does warn). The compiler says the same of `"x" =~ /x/;` alone, of which perl is also silent | Keep the refusal if wanted, with a true message; or take `1 while COND;` |

### Notes on the kinds

- Findings 1, 3, 5, 6, 7 and 9 are accepted by the proposal's words and differ from perl under the build its own picture describes, or under every natural build (1).
- Findings 2, 4 and 8 differ under the words as written: "the new string, made whether or not anything matched", "the rules a string has" and "`\1` ... refused", each read literally.
- Finding 13 differs only if the build skips comments, and the lexer has a helper that does.
- Findings 10, 11 and 12 print nothing wrong. perl dies or warns where the build would run silently, which the project refuses.
- Q2 argues that `$1` in a replacement "is sound because a replacement runs once a match and perl's `$1` there is always that match's". That holds for everything but a sub made inside the replacement (finding 1). The mechanical run below found nothing else against it.
- The proposal's table says `;` in an `/e` gives "several statements, with a warning". perl warns only of a statement before the last that does nothing (`20-e-statements`, `$1;$2`); `s/(a)/f(); "x"/e` gives `xb` in silence. Refusing `;` stands, but the reason given is half true.

## The mechanical run

`ss-model/subst_model.py` is a model of `s///` built on the list `/g`'s matches. It uses `t/models/rematch.py`'s own matcher and nothing of the compiler's, and is held to perl. Each pattern and subject is run five ways:

- as `s///ge`, with a replacement that shows `$&` and every group (`u` for undef) and the value (`F` for false);
- as `s///e`, once;
- as `s///ger`: the new string, with the source unchanged;
- as an interpolated `s/PAT/<$&|$1|$2>/g`, where every group took part;
- and, in perl alone, as a `while (m//g)` loop's offsets against the offsets the `s///g`'s code saw.

    python3 docs/briefs/step20-review/ss-model/subst_model.py 4000 SEED   # SEED 1 to 5

The run used 20,000 patterns: half from step 19's subset by construction, half with several groups side by side and in alternatives. Each had four subjects, and flags any of `i m s x`. Result: **382,468 lines, 0 differences**.

Coverage of the subjects: 43,168 had a match, 28,399 had two or more, 17,501 an empty match, 17,532 a group that took no part, and 10,147 a match with two groups set.

The check was made to fail first. Each of three breaks turned it red, at 1000 patterns:

- split's rule for empty matches in place of `/g`'s: 1128 differences;
- the groups of the match before: 1214;
- 0 for none instead of false: 3626.

So over the subset these hold: T897's "the matches a list `/g` finds", Q2's "the groups of the match being replaced", undef for a group that took no part, and the value. `runtime/regex.c`'s `rt_match_list` steps as the model does (`notempty` after an empty match only).

## Tried, and nothing found

Each was run under perl, and compiled where the rule it leans on exists.

- **`$&` and groups under `/g` over empty matches, nested groups, alternatives, anchors under `/m`, `\b` past ASCII, lazy counts, `/x`**: the model, above.
- **Interpolation read order**: `"$s" . ($s =~ s/a/b/)` is `a1` to perl, as "a string ... made where it stands" says. `"x$s-" . ...`, `("$s", ...)` and `"[$s]" . (...) . "[$s]"` (`[a]1[b]`) agree. D76's refusals of `say $x, ($x =~ s///)` and of a row of dots stand. An operand and a call's argument read late agree with perl: the compiler prints `14` for `$x + ($x = 7)` and `7 7` for `f($x, $x = 7)`, as perl does.
- **The store at the end against perl's own**: a replacement that assigns the place, by name or through a reference, agrees with a store at the end. `s/a/($s = "q") . $s/e` is `qqaa`, and `s/a/($$r = "z") . "y"/ge` is `zyzyzy`. So D76's refusal there only refuses more than it must.
- **A replacement that is never worked out**: when nothing matched, perl neither warns of an undef nor vivifies `$h{x}{y}` in a replacement, under `/g`, `/r` or `/e`. A build that works the replacement out per match agrees. Also, `s///` without `/r` that finds nothing leaves a number as it was, as "only if something was replaced" says.
- **Places**:
  - `||=`, `//=`, `&&=`, `.=`, `+=`, `x=` and `**=` in brackets all change the variable in perl.
  - `(++$x)` and `($x++)` do not compile.
  - `(($p, $q) = @l) =~ s///` changes nothing, in silence; D78 refuses a list assignment as a value.
  - `($c ? $x : $y)` changes the one chosen; it is not a place under Q4.
  - `$h{a}{b}` with `$h{a}` missing, `$$r` with `$r` undef, `$a[-5]` and `$a[9] =~ s///r`: perl vivifies or dies, with an undef warning, and every path here faults on undef.
  - `%ENV`'s elements fault, being read-only.
  - A reference to a constant as the place is refused by D110.
- **Values**: in a list, from `return`, under `?:`, `!(...)` and `push`, `s///` is one value, as in T896. `@a =~ s///r`, `%h =~ s///r` and `!$s =~ s///r` warn in perl, and step 19's refusals of the same left sides of `=~` (T547) cover them if `s///` shares them.
- **`/e`'s value where one is wanted**: `@a`, `map`, `grep` and `keys` are counts, `(1, 2)[1]` is the element, and `sort` and `reverse` are refused, as the compiler has them now. Numbers become strings as `.` makes them. `$1` of `007` and ` 12 ` adds as perl does.
- **`next`, `last` and `return` in an `/e`**: perl warns `Exiting substitution via next` (`ss-e-next/`). The compiler already refuses `next` and `return` as a value ("next is a statement, not a value"). This is a test for the step, not a finding.
- **A `die` in an `/e` over several lines**: perl names the line the replacement's code begins on, not the `die`'s line (a string with a newline before `die` gives the earlier line). The existing refusal of a `die` in a statement over more than one line covers it, if the `s///` counts as one statement there.
- **What 11a already refuses**:
  - `$` at the end (perl: `Final $ should be \$ or $name`);
  - `$]` (perl takes `[x$]` as `[x5.042000`);
  - `$)`, `$(`, `$;`, `$,` and `$$`;
  - `@-` and `@+` (perl interpolates `@-` in a replacement: `[0 0]b`);
  - `${ 1 }`, `@{[ ]}` and `\g1`.
- **Escapes**: `\x{263a}`, `\N{U+263A}`, `\/`, `\}`, `\\`, `\$`, `\@`, `\0`, `\10` and `\12` mean in a replacement what they mean in a string.
- **What ends `$1`**: in `$1x`, `$1_x` (`[a_x]b`), `$1::x`, `$1->x`, `$&x` and `$&::x`, perl reads `$1` or `$&` and then text.
- **Flags**: `ege` is `/ee` to perl (`ab`, against `/eg`'s `$1b`). `gg` and `rr` count as one flag. `gand` is read as flags and refused. Step 19 refuses a flag given twice ("/g given twice"), which covers `ege` if `s///` shares that rule.
- **Lexing**: `$h{s}`, `$h{ s }`, `$h{ y }`, `s => 1`, `y => 2` and `->y` are words both today and to perl. `s {a}{b}`, `s /a/b/` and `s {a} {b}` are taken by perl and refused today. A comment between the parts after a blank is a comment to perl (`blank.pl`).
- **Side effects in a `sort` block**: the compiler calls the comparator as often as perl does (21 times for nine numbers), so an `s///` there would agree.

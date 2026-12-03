# Step 20's proposal: `split` and `tr`, the adversarial review

2026-12-03, by a reader who did not write the proposal (`PLAN.md`, "20, the proposal (2026-12-03)"). Scope: `split` (20b) and `tr`/`y` (20a); `s///` is another reviewer's, though one thing about it seen in passing is at the end. Every output below is perl 5.42.0's, run as the oracle runs it (`env -i PATH=/usr/bin:/bin PERL_HASH_SEED=1 /opt/perl-5.42/bin/perl FILE`), and each program is in its own `st-NAME/` beside this file with perl's output in `perl.out` there. Step 20 is not built, so what "a build" does is read off the proposal's words; where the words can be read two ways, both are given. Not re-reported: T891 to T909. Where perl's source decides a question, the file and function are named (perl 5.42.0's source, `/tmp/perl-5.42.0` on this machine).

(The reviewer could not write this file itself; the proposer saved it from the reviewer's report, unchanged, and reran every finding's program under perl 5.42.0 before doing so.)

## The findings, most severe first

| | Kind | Program | perl 5.42 | The proposal's rules | Way out |
|---|---|---|---|---|---|
| F1 | WRONG (perl answers two ways) | `st-tr-wide/`: `my $s = "caf\xe9!"; $s =~ tr/\x{2022}\x{e9}/\x{100}/;` and `my $u = "ab"; $u =~ tr/ab/x\x{100}/s;` | `caf` U+0100 U+0080 (the `!` is gone); `$u` is U+0100 alone, length 1. The same strings after `utf8::upgrade`: `caf` U+0100 `!`, and `x` U+0100 | `caf` U+0100 `!`; `x` U+0100, length 2: one string, where perl has two (D24) | Refuse a `tr` without `/c` whose table makes a character below U+0100 one past U+00FF |
| F2 | WRONG, either way it is built | `st-tr-numeric-place/`: `my $x = 1/3; $x =~ tr/z/y/; say $x * 3;` and `my $y = 1/3; $y =~ tr/0-9/0-9/; say $y * 3;` | `0.999999999999999` and `1` | Store only when a character changed (as `s///`'s store): `1` and `1`. Store always: `0.999999999999999` twice | Agree: a `tr` that is not perl's identical one stores the string it made, changed or not; refuse a non-empty replacement that maps every character to itself (`tr/0-9/0-9/`: write `tr/0-9//`) |
| F3 | WRONG (perl's scalar count disagrees with its list) | `st-split-count-unset/`: `my $n = split /(\d)?\d/, "x1"; my @f = split /(\d)?\d/, "x1"; say "$n ", scalar(@f);` and `say "true" if split /(a)?./, "a";` | `2 1`; `true` | "how many fields, perl's answer": a build counts the list it makes, `1 1` and nothing | Refuse `split` where one value is wanted when its pattern has a capturing group under a quantifier that allows none (or any capturing group) |
| F4 | WRONG as the words read | `st-tr-cd-one/`: `my $s = "a1!b"; $s =~ tr/a-z/_/cd; say $s;` | `ab` (only U+0000, the complement's first, becomes `_`; the rest are deleted) | Q8 takes one character under `/c` and rejects perl's table by places: every character not in SEARCH becomes `_`, `a__b` | Refuse `/c` with `/d` and a non-empty replacement |
| F5 | WRONG as the words read | `st-split-strip-capture/`: `split /,(a*)/, "x,"` | `("x")`: a trailing capture that is the empty string goes too | "trailing empty fields go, and any undef among them": `("x", "")` | Reword: every trailing value that is empty or undef goes, a field's or a group's |
| F6 | WRONG as the words read | `st-split-start-only/`: `split /(?:^)/, "a\nb\nc"`, `split m{ (?: ^ ) }x, ...`, `/^ # c` newline `/x` | three fields each (perl's `RXf_START_ONLY`: the compiled program is `^` and the end) | "the pattern `^` alone": one field | `^` in any number of `(?:...)`, blanks and comments under `/x` aside, is `^` under `/m`; decided on the parsed pattern |
| F7 | WRONG if `0` is read as written | `st-split-limit-folded/`: `my ($x, $y) = split /,/, "a,,,", 1 - 1;` (and `-0`, `2 * 0`, `length("")`, `0x0`) | `$y` is `""`: perl folds the limit to 0 and gives the unseen limit; a variable that is 0 gets none (`$y` undef) | "a split with no limit or 0": a build that sees no `0` splits with 0 as the program runs, `$y` undef | Refuse a limit made of constants alone that is not one number written out |
| F8 | WRONG if escapes are read before ranges | `st-tr-escaped-hyphen/`: `my $s = "b-z"; $s =~ tr/a\x2dz/X/;` | `bXX`: a `-` made by an escape is a character | Silent; decoding the list as a string and then reading ranges gives `X-X` | Say it: only a `-` written as itself makes a range |
| F9 | WRONG if T561's refusal is not carried over | `st-tr-power/`: `for ("aa") { my $s = "x4"; say $s =~ tr/a// ** 2 ? "y" : "n"; }` | `y`: the right side is `tr/a// ** 2`, a count of `$_` raised and matched as a pattern | Silent; `($s =~ tr/a//) ** 2` is `n` | Step 19's refusal of `**` after a pattern (T561), after `tr` and `s` too |
| F10 | WRONG if the unseen limit reaches past the split | `st-split-unseen-shapes/`: `my ($x, $y, $z) = (split(/,/, "a,,,"), "z");`, `my ($x, $y) = (split /,/, "a,,,")[0, 1];`, `@h{"a", "b"} = split /,/, "a,,,";` | `$y` is `z`; undef; `$h{b}` undef: no unseen limit in any | "Assigned to a list of scalars ... a split": N + 1 gives `""` in each | Say it: the right side is the `split` itself, in brackets or not; the targets a list in brackets |
| F11 | perl warns, the rules may take it | `st-tr-case-escapes/`: `my $s = "aA"; $s =~ tr/\Ua/X/; say $s;` | `Unrecognized escape \U passed through`, `XA` | "the escapes a double-quoted string has": that string has `\U` (D256); `aX` | Refuse `\U \L \u \l \Q \E \F` in a list |
| F12 | perl dies, the rules may take it | `st-tr-ambiguous-range/`: `$s =~ tr/a-c-e/X/;` | `Ambiguous range in transliteration operator`, exit 255 | Silent; `c-e` a range, or `-` a character | Refuse a `-` hard after a range unless it is last |
| F13 | perl dies, the rules silent | `st-tr-not-r/`: `say $s !~ tr/a/b/r;` | `Using !~ with tr///r doesn't make sense`, does not compile | `!~` not mentioned | Refuse `!~` with `/r` (or with `tr` and `s` altogether) |
| F14 | perl warns, the rules silent | `st-void/`: `$s =~ tr/a/b/r;` and `split /,/, $s;` as statements | `Useless use of non-destructive transliteration (tr///r) in void context`; `Useless use of split in void context` | Q5 makes `tr` "an expression, like an assignment" | Say that only `s///` and a changing `tr` are statements, as an assignment is |
| F15 | the proposal misstates perl | `st-tr-empty-d/`: `my $s = "abcabc"; my $n = ($s =~ tr/a//d);`; `tr/abc//d`; `tr///d` | `2 bcbc`; the empty string; `abc`; no warning for any | "an empty replacement is the search list again" (then `/d` deletes nothing), and "`/d` with a replacement as long" refused (then `tr/abc//d` is refused) | Reword both: under `/d` an empty replacement deletes; the refusal is of a written, non-empty replacement exactly as long |
| F16 | the proposal misstates perl | `st-split-count-fields/`: `my $n = split /(,)/, "a,b";` | `3`: captures are counted | "how many fields": 2 | "how many values the list has, captures among them" (and F3) |
| F17 | underspecified | `st-split-awk-limit/`: `split ' ', "  a b ", 1`; `split ' ', "   ", 1` and `-1` | `("a b ")`; `()`, `()` | Silent on the order of dropping blanks and counting the limit | Say it, and a test each |
| F18 | underspecified | `st-tr-squeeze-delete/`: `my $s = "aba"; $s =~ tr/ab/x/ds;` | `x`: a deleted character does not end a run | "a run of one character that came out of the table": `x` if the run is read in what comes out, `xx` if in what goes in | Say "in what comes out", and a test |

Nothing else the proposal says about `split` or `tr` was found to differ from perl, in the runs below (about 41,000 generated `split` cases and 22,000 `tr` cases against the proposal's rules, and 62,000 cases of perl against itself).

## The findings, in detail

### F1: a table that makes a character below U+0100 one past U+00FF

perl 5.42 has two bugs here, both in `doop.c`'s `do_trans_invmap`, and both show only when the string is kept as bytes, which a string with nothing past U+00FF is when it comes from a literal. Kept as UTF-8 (after `utf8::upgrade`, or read from a UTF-8 file) the same characters give the answer the proposal's rules give. A string here has one form (D24), so the language cannot agree with perl in both, and a program written the obvious way meets the first form.

1. **In place.** `op.c`'s `S_pmtrans` sets `OPpTRANS_CAN_FORCE_UTF8` (the string may have to become UTF-8, so do not write over it) only for a character mapped directly; one mapped by repeating the last of a shorter replacement (`TR_SPECIAL_HANDLING`) is not looked at. Then `do_trans_invmap` writes the two bytes of U+0100 over one byte it has not read yet:

       my $s = "caf\xe9!";
       $s =~ tr/\x{2022}\x{e9}/\x{100}/;     # perl: c a f U+0100 U+0080

   The `!` is gone and a U+0080 that was never in the string has come. After `utf8::upgrade` it is `caf` U+0100 `!`.

2. **Under `/s`.** When a character must become one past U+00FF, the walk starts again (`goto restart`) with `matches` reset but not `previous_map`, so the first character is squeezed against the last one mapped before the restart:

       my $u = "ab";
       $u =~ tr/ab/x\x{100}/s;               # perl: U+0100 alone (upgraded: x U+0100)

   The generator found it on its own: `"\x0b\tx\x0b" =~ tr/\t-\r/\x{101}0/s` is U+0101 `x` `0` as bytes and `0` U+0101 `x` `0` upgraded.

`tr_cross.py` shows where the line falls: of 24,000 cases, perl answered two ways in 45, every one a `tr` without `/c` whose table makes a character below U+0100 one past U+00FF (of 4,769 such cases); none in 2,095 such cases under `/c`, and none in 17,136 cases whose table stays below U+0100.

**Way out**: refuse, with a message that says perl's answer depends on how it holds the string, a `tr` without `/c` in which a character below U+0100 becomes one past U+00FF (counting a character that takes the replacement's last by repetition). It is decidable as the program compiles, since the lists are constants. Under `/c` there is one replacement character and perl was consistent; `tr/\x00-\x7f/\x{FFFD}/c` stays.

### F2: `tr` on a place that holds a number

perl makes the place a string whenever a `tr` is not *identical* and the string is not empty, whether or not a character changed (`doop.c`, `Perl_do_trans`: `SvPV_force_nomg` and `SvPOK_only_UTF8` unless `OPpTRANS_IDENTICAL`). *Identical* is worked out on the expanded table (`op.c`, `S_pmtrans`): no `/d`, no `/s`, and every character of the search list maps to itself, so an empty replacement, `tr/a/a/`, `tr/a-c/abc/` and `tr/aa/ab/` (a character given twice takes its first place) are all identical, and each works on a constant (`"abc" =~ tr/aa/ab/` is 1).

    my $x = 1/3; $x =~ tr/z/y/;    say $x * 3;   # 0.999999999999999: "0.333333333333333" * 3
    my $y = 1/3; $y =~ tr/0-9/0-9/; say $y * 3;  # 1: identical, never touched
    my $d = 1/3; $d =~ tr/z//d;    say $d * 3;   # 0.999999999999999
    my @a = (1/3); for my $v (@a) { $a[0] =~ tr/z/y/; say $v * 3 }   # 0.999999999999999

The compiler's own arithmetic on such a string agrees with perl's already (`"0.333333333333333" * 3` is `0.999999999999999` compiled), so the difference reaches the output. The proposal says `tr`'s place "is `s///`'s", and `s///`'s store is made "only if something was replaced"; built that way, the first and third print `1`. Built the other way, storing always, the second prints `0.999999999999999`, since the proposal's count form is only "an empty replacement and neither /d nor /s" and `tr/0-9/0-9/` is not one.

**Way out**: agree. (a) A `tr` that is not a count stores the string it made whenever its string is not empty, changed or not; it is a store as D80 counts one, so the loop above is D80's fault, as perl's `$v` would show the change. (b) The count form stays as proposed, and a non-empty replacement that maps every character to itself is refused ("write `tr/0-9//`"), so that no `tr` both needs a place and must not store. (`s///` must not copy (a): with no match perl leaves the number alone; see the end.)

### F3: `split` where one value is wanted, with a group a quantifier left unset

perl 5.42's count is not the length of its list. In scalar context `pp_split` counts a capture as a trailing empty one when `m - s == 0` on its offsets; a group that was tried and then given back by a quantifier that allows none is left with a stale start and an end of -1, so it counts as holding something, while in a list the same group is undef and is stripped.

    my $n = split /(\d)?\d/, "x1";            # 2
    my @f = split /(\d)?\d/, "x1";            # 1 value
    say "true" if split /(a)?./, "a";         # true, where the list is empty

`scan.py` there: of 20,000 patterns with a capturing group (step 19's subset), 7 gave a count that differs from the list, all with a capturing group under `?`, `*` or `{0,n}`; the model runs met five more (reading B's differences below), all of that shape. Alternation alone (`(,) |,`) did not show it.

**Way out**: refuse, where one value is wanted (a count, a test, an operand), a `split` whose pattern has a capturing group under a quantifier that allows none; or, simpler, any capturing group, with a message that says `my @f = split ...; scalar(@f)`. A count of a split with captures is rare.

### F4: `tr/a-z/_/cd`

Q8 takes a replacement of one character under `/c` and rejects perl's table by places in the complement. With `/d` the places decide everything: perl maps the complement's first character (U+0000, or the first not in SEARCH) to `_` and deletes every other.

    my $s = "a1!b";    $s =~ tr/a-z/_/cd;      # ab
    my $t = "a1!b\0";  $t =~ tr/a-z/_/cd;      # ab_
    my $u = "x\x01!y"; $u =~ tr/\0a-z/_/cd;    # x_y

The proposal's words ("`/c` is every character not in SEARCH"; "the last repeated when the replacement is shorter") give `a__b`. `tr_model.py`'s reading A, which is that, differs from perl in 685 of 12,000 cases, every one a `/cd` with one character; reading B, perl's, in none.

**Way out**: refuse `/c` with `/d` and a non-empty replacement. `tr/a-z//cd` (delete what is not in the list) stays.

### F5: the trailing values `split` strips

With no limit perl strips every trailing value that is empty or undef, captures included (`pp_split`: `!SvANY(TOPs) || SvCUR(TOPs) == 0`):

    split /,(a*)/, "x,"       # ("x")
    split /(,)()/, "a,"       # ("a", ",")
    split /,()/, "a,b,"       # ("a", "", "b")

"Trailing empty fields go, and any undef among them" keeps a capture that is the empty string: `("x", "")`. Reading A-strip of `split_model.py` differs from perl in 693 of 19,970 cases.

**Way out**: "at 0, or with none, every trailing value that is the empty string or undef goes, whether a field or a group's capture".

### F6: which patterns are `^` alone

perl reads a pattern as `^` under `/m` when its compiled program is `^` and the end (`regcomp.c`, `RXf_START_ONLY`; `\A` is told apart there). That takes in `(?:^)`, `(?:(?:^))`, `m{ (?: ^ ) }x` and `/^ # a comment` and a newline `/x`, each of which step 19's compiler takes as a pattern (checked), and leaves out `(^)`, `^|^`, `^^`, `(?:)^`. "The pattern `^` alone", read off the text, splits `"a\nb\nc"` into one field where perl gives three. Reading A-start differs from perl in 62 of 19,970 cases.

**Way out**: decide it on the parsed pattern: `^` with nothing else, in any number of `(?:...)`, under any flags, is `^` under `/m`. Or refuse `(?:^)` and comments there, which nobody writes.

### F7: the unseen limit, and a limit perl folds

perl's unseen limit (`op.c`, `Perl_newASSIGNOP`) is given when the limit is an `OP_CONST` that is an integer 0: absent, `0`, or any expression perl folds to one. A variable that is 0 as the program runs gets none.

    my ($x, $y) = split /,/, "a,,,", 1 - 1;              # $y is ""
    my ($x, $y) = split /,/, "a,,,", -0;                 # ""   (and 2 * 0, length(""), 0x0, int(0.5))
    my $z = 0; my ($x, $y) = split /,/, "a,,,", $z;      # undef

(`0.0`, `0e0` and `"0"` get none either, but are not Ints and fault here.) "A split with no limit or 0 ... worked out as the program compiles" is right only if "0" means every constant expression perl folds to 0; a build that looks for the number `0` gives `$y` undef in the first two.

**Way out**: refuse a limit made of constants alone (no variable, no call) that is not a number written out: "write the number". Then the unseen limit is "absent or written `0`", and a variable is a variable.

### F8: a `-` made by an escape

`toke.c` decides a range on the source (`*s != '-'`), so a `-` written as an escape is a character, as `\-` is:

    my $s = "b-z"; $s =~ tr/a\x2dz/X/;   # bXX   (and \055, \N{U+2D})

A build that reads the list as a double-quoted string (D43's escapes) and then looks for ranges gives `X-X`.

**Way out**: say that only a `-` written as itself makes a range.

### F9: `**` after `tr`

`**` binds tighter than `=~`, so perl's right side is `tr/a// ** 2`: `$_` counted, raised, and the number matched against `$s` as a pattern.

    for ("aa") { my $s = "x4"; say $s =~ tr/a// ** 2 ? "y" : "n"; }   # y

Step 19 refuses `**` after a pattern (T561, `parser.ts`); the check sits in the branch for a match, and the proposal does not carry it to `tr` or `s`. Read as `($s =~ tr/a//) ** 2` it prints `n`.

**Way out**: T561's refusal after `tr` and `s` too.

### F10: what the unseen limit reaches

    my ($x, $y, $z) = (split(/,/, "a,,,"), "z");   # $y is "z": no unseen limit
    my ($x, $y) = (split /,/, "a,,,")[0, 1];       # $y undef
    my %h; @h{"a", "b"} = split /,/, "a,,,";       # $h{b} undef
    my @a; @a[0, 1] = split /,/, "a,,,";           # $a[1] undef
    my ($x, $y) = ((split /,/, "a,,,"));           # $y is "": brackets are nothing

perl gives it only when the right side is the split op itself, and never to a slice (its count is unlimited). The proposal's "assigned to a list of scalars" leaves the first three open; N + 1 gives `""` in each.

**Way out**: "when the right side of the assignment is the `split` itself, in any number of brackets, and the targets a list in brackets of scalars".

### F11 to F14: what perl warns of or dies at

- **F11**: in a `tr` list perl does not know `\U \L \u \l \Q \E` (it warns `Unrecognized escape \U passed through` and takes the letter: `tr/\Ua/X/` on `"aA"` is `XA`). The proposal says "the escapes a double-quoted string has (D43)", and since D256 that string has them; it also says "an escape perl does not know there" is refused. Say which: refuse them.
- **F12**: `tr/a-c-e//` is `Ambiguous range in transliteration operator` (`toke.c`, `didrange`), a death. A `-` last after a range (`tr/a-c-//`) is a character. Refuse a `-` hard after a range unless it is last.
- **F13**: `$s !~ tr/a/b/r` does not compile (`Using !~ with tr///r doesn't make sense`); `!~` with a count or a changing `tr` is perl's negation of the count. The proposal does not say whether `!~` takes `tr`.
- **F14**: `$s =~ tr/a/b/r;` and `split /,/, $s;` as statements are warned of. `LANGUAGE.md`'s rule (only an assignment, `++`, `--` and `my` are statements) refuses them, but Q5 says `tr` stands "like an assignment". Say that `s///` and a changing `tr` are statements and nothing else of step 20's is. (A count, `$s =~ tr/a//;`, perl takes in silence; refusing it is the language's way.)

### F15 to F18: the words

- **F15**: "an empty replacement is the search list again" is perl's only without `/d`; `tr/a//d` deletes (`2 bcbc`, T904's own row). And perl warns `Useless use of /d modifier` only when the written replacement is not empty and exactly as long as the search list (`op.c`: `rlen != 0 && r_count == t_count`); read after the first sentence, the proposal's refusal of "`/d` with a replacement as long" would take in `tr/abc//d`, the commonest `/d` there is. `tr///d` is 0 and changes nothing, in silence.
- **F16**: perl's count counts captures (`my $n = split /(,)/, "a,b";` is 3; with `(,)(x)?` it is 4, the undef not being trailing). `split_model.py`'s reading A-count ("how many fields") differs from perl in 1,667 of 19,970 cases.
- **F17**: awk's way drops the leading blanks before the limit counts, and a string of blanks has no fields whatever the limit: `split ' ', "  a b ", 1` is `("a b ")`, `split ' ', "   ", 1` and `split ' ', "   ", -1` are `()`, where `split /\s+/, "  a b ", 1` is `("  a b ")`. A build that takes a limit of 1 for "the string as it is" gives `("  a b ")`.
- **F18**: under `/s` a character deleted by `/d` does not end a run, and one left alone does (`do_trans_complex` keeps `previous_map` past a deletion): `tr/ab/x/ds` on `"aba"` is `x`, on `"aqa"` `xqx`. "A run of one character that came out of the table" is right if the run is read in what comes out.

## The models, and what they covered

All in `st-models/` (and `st-split-count-unset/scan.py`), each with its command and what it does in its first lines. None runs the compiler: step 20 is not built. Each was made to fail on purpose: the readings A of both models are the proposal's words taken literally, and differ from perl where the findings say; reading B, the words read as perl does, differs from perl only in perl's own bugs (F1, F3).

- **`split_model.py`** (`python3 docs/briefs/step20-review/st-models/split_model.py 20000 5`): the proposal's `split` on `t/models/rematch.py`'s matcher (step 19's model, with its `notempty`), against perl, in a list, for one value, and assigned to 1 to 3 scalars (the unseen limit). Patterns are of step 19's subset, each put to step 19's front end first (`step19-review/classify.ts`) and kept only if taken as a match (the empty pattern kept: `split` takes it). They cover anchors, empty alternatives, lazy and greedy counts, captures in alternations and under quantifiers, backreferences, `/i /m /s /x`; limits none, 0, 1, 2, 3, -1; awk's way over Unicode blanks; strings of plain characters. Run of record (`split-20000-seed5.txt`): 19,970 cases, three programs each; perl warned on none; differences: reading B 2 (both F3), A-strip 693 (F5), A-count 1,667 (F16), A-start 62 (F6). Earlier runs, seeds 2 and 3, 6,000 and 12,000 cases: B 2 and 1, all F3.
- **`split_pasts.py`** (`... split_pasts.py 8000 1`): perl against itself, each subject as bytes and upgraded: 8,000 cases, no difference.
- **`st-split-count-unset/scan.py`** (`... scan.py 20000 1`): perl's count against its list, 20,000 patterns with captures: 7 differ, all F3's shape.
- **`tr_model.py`** (`... tr_model.py 12000 3`): the proposal's `tr`. Lists of characters, ranges (escapes at either end, past U+FFFF), escapes, `-` first and last, `\-` `\\` `\/`, repeated characters, flags from `c d s r`, the refusals of Q8 left out; each on a string in a place, with the count, and on an upgraded copy. Run of record (`tr-12000-seed3.txt`): 12,000 cases, perl warned on none, two answers from perl on none, reading A 685 (all F4), reading B 0. Seeds 1 and 2 (2,000 and 8,000): reading B 1 each, both F1's `/s` bug, which the generator found after it had been found by reading.
- **`tr_pasts.py`** (`... tr_pasts.py 10000 1`): every case with `/s`, bytes against upgraded: 8 cases two ways, 7 with a replacement on both sides of U+0100 and one (`tr/\x{1F600}\x{e0}-\x{ff}/\x{100}/s`) that led to F1's first bug, a crossing by repetition.
- **`tr_cross.py`** (`... tr_cross.py 12000 1` and `12000 2`): F1's line, above.

## Tried, and found nothing

- `split`'s fields, limits, captures and the unseen limit, where a list is wanted and assigned to scalars: no difference from reading B in 37,970 generated cases. That covers zero-width matches at the start, middle and end (`^ $ \A \z \Z \b \B`, empty alternatives, `x*`, `x*?`), with limits; `^` under `/m`; captures that take no part; `/x` with blanks. The `notempty` rule (T894) held throughout, including after a non-empty match.
- perl's own shortcuts in `pp_split` (`RXf_WHITE` for `\s+` and awk, `RXf_NULL` for `//` and `/ /x`, the one-character and `fbm_instr` paths, `$` and `/m` tails): read in the source and covered by the runs; none differs from the plain reading.
- Q6, a string as the pattern: over every ASCII character alone and in pairs, perl's string pattern differs from the literal only for `\ ^ $ . | ? * + ( ) [ {`; `}`, `]`, `-`, `#`, a blank, `/`, `@`, `,`, `:` are literal. awk's way is decided on the compiled pattern (`regcomp.c`: one `EXACT` space, from a string), so every spelling of one space is awk's (`" "`, `' '`, `q( )`, `"\x20"`, `"\040"`, `"\N{U+20}"`, `"\ "`). So is the single-quoted `'\x20'`, which the proposal refuses for its backslash (safe). `"\t"`, `"  "` and `"\x{a0}"` are not awk's, as the proposal has it.
- `split` with an array as its string (`split /,/, @a` splits the count, as `uc(@a)` is the count compiled today); `@a = split /,/, $a[0]` (perl right). The string is read after the limit: `split /,/, $s, $f->()` where `$f` sets `$s` splits the new value. The compiler already reads a variable argument at the call for `substr` and `index` (D14, D73), so a build that does the same agrees; an element there is D76's.
- A list assignment from `split` in a condition, with `or die`, or counted (`my $n = () = split ...`, which perl makes 1): D78 refuses each.
- Lexing `y` and `tr`: `y => 1`, `$h{y}`, `$h{ y }`, `"$h{y}"`, `$p->{y}`, `"$p->{y}"` and `(tr => 1, s => 2, y => 3)` agree with perl today. `sub y { }` is refused ("a sub may not be called y"). `y,`, `y:` and `y()` are `tr` to perl and refused by the lexer. `tr /a/X/`, `y /a/X/`, `s {a}{X}` and `tr` then a newline (perl takes each) are refused today at the parser.
- `tr`: `tr///` (0), `tr///d` (0, nothing, no warning), `tr/a-z//cs` (squeezes what is not a letter), `tr/\t-\r/A-E/`, `\N{U+41}-\N{U+43}`, `!--`, `\x00--`. `tr/a--//` is `Invalid range "a--"` to perl, backward, and refused as the proposal has it. A count on a constant or undef (undef faults here, perl 0); `tr` under `/r` on a number (a string, agrees).
- perl's warnings on `tr` the rules might take: none in 22,000 generated cases (`tr_model.py`) beyond F11's escapes; duplicates in either list are silent.
- `-0.0` as a subject: perl prints `0` for it everywhere tried.

## Seen in passing, outside this scope (`s///`)

`st-aside-subst-r/`: `s///` that finds nothing leaves a number as it was (`my $x = 1/3; $x =~ s/z/y/; say $x * 3;` is `1`), so F2's "store always" is `tr`'s alone. And **`s///r` that finds nothing gives a copy of the value itself, not a string**: `my $z = 1/3; my $r = $z =~ s/z/y/r; say $r * 3;` is `1`, where the proposal's "Under /r the new string, made whether or not anything matched" gives `0.999999999999999`. (`tr///r` does give a string: `0.999999999999999` there.) For the reviewer of `s///`.

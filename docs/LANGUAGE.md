# Curly

The language as it is, for someone writing programs in it: every form
and builtin, in prose with examples, no tables, changed in the same
commit as the feature.

What the language is meant to become is in [`DESIGN.md`](DESIGN.md),
and [`SURFACE.md`](SURFACE.md) says, for each construct of Perl,
whether it will be in. Neither is a description of what works. This
is, and so far it is short: a program can do arithmetic, build
strings, compare and choose, keep values in variables, take one path
or another, go round a loop, and print.

## A program

A program is a file of Perl, named `something.pl`. Compile it and run
what comes out:

    node bin/curlyc.ts -o hello hello.pl
    ./hello

(A program of several files is "Modules and packages", below.)

Every program the compiler accepts is a program perl 5.42 accepts, and
prints what perl prints. So `perl hello.pl` is always a second opinion,
and the two never differ: where the language doesn't do what perl
does, the compiler refuses the program, with a message that starts
`FILE:LINE:COL:`, and makes no binary.

The first statement of a program is

    use v5.42;

and nothing may stand before it but blank lines and comments. That
line is what makes the file mean one thing to perl, so it can't be
left out, and it must be `v5.42` exactly. It appears once. The `v5.42`
is followed by its semicolon or by a blank: a comment hard against it,
`use v5.42#`, is refused, because perl then reads something else.

Four more lines may follow it, in any order, each once, before
anything else:

    use utf8;
    use open ':std', ':encoding(UTF-8)';
    no warnings 'recursion';
    use experimental 'class';

The first lets the program's text hold characters past ASCII, the
second lets the program print them, the third keeps perl quiet
about a sub that calls itself a hundred deep, and the fourth lets it
declare a class; each is described where it matters, below. They are written exactly so (either kind of quote
will do), and no other `use` or `no` is in the language.

## The text of a program

A program is written in ASCII: the printable characters, the space,
the tab and the newline. A carriage return is refused, so a file with
Windows line endings has to be converted, and so is every other
control character, wherever it is.

A character past ASCII may stand in a string or in a comment, and
nowhere else, in a file that is UTF-8 and says `use utf8;` **on an
earlier line**:

    use v5.42;
    use utf8;
    use open ':std', ':encoding(UTF-8)';
    say "café";   # and in a comment: ☺

On the line that says `use utf8;` itself it is too soon, as it is to
perl, which reads a line at a time; and without the pragma the
character is refused, in a comment too, as perl refuses it.

Spaces, tabs and newlines separate words and are otherwise ignored. A
statement may be spread over several lines, and several statements may
share one.

A comment starts at `#` and runs to the end of its line.

    use v5.42;
    # on a line of its own
    say 42;   # or after a statement

One comment is refused: a line that starts `#!`, with or without
blanks before it. perl reads switches from such a line when it is the
first (`#!/usr/bin/perl -n` wraps the whole program in a loop over its
input), and there are ways to make perl take a later line for the
first, so no line may start that way. After a statement on its line,
`say 42; #!`, it is an ordinary comment.

Nor may a line start `# line` and a number (`#line 100 "other.pl"`,
with any blanks or none after the `#`): perl reads that as a line
directive, which changes the line and the file a `die` names. Indented,
or with words between, it is a comment, as to perl.

**POD** is a comment too: a line that begins `=` and a letter (`=head1`,
`=pod`, `=begin`, `=cut` itself; not `=_x`, which perl does not
compile) where a statement may begin, through
to a line that begins `=cut` and no more of a word, or the end of the
file. Anywhere else, in the middle of a statement, such a line is
refused, as perl refuses it: and the middle of a statement is also
after the block of a `do`, a `map`, a `grep` or a `sort`, and between
the brackets of a `for (...; ...; ...)`. A `# line` comment is refused inside POD
as outside it: perl reads it there too. And `__END__` or `__DATA__`,
where a statement may begin, end the program: nothing after them is
read. (`<DATA>`, which reads what follows `__DATA__`, is not in the
language.)

`__LINE__` is the number of the line it is written on, and `__FILE__`
the program's path, as it was given to the compiler and to perl:

    say "at ", __FILE__, " line ", __LINE__;

## Statements

Every statement ends with a semicolon, and there is no empty
statement: `;;` is refused. The last statement of a block may leave
its semicolon out, `if ($ok) { say "yes" }`, as in perl; the last
statement of the file may not. A block and an `if`
end with their closing brace. The statements are `say` and `print`,
the ones that work on variables (a `my`, an assignment, `++` and
`--`), blocks, `if` and `unless`, the loops `while`, `until` and
`for`, `last` and `next`, a call of a sub, and in a sub `return`;
each is described below. A `sub` is written at the top level, and
ends with its closing brace.

## say and print

`say` prints the value of an expression and a newline. `print` prints
the value and no newline.

    use v5.42;
    say 42;
    say 2 + 3 * 4;
    say(7 / 2);

prints

    42
    14
    3.5

    print "no newline";
    print "\n";

Each takes one expression or a list of them, with brackets or
without, and prints each value with nothing between: `say "a", "b";`
prints `ab` (see "Arrays and lists"). Neither has a value, so neither
can stand inside an expression. What is said of `say` below goes for `print` too.

**To print a character past ASCII, the program says `use open ':std',
':encoding(UTF-8)';` at the top.** With that line perl writes its
output as UTF-8, and so does the language. Without it perl writes `é`
as a single byte that isn't UTF-8 and warns about `☺`, so the language
stops there: `fault: a character past ASCII printed without 'use
open'`. A program that prints only ASCII doesn't need the line, and
may still build and measure any string it likes.

Without brackets, the expression runs to the semicolon. With them,
**the brackets are the whole of what `say` is given**, and nothing but
the semicolon may follow:

    say (1 + 2) * 3;      # refused

perl prints 3 for that line and throws the multiplication away, which
nobody means. Write `say((1 + 2) * 3);`, or `say 3 * (1 + 2);`, or put
a plus in front, `say +(1 + 2) * 3;`, which is perl's own way of
saying that a bracket doesn't begin the argument list. All three print
9.

Write the bracket hard against the word, `say(1 + 2);`. With exactly
one space between them, `say (1 + 2);`, the statement has to end on
that line, bracket, semicolon and all: perl looks along the line for
them and warns when they aren't there, and a program perl warns about
is refused. It looks at the text, not at what the text means, so a
bracket inside a string counts: `say ("(");` is refused, and
`say("(");` is fine.

## Numbers

There are two kinds of number. An **Int** is a whole number from
-9223372036854775808 to 9223372036854775807 (-2^63 and 2^63 - 1), and
arithmetic on Ints is exact. A **Num** is a floating-point number, a
double, with about 15 significant digits and a range to about 1.8e308.
A Num is always finite: there is no infinity and no NaN.

Which kind a literal is depends on how it is written, and which kind
an answer is depends on the operation and its operands, below. Mostly
you needn't care, because perl doesn't make you: the language follows
perl exactly, and stops where it can't.

## Writing numbers

An Int is decimal digits, `0` to `9223372036854775807`; or hex,
binary or octal, as `0x1F`, `0b101`, `0o17` (the letters in either
case), up to 32 bits, which is `0xFFFFFFFF`.

A Num is written with a point, an exponent, or both: `1.5`, `0.25`,
`.5`, `1e3`, `1.5e-3`, `1E3`. So `1.0` and `1e3` are Nums, though
they are whole.

An underscore may stand between two digits, anywhere digits are:
`1_000_000`, `0xff_ff`, `1.000_1`.

There is no negative literal: `-5` is a minus applied to `5`. So the
smallest Int can't be written directly, its digits being one past the
largest; write `-9223372036854775807 - 1`.

Refused, each for something perl does with it that nobody means:

- A leading zero, `010`. perl reads that as octal, 8. Octal is
  `0o10`.
- A point with nothing after it, `1.`. Write `1.0`.
- A whole literal past the largest Int, and a hex, binary or octal
  one past 32 bits; a float literal past the largest double, `1e400`.
  perl takes the first as a float and the last as infinity, without a
  word. For a large float, write the exponent: `1e19`.
- An underscore anywhere but between two digits: `1__0`, `1_`, `0x_ff`.
- A number that runs straight into a letter, a digit or a dot:
  `1.5.5`, `0x1.8`, `1e`, `42x3`. perl reads those as a version
  string, as two numbers joined into a string, and so on.

## Arithmetic

`+`, `-`, `*`, `/` and `**` (to the power of) do what they say, and a
`-` before an expression negates it. `%` is the remainder. A `+`
before an expression does nothing to it.

    say 7 / 2;       # 3.5
    say 2 ** 10;     # 1024
    say 0.1 + 0.2;   # 0.3
    say -7 % 3;      # 2

### Whole numbers, and the rest

An operand is **integral** when it is an Int, or a Num that is whole
and below 2^53 (9007199254740992, where a double stops being able to
hold every whole number). `3`, `3.0`, `1e3` and `6 / 2` are integral;
`1.5`, `0.1` and `1e16` are not.

**When both operands are integral, `+`, `-` and `*` work on whole
numbers and the answer is exact, an Int. Otherwise they work on
doubles and the answer is a Num.** That is perl's rule, and it is why

    say 1e15 + 1;    # 1000000000000001
    say 1e16 + 1;    # 1e+16

An exact answer has to fit an Int. For `+` and `-`, one that doesn't
is a fault, `integer overflow`. For `*` it depends on what was
multiplied: two Ints overflow; with a Num among them the answer is a
Num, as a float program would expect, except in the narrow band from
2^63 to 2^64 - 1, where perl keeps an exact unsigned integer and the
language, which has none, faults.

    say 5_000_000_000 * 5_000_000_000;   # fault: integer overflow
    say 5e9 * 5e9;                       # 2.5e+19
    say 1e10 * 1e9;                      # fault: integer overflow (the band)

### Division

`/` divides doubles, and its answer is a Num, even when it is whole:
`6 / 2` is the Num 3. (It prints `3`, and it is integral, so nothing
shows.) One exception, perl's: an Int too large for a double, past
2^53, divided exactly, gives the exact Int.

    say 7 / 2;                    # 3.5
    say 18014398509481984 / 2;    # 9007199254740992

Dividing by zero, of either kind, is a fault, `division by zero`.

### Powers

`**` binds tighter than a minus sign in front of it and groups from
the right; its own right side may start with a sign.

    say -2 ** 2;        # -4
    say 2 ** 3 ** 2;    # 512
    say 2 ** -1;        # 0.5

Its answer is a Num, from the C library's `pow`, with two exceptions
for a whole number to a whole power of 0 or more. A base of 0, 1, -1,
or plus or minus a power of two gives a Num that is exact: `2 ** 10`
is the Num 1024. Any other base gives an exact Int when it is sure to
fit, which is when the number of bits in the base times the power is
at most 64: `10 ** 15` and `7 ** 20` are Ints, `3 ** 40` is the Num
1.21576654590569e+19.

### Remainders

`%` works on whole numbers only. A Num operand is cut to its whole
part first, toward zero, so `10 % 3.7` is `10 % 3`, which is 1. The
answer is an Int, and takes the sign of the right operand, as perl's
does and C's doesn't:

    say 7 % 3;       # 1
    say -7 % 3;      # 2
    say 7 % -3;      # -2

A remainder by zero is a fault, `modulus by zero` (and `7 % 0.5` is
one: 0.5 is cut to 0). An operand too large to be an Int once cut is
a fault too, `modulus of a number outside the integers`.

### No infinity, no NaN

A Num that would be too large is a fault, `float overflow`, and so is
one that would be infinite for another reason, like `0 ** -1`. An
operation with no real answer, like `(-8) ** 0.5`, is a fault, `not a
number`. In perl these go on as `Inf` and `NaN`; here they stop. The
idiom `9**9**9` for "larger than anything" is therefore a fault.

### Grouping

Operators group as in perl. `**` binds tightest, then a minus or plus
sign before an expression, then `*`, `/` and `%`, then `+` and `-`.
Operators of one level group from the left (`2 - 3 - 4` is -5, `4 / 2
* 3` is 6), except `**`, which groups from the right. Brackets group
as you'd expect.

    say 2 + 3 * 4;       # 14
    say (2 + 3) * 4;     # refused: see say
    say((2 + 3) * 4);    # 20
    say -2 * -3;         # 6
    say - -5;            # 5

Two minus signs with nothing between them, `--5`, are one thing to
perl, a decrement, and are refused; so is `++`, until its step. The
operands of an operator are worked out from left to right, so of two
faults in one expression, the left one is the one that happens.

## How a number prints

An Int prints as its digits. A Num prints as perl prints it, to 15
significant digits: `0.1 + 0.2` is `0.3`, `1 / 3` is
`0.333333333333333`, `3.0` is `3`, and a large or small one takes an
exponent, `1e+21`, `1e-05`. A zero prints `0`.

**One kind of Num doesn't print: a whole one from 10^15 up to 2^53.**

    say 1e15;                    # fault
    say 2 ** 50;                 # fault
    say 4000000000000000 / 2;    # fault

perl prints such a number two ways, `1e+15` or `1000000000000000`,
depending on whether the value has ever been used as an integer
before, and a value here carries no such past. So the language stops
rather than pick: `fault: a whole float this size prints two ways in
perl (add 0 to print the integer)`. Adding 0 makes the Int, here and
in perl, and that prints one way:

    say 1e15 + 0;                # 1000000000000000

Outside that range there is nothing to choose. Below it, both ways
are the same digits. From 2^53 up perl always prints the float, so
`say 1e16;` prints `1e+16`.

## Strings

A **Str** is a sequence of characters, of any length, the empty string
included. A character is a Unicode character: `length` counts
characters, not bytes, and so does everything else. A string never
changes; every operation makes a new one.

### Writing strings

In single quotes, what is written is what the string holds:

    say 'a $ and an @, and a \n that is two characters';

Only two things are special there: `\\` is one backslash and `\'` is
a quote.

In double quotes a backslash begins an escape:

    say "a tab\tand a newline\n";

The escapes are `\n` (newline), `\t` (tab), `\r`, `\f`, `\b`, `\a`,
`\e` (escape) and `\0` (a NUL); `\\`, `\"`, `\$` and `\@` for those
four characters; and four ways to name a character by its number:
`\x41` (two hex digits), `\x{263A}` (any number of them), `\101` or
`\o{101}` (octal), and `\N{U+263A}`. A backslash before any other
punctuation mark, or a space, is that mark.

**A `$` or an `@` in double quotes begins a variable**, whose value
goes into the string: see "A variable in a string", below. For the
character itself, a backslash: `"cost: \$5"`, `"me\@example.com"`.

Everything else is refused, because perl warns about it or reads it
as something nobody means: a backslash before a letter or a digit that
isn't an escape (`\q`, `\8`); `\x` with fewer than two digits; an
octal escape of one or two digits with an `8` or a `9` after it (write
all three digits, `\001`); a number that isn't a character
(`\x{D800}`, `\x{110000}`); `\c`, a character by its name
(`\N{LATIN SMALL LETTER E}`), and `\F`, the one case escape that is
not in ("Case in a string" has the others).

A string may run over several lines, and then it holds the newlines. A
tab may be written as itself; any other control character is written
as an escape.

### q, qq, qw and heredocs

`q(...)` is a string in single quotes, `qq(...)` one in double quotes,
and the bracket is the quote, so a string can hold both kinds of quote
as they are:

    say q(it's "here");          # it's "here"
    say qq(it's "$name");        # the variable's value between the quotes

The bracket may be `( )`, `[ ]`, `{ }` or `< >`, hard against the
word, and a bracket of the same kind inside nests: `q(a (b) c)` is `a
(b) c`. In `q` a backslash before a backslash or before either bracket
is that character, and every other backslash is itself. In `qq` the
escapes and the variables are those of double quotes, exactly; a
backslash before the `qq`'s own bracket is refused, since perl takes it
away before it reads the variables (`qq[$x\[0\]]` is an element of
`@x` to perl): write such a string with another bracket.

Refused: any other delimiter (`q/.../`, `q!...!`, `q#...#`) and a
blank before the bracket. One spelling is enough.

**`qw(...)` is a list of words**, the characters between blanks, and is
exactly the bracketed list of those words in quotes:

    my @days = qw(mon tue wed);
    say qw(a b c)[1];            # b, a slice of the list
    my @twice = qw(x y) x 2;     # x y x y

So it is not the brackets of anything else: `for my $d qw(a b) {...}`
is refused, as perl refuses it, and so is `qw(a b)` where one value is
wanted. A word may not hold a comma or a `#` (perl warns that you may
have meant something else) or a backslash (perl keeps it, or takes it
away before a bracket).

**A heredoc** is a string over the lines after the line it stands on:

    print <<"END";
    Dear $name,
      your total is $total.
    END

The body ends at a line that is the terminator alone. `<<"END"` and
`<<END` are double-quoted, with escapes and variables; `<<'END'` takes
every character as it is, a backslash too. With a `~`, `<<~"END"`, the
terminator may be indented, and its indentation is taken off every line
of the body; a line of the body that does not begin with it, and is not
empty, is refused (perl dies). A heredoc is a value where it stands:
`lc <<END`, `<<END . "more"`, `print(<<END);`.

The terminator is a word hard against the `<<`, the `~` or the quote.
One heredoc on a line, and nothing after it on that line may go on past
the end of the line (a string, a `qw`): perl reads the body after the
line the heredoc is on, and a string that goes on hides it. Refused too:
a blank after `<<`, an empty terminator or one with a blank in it, and a
heredoc that never finds its terminator.

### A variable in a string

In double quotes a variable is replaced by its value:

    my $name = "Ada";
    my @langs = ("Perl", "C");
    say "$name writes @langs.";          # Ada writes Perl C.
    say "first: $langs[0], last: $langs[-1], last index: $#langs";

The shapes that do this are a short list:

- **`$x`**, a scalar. The name is the longest one that could be meant:
  in `"$x_y"` the variable is `$x_y`. **`${x}`** ends the name where
  you say: `"${x}_y"`, `"${n}th"`.
- **`@a`**, an array: its values with one space between each two, and
  nothing for an empty array. `@{a}` is the same.
- **`$a[0]`**, an element. The index is **a whole number or a scalar
  variable**: `"$a[0]"`, `"$a[-1]"`, `"$a[$i]"`. Anything more is
  refused: take the index into a `my` first.
- **`@a[0, 1]`** and **`@a[1 .. 3]`**, a slice: indexes of that kind
  with commas between, or a range between two; joined with a space.
- **`$#a`**, the last index; `$#{a}` is the same.

In the block of a `for`, a `map`, a `grep` or a `sort`, `$_`, `$a` and
`$b` are variables like any other: `map { "<$_>" } @a`.

**Each value is made a string as `.` makes one**: a number as it
prints, `true` as `1` and `false` as the empty string. **An undef is a
fault**, `undef where a string is wanted`, wherever it stands: a
scalar, an element past the end, a value in an array or a slice. So
is a whole Num from 10^15, as it is under `.`.

**A string with a variable in it is one value, a Str, made where it
stands.** `"$n"` is a string and not the number: `"$x" + ($x = 5)`
adds 5 to what `$x` was. Nothing in a string can change anything, so
the order its pieces are read in never shows; and nothing later in the
statement reaches back into it, which is what perl does too:

    my $x = 3;
    say "$x-" . ($x = 5);       # 3-5: the string was made first

(A row of dots is different: `$x . "-" . ($x = 5)` is refused, since
perl reads `$x` late there. See "When a variable is read".)

**Where a variable ends.** What comes hard after one of those shapes
is text: `"$x's"`, `"$x: $y"`, `"$x->y"`, `"$x."`, `"$a[0]s"`. A few
things perl would take into the variable are refused, each with a
message that says how to write it:

- **`::`** after a name: `"$x::y"` is a variable of another package to
  perl. Write `"${x}::y"` or `"$x\::y"`.
- **`{`**: after an array, a slice or `$#a`; `"$x{a}"` is an element
  of the hash `%x` ("A hash's element in a string"), and after an
  element a key through the reference it holds ("References in a
  string"). Write `"${x}{a}"` or `"$x\{a}"`.
- **`[`** after a scalar is always the element, `"$x[1]"` of `@x`,
  whether or not there is a `$x`. For the scalar and a bracket, write
  `"${x}[1]"` or `"$x\[1]"`. After an element a second `[` is an
  index through the reference it holds; after a slice it is refused.
- **`->`** before `[`, `{`, `@` or `$`: a dereference, to perl, which
  after a scalar or an element is "References in a string" and after
  anything else is refused. Write `"$x\->[0]"`.
- **A character past ASCII** after a bare name: `"$xé"` is the
  variable `$xé` to perl. Write `"${x}é"`.

After a name in braces none of that applies: everything after
`"${x}"` and `"@{a}"` is text.

**Every other `$` and `@` in double quotes is refused**, and needs its
backslash: a `$` or `@` with a blank after it or at the end, `$1`,
`$$`, `@_`, an email address. To perl some of these are text and some
are variables of its own that print nothing, and the rule here is one
line: a `$` or `@` begins one of the shapes above, hard against it,
or it has a backslash. A variable in a string is declared like any
other: `"user@example.com"` is refused for want of an `@example`.

Not in the language: an expression in a string (`"@{[ ... ]}"`,
`"${\ ... }"`), which is code in it: work the value out first, into a
`my`.

### Case in a string

In double quotes, `qq` and a heredoc that interpolates, **`\U` makes
what follows upper case, `\L` lower case, and `\Q` puts a backslash
before every character that is not a letter, a digit or `_`**, each up
to a `\E` or the end of the string, variables included:

    my $name = "wORLD";
    say "Hello, \u\L$name\E!";     # Hello, World!
    say "\Q1+1\E";                  # 1\+1

**`\u` and `\l` make the first character after them upper or lower
case**, of all that follows to the end of the string, as perl has it.
One of `\U`, `\L` and `\Q` may not stand inside another (perl's rules
for that are its own), `\u` and `\l` stand before a run or first in
it, `\E` with nothing to end is refused (perl warns), and so is `\F`.
First in a run, a `\u` or `\l` ends with the run: `"\U\u$x\Eabc"`
leaves `abc` alone. But `\L\u` and `\U\l` are `\u\L` and `\l\U` to perl,
as if written before the run, and go on past its `\E`. A `\E` hard
after a `\u` or `\l` in a run is refused: perl's answer there is its
own.
`quotemeta` is the `\Q` of a value.

### Joining and repeating

A dot joins two values into a string, and `x` repeats one:

    say "ab" . "cd";      # abcd
    say "ab" x 3;         # ababab
    say "-" x 10 . ">";   # ---------->

The dot sits with `+` and `-` in the order of operations, and `x` with
`*`, so `"a" . "b" x 2` is `abb`, and `1 + 2 . 3` is `33`: the sum
first, since the two are equals and group from the left.

`x` is a word, with a blank or a bracket after it: `"ab" x3` is
refused. Its count is cut to a whole number, so `"a" x 2.7` is `aa`. A
count below zero is a fault (`negative repeat count`), `-0.5`
included, and so is a result of 2^31 characters or more.

Brackets round the left operand, where a list is wanted, make it a
list that is repeated: `say(("ab") x 3);` is three values to `say`,
which prints the same, and `my @r = ("ab") x 3;` is three elements
(see "Arrays and lists"). Where one value is wanted, `("ab") x 3 .
"!"`, the brackets are harmless and it is a string.

After a value, a dot is always the operator, whatever follows it: `1
.5` is `15`, and `"a".5` is `a5`.

### Numbers as strings, and strings as numbers

A number where a string is wanted becomes what `say` would print for
it:

    say "n = " . 0.1 + 0.2;   # a fault: see below
    say "n = " . (0.1 + 0.2); # n = 0.3
    say length 1000;          # 4

(The first is `("n = " . 0.1) + 0.2`, and `"n = 0.1"` is no number.)
The one kind of Num that doesn't print, above, doesn't become a string
either: `"a" . 1e15` faults.

A string where a number is wanted must be written as a number: blanks,
a sign, digits with a point among them or not, an exponent, blanks.

    say "12" + 1;       # 13
    say " 12\n" + 1;    # 13: blanks before and after are fine
    say "1.5" * 2;      # 3
    say "1e3" + 1;      # 1001

Anything else is `fault: not a numeric string`: `""`, `"abc"`,
`"12abc"`, `"0x10"`, `"1_000"`. perl warns about each of those and
carries on with a guess. It doesn't warn about `"Inf"`, `"NaN"` or `"0
but true"`, and they are faults here all the same.

Which number a string is depends on how it is written, as with a
literal. Digits alone are an Int, and fault if they are past the Ints.
A point or an exponent makes a Num, except that an exponent with a
whole value, `"1e3"`, is the Int. Three corners fault, because perl
has two answers in each, depending on what was done with the string
earlier, and a value here has no earlier:

- a string with an exponent whose value is whole and 2^53 or more,
  `"1e16"`;
- arithmetic on a string like `"3.0"`, whole with a point, when the
  other number or the exact answer is 2^53 or more. `"3.0" + 1` is 4
  and `"10.00" * 3` is 30; `"3.0" + 9007199254740990` stops;
- a minus before a string whose number is whole and 2^53 or more, or
  before a string that starts with `+`.

A minus before a string negates its number: `-"12"` is -12. (perl's
`-"foo"`, which is the string `-foo`, is a fault.) A plus before a
string does nothing at all: `+"abc"` is `abc`.

One more corner is about numbers alone, and is step 2's rule made
exact: in `+`, `-` and `*`, an Int of 2^53 or more that happens to be
exactly a double (10000000000000000, 2^60) faults beside a whole Num
or a string, `10000000000000000 + 1.0`: perl answers
`10000000000000001` or `1e+16` by the Int's past. Beside another Int
it is exact as ever, and so is every Int a double can't hold exactly.

### length, uc, lc, ord, chr

`length` is the number of characters. `uc` and `lc` change the case of
every letter, by perl's own tables, which the language carries (made
from perl 5.42 itself): `uc "straße"` is `STRASSE`, two characters for
the `ß`, and `lc` of a capital I with a dot is two. `ucfirst` and
`lcfirst` use the same tables. One thing faults: `uc` of a U+0345
(the combining Greek small iota) with a combining mark after it,
another U+0345 or any other: perl moves the capital iota it makes past
the marks, and makes one of two. `ord` is the number of a
string's first character (0 for the empty string), and `chr` is the
character with a number.

    say length "café";     # 4
    say uc "abc";          # ABC
    say ord "A";           # 65
    say chr 65;            # A

`chr` wants a character's number: 0 to 0x10FFFF, less the surrogates
(0xD800 to 0xDFFF). Anything else is `fault: not a character`, a
number below zero too. A fraction is cut off, `chr 65.9` is `A`.

These five are written with brackets or without. With brackets, the
brackets are the argument: `length("ab") . "c"` is `2c`. **Without
them, the argument is everything up to something that binds more
loosely than arithmetic and the dot**, which is perl's rule:

    say length "ab" . "c";    # 3: the length of "abc"
    say length "abc" + 1;     # a fault: "abc" + 1

One spelling is refused: a sign after the name must be on the same
line, with a blank before it and none after, `length -5`. perl warns that `length - 5`
and `length-5` are ambiguous (it means `length(-5)` by both).

### substr and index

`substr(STRING, START)` is the string from a position to its end, and
`substr(STRING, START, LENGTH)` is that many characters from the
position. Positions count from 0, and a negative one counts from the
end; a negative length leaves that many off the end.

    say substr("abcdef", 2);       # cdef
    say substr("abcdef", 2, 3);    # cde
    say substr("abcdef", -2);      # ef
    say substr("abcdef", 1, -1);   # bcde

A piece that hangs over an end of the string is cut to what the string
has. A start past the end is `fault: substr outside of string`, and
so is a piece that starts and ends before the beginning. (perl warns
of both.)

`index(STRING, PIECE)` is the position of the first place the piece
is found, or -1, and `index(STRING, PIECE, START)` looks from a
position on.

    say index("abcabc", "c");      # 2
    say index("abcabc", "c", 3);   # 5
    say index("abcabc", "x");      # -1

These two are always written with brackets. A position or a length
that isn't a whole number is cut to one, toward zero; one too large
to be an Int is a fault. So is a string with a point that is a hair
below a whole number, `"1.99999999999999999"`, here and as a count or
for `chr`: its nearest double is 2, and perl cuts it to 1 or to 2 by
what was done with the string before.

**`substr` of four arguments** replaces the piece three would take with
the fourth, in a scalar variable:

    my $s = "abcdef";
    substr($s, 1, 2, "XYZ");      # $s is aXYZdef
    substr($s, 0, 0, "<");        # <aXYZdef

It is a statement of its own, on a variable and nothing else: perl's
gives back the piece taken out too, which the language leaves to a
`substr` of three before it. A piece outside the string is the fault
`substr outside of string` (perl dies), and perl's `substr` on the left
of `=` is not in the language: the four arguments say it.

### ucfirst, lcfirst and rindex

`ucfirst` and `lcfirst` change the first character of a string, if it
is an ASCII letter, to a capital or a small letter; a first character
past ASCII is a fault, as it is for `uc` and `lc`. They are written as
`uc` and `lc` are, with brackets or without, and without them take
everything up to what binds more loosely than the dot:

    say ucfirst "hello";       # Hello
    say lcfirst("ABC");        # aBC

`rindex(STRING, PIECE)` is the position where the piece last begins,
or -1, and `rindex(STRING, PIECE, POSITION)` the last place it begins
that it can end by the position plus its own length, as perl has it.
So a position below zero finds nothing but the empty piece:

    say rindex("abcabc", "b");      # 4
    say rindex("abcabc", "b", 3);   # 1
    say rindex("abc", "a", -1);     # -1

It is always written with brackets. A position so large that the sum
passes the largest Int is a fault: perl has two answers there.

### chomp and chop

`chomp($line);` takes a newline off the end of a variable's string, if
it ends in one, and `chop($line);` takes off its last character,
whatever it is. They are statements, on one scalar variable, with
brackets or without:

    my $line = "text\n";
    chomp $line;              # text
    chop $line;               # tex

A variable that holds a number is left alone by `chomp` (a number's
string never ends in a newline, and perl keeps the number); `chop`
makes it a string first, as `.` would, so `chop` of 1.5 is `1.`. An
undef is a fault. A reference is left alone by `chomp`, as perl leaves
it, and `chop` of one is a fault, `a reference where a string is
wanted`: perl would chop its address. So is a reference handed to
`sprintf`, `printf`, `ucfirst`, `lcfirst` or `rindex`, as everywhere a
string or a number is wanted.

**Their values are not in the language**: perl gives how many
characters `chomp` took and the character `chop` took, and a change in
the middle of an expression is what the language keeps out. So `my $n
= chomp($s);`, `if (chomp $s)`, `chomp(my $x = ...)`, and `chomp` of
an array, a hash, an element, `$_` or two variables are refused. A
loop's variable can't be chomped either: it is read-only.

### sprintf and printf

`sprintf(FORMAT, LIST)` makes a string from a format and values, and
`printf(FORMAT, LIST);` prints one, as `print` would:

    my $line = sprintf("%-8s %5.2f %03d", $name, $price, $count);
    printf("%d%% done\n", $percent);

`sprintf` is written with brackets or without, as `join` is, and is
one value; `printf` is a statement, as `print` is, to standard
output. **The format is a string literal with no variable in it**, in
any of the quotes (a heredoc too), so that the compiler can read it:
perl takes the first value of an array for a format (`sprintf(@a)`
formats the array's count), and a `%` in a variable would be a
conversion.

The conversions are `%s` (a string), `%c` (a character, by its
number), `%d` (a whole number), `%u`, `%o`, `%x`, `%X`, `%b` and `%B`
(the same with no sign, in decimal, octal, hex and binary), `%e`,
`%E`, `%f`, `%g` and `%G` (a number as a float), and `%%` for the
character. Between the `%` and the letter may come the flags `-`
(padded on the right), `+` and a blank (a sign for a positive `%d` or
float), `0` (padded with zeros) and `#` (`0x`, `0b`, a leading `0` for
`%o`, a point for a float), then a width, then a point and a
precision; a width or a precision may be `*`, taken from the list
before the value (a negative width pads on the right, a negative
precision is none). What each prints is what perl prints, which is
C's, but for a bare `%.0f`, where perl rounds by adding a half, and so
does the language.

**The format takes exactly as many values as it has conversions and
stars**: one too few or too many is a fault (perl warns, and prints a
blank or ignores the rest).

Each value is taken as its conversion wants it. `%s` makes it a string
as `.` does, and its width and precision count characters; `0` pads
`%s` with zeros, as perl does. `%c` takes a character's number, as
`chr` does. `%d` cuts a number toward zero; past the Ints it is a
fault (perl prints what the machine gives, `-1` for 1e30). The
unsigned conversions take a negative Int as its 64 bits (`%x` of -1
is `ffffffffffffffff`) and a Num up to 2^64; past that, a fault. A
zero with a minus sign, a Num or a string, is a fault to `%e`, `%f`
and `%g`: perl prints `-0` or `0` by what the zero was used as before.
undef is a fault, as everywhere.

Refused: `%i`, `%D`, `%U`, `%O` and `%F` (perl's other spellings:
write `%d`, `%d`, `%u`, `%o`, `%f`); `%a`, `%n`, `%p`, `%v` and an
argument by its number, `%2$s`; the size letters `h`, `l`, `q` and the
rest, which perl ignores; a flag or a width on `%%`; a width, a
precision or a flag on `%c` (perl pads a wide character by its bytes);
`+`, a blank or `#` on `%s`; a width or precision of 2^31 or more; and
a conversion perl doesn't know or that the format cuts short. A string
of more than 2^31 - 1 characters is a fault.

## Comparing, and true and false

### Booleans

A comparison gives a **boolean**: true or false. The two are also
words a program may write, `true` and `false`.

    say 1 < 2;        # 1
    say 1 > 2;        # (an empty line)
    say true;         # 1

A boolean prints as perl prints it: true is `1` and false is nothing
at all. Where a number is wanted, true is 1 and false is 0; where a
string is wanted, they are `"1"` and the empty string. So `true + 1`
is 2, and `"[" . (1 > 2) . "]"` is `[]`. False is not the empty
string, though: `"" == 0` is a fault, since `""` is no number, and
`false == 0` is true.

### Comparing numbers

`==`, `!=`, `<`, `<=`, `>` and `>=` compare two numbers and give a
boolean. `<=>` gives -1, 0 or 1: less, equal, greater.

    say 2 <=> 10;     # -1
    say "2" == 2.0;   # 1

Both sides are made numbers, by the rules above: `"abc" == 0` is a
fault, where perl warns and says yes. Two whole numbers are compared
exactly. When either side is a Num that isn't whole, or is 2^53 or
more, both are compared as floats, as perl compares them, and an Int
past 2^53 can then equal a float it isn't quite: `9007199254740993 ==
2 ** 53` is true.

### Comparing strings

`eq`, `ne`, `lt`, `le`, `gt` and `ge` compare two strings, character
by character, and `cmp` gives -1, 0 or 1.

    say "apple" lt "banana";   # 1
    say "2" cmp "10";          # 1: "2" comes after "1"
    say 10 lt 9;               # 1, for the same reason

A number on either side is compared as the string `say` would print
for it. That is why `0.1 + 0.2 eq 0.3` is true and `0.1 + 0.2 == 0.3`
is not: the two floats differ past the fifteenth digit, and print the
same.

These are words, and need to be words of their own: `"a" lt "b"`, or
even `"a"lt"b"`, and never `1 lt2`.

### One comparison at a time

Two comparisons of the same rank can't stand side by side without
brackets:

    say 1 < 5 < 3;      # refused
    say 1 != 1 == 0;    # refused

perl chains them, so the first means `1 < 5 && 5 < 3`, and anyone who
reads from the left gets the other answer. Write what is meant: `1 < 5
&& 5 < 3`, or `(1 != 1) == 0`. A `<` beside an `==` is fine, since
`<` binds tighter: `1 < 2 == 1` is `(1 < 2) == 1`.

### What is true

Every value is true or false when a test asks. **False** is: `false`;
a number that is zero; the empty string; the string `"0"`; and
`undef`. Everything else is true, the strings `"0.0"`, `"00"` and `"
"` among them.

### not, and, or

`!` turns a truth round and gives a boolean; it binds as tightly as a
minus sign, so `!1 + 1` is `(!1) + 1`, which is 1. Before a
comparison it wants brackets, one way or the other: `!$x == $y` is
refused, because it means `(!$x) == $y`, which is rarely what was
meant, and perl warns of it. Write `!($x == $y)`, or `$x != $y`.

`&&` and `||` are "and" and "or", and they give back **one of their
operands**, not a boolean:

    say 0 || "default";   # default
    say 5 && 7;           # 7
    say 0 && 7;           # 0

`a || b` is `a` if `a` is true, and otherwise `b`. `a && b` is `a` if
`a` is false, and otherwise `b`. The right side is not worked out at
all unless it is needed, so `1 || 1 / 0` is 1 and nothing faults.

`?` and `:` choose: `test ? this : that` is `this` if the test is
true and `that` if not, and only the one chosen is worked out. Chosen
tests read down the page:

    say 0 ? "a" : 1 ? "b" : "c";   # b

The words `not`, `and`, `or` and `xor` do what `!`, `&&` and `||` do
(`xor` is true when exactly one side is), and bind more loosely than
everything else: `not 0 || 1` is `not (0 || 1)`. That looseness has
three consequences, and each is refused where it would bite:

- They bind more loosely than `say`. To perl, `say 0 or 2;` is "say
  0, or else 2", and prints 0. Put them inside brackets:
  `say(0 or 2);`.
- They bind more loosely than a comma, so in a list of arguments they
  are in brackets of their own: `substr($s, (not 0), 1)`.
- A bracket straight after `not` is the whole of what `not` takes, to
  perl, so `not (0) || 1` is `(not 0) || 1`. That one is refused: say
  which you mean, `not ((0) || 1)` or `(not 0) || 1`.

### undef

`undef` is the value that is no value: what a variable holds before
it is given one, and what `length` gives for an undef. The tests take
it:

    say defined undef ? "yes" : "no";   # no
    say undef // "fallback";            # fallback

`defined` asks whether a value is anything but undef. `//` is `||`
with that question in place of truth: `a // b` is `a` unless `a` is
undef. `0 // 5` is 0, where `0 || 5` is 5.

An undef where a number or a string is wanted is a fault, `undef
where a number is wanted` or `undef where a string is wanted`, and
printing wants a string. (perl warns, and carries on with 0 or
nothing.)

`undef` is written bare only at the end of an expression or before
one of `//`, `||`, `&&`, `and`, `or`, `xor`, `?` and `:`. Anywhere
else it goes in brackets, `(undef) + 1`, because perl takes whatever
follows a bare `undef` for something to make undefined: `undef * 2`
is not a multiplication to perl, and `undef + 1` doesn't compile.

That is what `undef` is at the head of a statement: **`undef $x;`
makes `$x` undef**, `undef @a;` and `undef %h;` empty them, and
`undef $a[0];`, `undef $h{k};`, `undef $r->[0];`, `undef $r->@*;` do
the same through a reference. Each is the assignment it means, `$x =
undef;` or `@a = ();`, and every rule of an assignment holds of it. It
is a statement alone (perl's has a value too), and a slice is refused:
perl's `undef @a[0, 1]` makes only the last element undef.

## Variables

A variable holds one value. `my` declares it, and it must be declared
before it is used:

    use v5.42;
    my $count = 3;
    my $name;
    say $count + 1;                             # 4
    say defined $name ? "named" : "no name";    # no name

A variable declared without a value holds undef until it is given
one. Using it as a number or a string before then is a fault, as any
undef is.

A name is a letter or an underscore, then letters, digits and
underscores, all ASCII, hard against its dollar: `$total`, `$x2`,
`$_tmp`. It is 251 characters at most, as in perl. Three names are
not a program's to declare, `$a`, `$b` and `$_`: perl keeps them for
itself. (`$_` is what a `for`, a `map` or a `grep` gives its block,
and `$a` and `$b` what a `sort` gives its: "Arrays and lists",
below.) `${name}` and
`$ name`, which perl takes, are refused too.

A variable is visible from the statement after its `my` to the end of
the block it is declared in. So `my $x = $x + 1;` in an inner block
makes a new `$x` from the outer one, and at the top of a program,
where there is no outer one, it is refused. A second `my` of a name
in the same block is refused (perl warns that it masks the first);
in an inner block it is a new variable, which hides the outer one
until the block ends.

A `my` begins a statement. It can't stand in the middle of one, `say
my $x;`, or under a modifier, `my $x = 5 if $y;`, where perl would
leave in the variable whatever it last held when the test fails. The
other places are the test of an `if`, a `while` or an `until`, and
the first part of a `for`, described below.

### Assignment

`=` puts a value in a variable. Its left side is a variable, or a
`my`, and nothing else: no brackets round it, no expression.

    my $x = 1;
    $x = $x + 1;
    my $y = $x = 10;      # right to left: both are 10

A sign straight after the `=` needs no blank after it or one before
it: `$x = -$y` and `$x =-$y` are fine, and `$x =- $y` is refused,
because perl warns that it reads as `-=` written backwards.

An assignment has a value, which is the variable, so it can stand
inside an expression in brackets: `say 1 + ($x = 5);` prints 6 and
leaves 5 in `$x`. Assignment binds more loosely than everything but
`not`, `and`, `or` and `xor`, so the whole of `$x = $y || 2` or `$x =
$n > 0 ? "some" : "none"` is assigned.

The assigning operators are `+=`, `-=`, `*=`, `/=`, `%=`, `**=`,
`.=`, `x=`, `||=`, `&&=` and `//=`. `$x += 2` is `$x = $x + 2`, and
so on for each:

    my $total = 10;
    $total += 5;          # 15
    $total .= "!";        # the string 15!
    my $name;
    $name //= "nobody";   # nobody: it was undef
    $name ||= "somebody"; # still nobody: it is true

`||=`, `&&=` and `//=` work their right side out only if they are
going to assign it. A variable that holds undef may be the left side
of `+=` and `-=`, where it counts as 0, and of `.=`, where it is the
empty string; perl says nothing about those either. Under `*=`, `/=`,
`%=`, `**=` and `x=` an undef is the fault it would be without the
`=`.

### ++ and --

`$x++` and `++$x` add one to a variable, and `$x--` and `--$x` take
one away. They are hard against the variable and work on nothing else:
`++5` and `($x)++` are refused. Before the variable, the value of the
expression is the variable afterwards; after it, the value is what the
variable held before.

    my $n = 5;
    say $n++;     # 5
    say $n;       # 6
    say --$n;     # 5

What is left in the variable depends on what it held. An Int goes up
or down by one, and faults with `integer overflow` at either end. An
undef becomes 1 or -1, and `$x++` on an undef is worth 0. A boolean
becomes the Int. A Num goes up or down by one as arithmetic would have
it: `++` on 5.0 leaves the Int 6, `--` leaves the Num 4.

A string must be a number, and is stepped as one: `"12"` becomes 13,
and `"1.5"` becomes 2.5. In perl `++` on a string that isn't a number
makes the next string in a sequence of its own (`"aa"` to `"ab"`);
here that is the fault `not a numeric string`.

perl has two answers for some steps, by what the variable was used as
before, and each of those is a fault, as everywhere: `++` on a string
of digits that begins with a zero (`"009"` becomes the string `010`,
or the number 10); `++` or `--` on a string that is a whole number
whose size is 2^53 or more, before the step or after it; `--` on a
whole Num that would reach 2^53 below zero; and a Num that is 2^53 or
more in size, where perl warns that precision is lost (`++` from 2^53
up and below -2^53, `--` above 2^53 and from -2^53 down).

### When a variable is read

A variable is read when the operator it is an operand of runs, not
when it is written down. That only shows when the same statement
changes it:

    my $x = 3;
    say $x + ($x = 5);      # 10: both operands are $x, read after the assignment
    say $x++ + $x;          # 11: 5, and then the 6 that is in $x by then

perl does the same, and the language follows it. What is "the
variable" here: `$x` itself, in brackets or after a unary plus; an
assignment, and `++$x` and `--$x`, whose value is the variable; and
whichever operand `||`, `&&`, `//`, `or`, `and` or `? :` gives.
Anything else is a value, worked out where it stands: `$x++`, `-$x`,
`$x + 0`.

One place is refused. perl joins a row of dots as a single operation
and reads every piece of it late, so in perl `$x . "a" . ($x = 5)` is
`5a5`. In a concatenation, **a later piece may not change a variable
that an earlier piece reads**: make the change a statement of its
own. A change in an earlier piece is fine, `($x = 5) . $x`, and so is
a change to another variable.

And one more, for a fault in perl itself: `$t .= ($u = $x . $z);`
never assigns `$u` in perl 5.42. So **the right side of `.=` may not
be an assignment of a concatenation**. Make the assignment first, in
a statement of its own. A string with more in it than one variable is
a concatenation to perl, so `$t .= ($u = "$x$z");` is refused too.

### A statement that is an expression

An assignment, a `++` or `--`, and a `my` are statements. Nothing
else that is only an expression is: `$x + 1;` and `$x;` are refused,
since perl warns that each is useless. And a statement is one of
them, not two joined: `$x = 1 and $y = 2;` is refused (perl warns of
it too): write it as an `if`.

The one joining that is in is perl's idiom of a statement and what to
do if it fails: **an expression, `or` or `and`, and then `die LIST`,
`return`, `last` or `next`**:

    my $f = $ops{$op} or die "no operator $op\n";
    my $n = shift_of($x) or return "none";
    $seen{$k}++ and next;

It is `die ... unless ...;` written the other way round: the
expression first, then the rest if its value is false (`or`) or true
(`and`). A `my` on the left is declared for the statements after, and
not for the `die`'s message, as in perl. Nothing may follow the `die`,
`return`, `last` or `next` but the semicolon, and a list assignment
may not stand on the left (perl would test how many values it had).

### say and a variable

After `say` or `print`, perl takes a variable for a file handle when
it is followed by a blank and then by something that could begin a
value: in `say $x -1;` perl reads `-1` as the thing to print and `$x`
as where to print it, and stops. The language refuses each such
shape, with a message that says so: a blank after the variable and
then a `-` or `+` hard against what follows, a dot and a digit, a
slash hard against what follows, or a `*`, `%`, `<` or `&` hard
against a name. `say $x - 1;` and `say $x-1;` are what they look
like, to perl and here. perl makes the same guess about the first
argument of `substr` and `index`, so `substr($x -1, 0)` is refused
too; `substr($x - 1, 0)` is fine. And about the first thing after
`die`, `warn`, `join`, `reverse` and `sprintf`: `warn $x -1;` is no
Perl, and is refused.

Where the variable does hold a file handle, that is how one is written
to: `print $out "text";` ("Files", below). The shapes above stay
refused for a handle too; `print { $out } -1;` says them.

## Blocks, if and unless

A block is statements in braces. It runs them in order, and a
variable declared in it ends with it:

    my $x = 1;
    {
        my $x = 2;
        say $x;     # 2
    }
    say $x;         # 1

A block on its own must have a statement in it: `{ }` is something
else to perl (an empty hash), and is refused.

`if` runs its block when its test is true, by the rules of truth
above. It may be followed by any number of `elsif`s, each with a test
and a block, and by an `else`; one block runs at most, the first
whose test is true, and the tests after that one are not worked out.

    my $n = 15;
    if ($n % 15 == 0) {
        say "FizzBuzz";
    } elsif ($n % 5 == 0) {
        say "Buzz";
    } elsif ($n % 3 == 0) {
        say "Fizz";
    } else {
        say $n;
    }

The test is in brackets and each block in braces, always; the word is
`elsif`, and `else if` is refused. A block of an `if` may be empty.

`unless` runs its block when its test is false. It takes no `else`
and no `elsif`: that is an `if` written backwards, and is refused.

A `my` may stand in the test of an `if` or an `unless`, where it is
always reached. The variable is then visible in the blocks of that
`if`, in the tests of its later `elsif`s, and not after it:

    if ((my $rest = $n % 7) > 3) {
        say "more than three over: " . $rest;
    } else {
        say "at most three over: " . $rest;
    }

It can't stand on the right of `&&`, `||` or `//` or in a branch of `?
:` there, where it might not be reached.

A statement may be followed by `if TEST` or `unless TEST` in place of
a block:

    say "negative" if $n < 0;
    $n = 0 unless defined $n;

The statement before the modifier is `say`, `print`, an assignment or
a `++` or `--`: not a `my`, not a block, not another `if`. One
modifier to a statement. After `say (...)` written with a blank
before its bracket, the modifier is on the line the brackets close
on, as the semicolon would be.

**A `=` where a value is tested for truth is refused when its right
side is a constant**: `if ($x = 5)` is almost always a mistyped `==`,
and perl warns of it. A right side is a constant when it has no
variable in it, or none that matters: in `$x = 0 && $y` the `$y` is
behind a test that is already decided, and perl warns of that as
well. That goes for the test of an
`if`, `unless` or modifier, the left of `&&`, `||`, `//`, `and` and
`or`, the test of `? :`, and any of those through a `!` or `not`.
`if ($x = $y)` and `if ((my $r = $n % 7) > 3)` are fine.

A fault in a test names the line of its `if` or `elsif`; in the test
of a modifier, the line its statement starts on.

## Loops

`while` runs its block as long as its test is true, testing before
each time round. `until` runs it as long as the test is false.

    my $n = 3;
    while ($n > 0) {
        say $n;
        $n--;
    }
    until ($n == 3) {
        $n++;
    }

The test is in brackets and the block in braces, as with `if`, and
the test is a test in every way an `if`'s is: `while ($n = 5)` is
refused. A loop that should run until something inside it says stop
is `while (1) { ... }`. `while () { ... }`, which perl takes for the
same thing, is refused.

`for` is the loop with three parts:

    for (my $i = 0; $i < 3; $i++) {
        say $i;
    }

The first part runs once. Then the test; if it is true, the block,
then the third part, then the test again. Any part may be left out,
and a `for` with no test runs until it is told to stop: `for (;;) {
... }`.

The first and third parts are what could be statements: an
assignment or a `++` or `--`, and in the first part a `my`. Each may
be several of those with commas between, which run left to right:

    for (my $lo = 0, my $hi = 9; $lo < $hi; $lo++, $hi--) {
        say $lo . " " . $hi;
    }

That is the only place a comma joins expressions. The test is one
expression. `for` with a list to go through, `for my $x (1, 2, 3)`,
is another loop, under "Arrays and lists" below.

A statement may be followed by `while TEST` or `until TEST`, and then
it runs again and again, the test first each time:

    $n++ while $n < 10;
    say $n-- until $n < 8;

so `say "never" while 0;` prints nothing. The statement is `say`,
`print`, an assignment or a `++` or `--`, as under `if`.

**`do { ... } while TEST;`**, and `until`, runs its block first and
then tests, again and again:

    my $i = 5;
    do {
        say $i;
        $i++;
    } while ($i < 3);          # prints 5, once

To perl this is no loop: it is a block under a modifier that perl tests
afterwards. So **a `last` or `next` with no label in its block is
refused** (perl's would leave the loop round it, or die), one with a
label goes to that labelled loop, as in perl, and it takes no label of
its own. A `my` in the block is new each time round and is not seen by
the test; a `my` in the test is refused, and so is a `die` there (perl
5.42 runs `do { } while (die ...)` for ever). `do { ... }` with
anything after it but `while` or `until`, or as a value, is not in the
language.

### What is new each time round

A variable declared in a loop's block is a new variable each time
round, undef until it is given a value:

    my $i = 0;
    while ($i++ < 3) {
        my $seen;
        say defined $seen ? "still here" : "new";    # new, three times
        $seen = $i;
    }

So is one declared in the test of a `while` or an `until`, which the
block can see: `while ((my $left = $total - $used) > 0) { ... }`.
Neither is visible after the loop.

A `my` in the first part of a `for` is one variable for the whole
loop, as it has to be for the loop to count, and is gone after the
loop too. A `my` may not stand in a `for`'s test or its third part,
or before a `while` or `until` modifier.

### last and next

`last;` leaves the loop it is in, and `next;` goes on to the loop's
next time round: in a `for`, the third part runs and then the test.

    for (my $i = 0; $i < 10; $i++) {
        next if $i % 2;         # odd: on to the next one
        last if $i > 6;         # and no further than 6
        say $i;                 # 0, 2, 4, 6
    }

They are statements, and take an `if` or an `unless` after them and
nothing else. perl takes them inside expressions as well, `$done and
last;`; here that is `last if $done;`.

They go through the blocks of an `if`, as above and as in:

    while (1) {
        if ($n > 100) {
            last;
        }
        $n *= 2;
    }

**But not through a bare block.** To perl a block on its own is a
loop that runs once, so in `while (...) { { last; } ... }` the `last`
leaves the inner braces and the `while` carries on, with nothing said.
A `last` or `next` whose nearest surrounding loop or bare block is a
bare block is refused, with a message that says which braces it would
have left. Give the loop a label and say which loop is meant.

### Labels

A loop may have a label, and `last` and `next` may name it, to leave
or go on with a loop further out than the nearest:

    ROW: for (my $row = 0; $row < 3; $row++) {
        for (my $col = 0; $col < 3; $col++) {
            next ROW if $col > $row;
            say $row . "," . $col;
        }
    }

A label is written in capitals, digits and underscores, starting with
a capital, hard against its colon, before a `while`, an `until` or a
`for`: one label to a loop, and on nothing else. A `last` or `next`
that names a label must be inside a loop with that label, or the
program is refused. (perl looks for the loop only when the `last`
runs, and stops the program there if there is none.) If two loops,
one inside the other, have the same label, the inner one is meant.

### Faults in a loop

A fault in a loop's test, or in the first or third part of a `for`,
names the line of the `while`, `until` or `for`. Under a `while` or
`until` modifier it names the line the statement starts on.

A loop that never ends is a program that never ends; nothing stops
it.

## Subs

A sub is a piece of the program with a name, which the program calls:

    sub area($width, $height) {
        return $width * $height;
    }
    say area(3, 4);

It stands at the top level of the file, among the statements, and may
be called from anywhere in the file, before the sub is written or
after. It is not written inside a block, a loop or another sub: perl
ties a sub written there to the first time round, and warns of one in
a sub.

A sub's **signature** is the brackets after its name, with `()` for
no parameters. A sub may be written with none, `sub f { ... }`: it
then takes any number of arguments, each of them worked out, and
sees none of them. To perl they are in `@_`, which is not in the
language; a sub that wants its arguments names them in a signature.
`sub f() { ... }` takes no arguments, and one is a fault.

A sub's name is letters, digits and `_`, at most 251 characters. It
may not be a word perl has a meaning for, whether the language has
the word or not: perl would ignore the sub, or not compile the call
(with `sub q($x) {...}`, `q(5)` is the string `5`). That is perl's
whole list of keywords and functions; the names `use v5.42;` brings
in, `trim`, `ceil`, `indexed` and the rest; the names perl calls by
itself, `BEGIN`, `END`, `AUTOLOAD`, `DESTROY`, `import`; and its file
handles, `STDIN`, `STDOUT`. Nor may it be `v` and digits, `v65` or
`v1_0`, which perl reads as a version string where it hasn't yet seen
the sub. Two subs may not have one name.

### Parameters

A parameter is a variable of the sub's, given its value by the call:

- `$name`: an argument is required.
- `$name = EXPR`: the argument may be left out, and then the
  parameter is EXPR, the default.
- `$name //= EXPR`: the default is used when the argument is left
  out and also when it is undef.
- `$name ||= EXPR`: when it is left out, and when it is false.
- `$` alone takes an argument and names nothing; `$=` takes one or
  none; `$ = EXPR` runs EXPR when there is none.

The required ones come first. A last parameter may be `@rest`, which
takes every argument that is left ("Arrays and subs", below);
or `%opts` ("A hash as the last parameter").

    sub greet($name, $greeting = "hello") {
        return $greeting . ", " . $name;
    }
    say greet("world");             # hello, world
    say greet("world", "goodbye");  # goodbye, world

A default is worked out at each call that needs it, and only then, so
`$n++` as a default counts those calls. The parameters are filled in
from the left, and a default may use the ones before it: `sub box($w,
$h = $w)`. A default is read before its own parameter exists, as the
right side of a `my` is: in `sub f($x = $x)`, the default is the
file's `$x`.

**A parameter is a copy.** Assigning to one changes nothing outside
the sub. Two parameters may not have one name, and a `my` at the top
of the body may not take a parameter's name: perl warns of both. A
parameter may have the name of one of the file's variables, and hides
it.

**Too few arguments, or too many, is a fault**: `too few arguments
for area: got 1, expected 2`. Every argument is worked out first, as
in perl, which dies there.

### Calling

A call is the name and brackets, `area(3, 4)`, with `()` for no
arguments: always the brackets, since without them perl has to know
whether it has seen the sub. A comma may follow the last argument. Two
commas together are refused: perl takes `f(1,,2)` for two arguments,
in silence.

A call is a value, and it is a statement by itself:

    hanoi(10, "a", "c", "b");
    log_line("done") if $verbose;

The arguments are worked out from the left. **An argument that is a
variable is read as the sub takes it**, after the other arguments
have run, as an operand is (see "When a variable is read"): with a sub
`set` that changes `$x`, `show($x, set())` hands `show` the new `$x`.
`show($x + 0, set())` hands it the old one, a value worked out before
`set` ran. A sub takes its arguments one at a time, a default running
when its turn comes, so a `//=` default that changes a variable is
seen by the arguments after it.

Two things perl reads another way are refused:

- **A minus hard against a one-letter name**, `-a(2)`: perl reads
  such a thing as a file test for most letters, `-e(2)` being of a
  file called `2`, and so does the language for the eight tests it has
  (see "Asking about a file"). For any other letter it is refused.
  Write `- a(2)` or `-(a(2))`.
- **A blank between a name and its bracket, first after `say` or
  `print`**, `say f (1);`: perl takes `f` for a file handle unless it
  has already seen the sub. Anywhere else the blank is fine.

`(...) x N` after `return`, as a sub's last statement or as an
argument repeats a list, as it does to perl, and is that many values.
Without the brackets, `"ab" x 3`, it is one string.

### return, and what a sub is worth

`return EXPR;` ends the call, from inside any loops and blocks, and
the call is worth EXPR. `return;` ends it with nothing to give. Either
may have an `if` or an `unless` after it:

    sub sign($n) {
        return "negative" if $n < 0;
        return "zero" unless $n;
        return "positive";
    }

`return` is a statement, and only that: perl takes `$ok and return
1;` and `my $x = return 5;`, and the language asks for the `if`. It is
not written outside a sub.

**What a call gives is a copy**: with `sub get() { return $total; }`,
`get() + step()` uses what `$total` held when `get` returned,
whatever `step` does to it afterwards.

A sub that ends without a `return` is worth its last statement, when
that is an expression: an assignment, a `++`, a call, a `my`, or a
value by itself, which is a statement in this one place:

    sub double($x) { $x * 2 }

A sub that ends in `say` or `print` is worth `true`, as in perl.

**A sub that ends any other way has no value**: in an `if` or
`unless`, a loop, a block, or a statement with a modifier, `return 1
if $x;` being one. Calling it as a statement is fine. Using its value
is a fault, `f has no value: it does not end in a return or an
expression`. (perl gives the last thing it happened to work out,
which is usually the test: `sub f($x) { if ($x) { "yes" } }` gives 0
for `f(0)`.) End the sub with a `return`.

**A sub that returns nothing**, by `return;` or an empty body, is
undef where one value is wanted: `my $v = f();`. In a list it is no
value at all, as in perl: `g(f())` calls `g` with no arguments, `say
f();` prints an empty line, and `my @r = f();` is empty. `return
undef;` is one value, an undef, everywhere.

A call hands on how it was called: `return g();`, a last statement
`g();`, the branches of `? :`, the right side of `||`, `&&`, `//`,
`and` and `or`, brackets and a unary plus all pass to `g` whether a
value, a list or nothing was wanted of the sub they are in.

**A call that wants nothing**, `f();` as a statement, is one perl
works the sub's value out for nothing, and that is not always what it
does for a list. A `sort` given back then is skipped: its list is
worked out and its block never runs, as in perl; and a call given back,
an item of a list too, is a call for nothing in turn. A range, `(LIST) x
N` or `reverse` that a call for nothing may give back, through any of
the places above or as an item of a list, is a fault as the sub begins
to give it back: `f is called for nothing, and gives back a range,
(LIST) x N or reverse, which perl works out for one value then` (perl
makes the range a flip-flop, which may work out only its left end, and
repeats or reverses one string).

### Variables in a sub

A `my` in a sub is the sub's own, and new at every call: a sub that
calls itself has its variables once for each call that is open.

A sub may also read and change **the file's variables**: those
declared by a `my` at the top level of the file, above the sub.

    my $count = 0;
    sub tick() {
        $count++;
    }

A file variable is undef from the moment the program starts, and its
`my` does not empty it. That shows only when a sub that uses the
variable is called above the `my`: after `tick(); my $count;`, with
`tick` written below, `$count` is 1. (A `my` in a block, a loop or a
sub is undef each time it is reached, as before.)

**In a row of `.`, a later piece may not call a sub that can change a
variable an earlier piece reads**: perl joins the row as one
operation and reads every piece late, so `$x . "-" . ch()` has the
`$x` that `ch` left. "Can change" means by the sub's own assignments,
or those of any sub it calls. The left side of `.=` is the first
piece. Make the call a statement of its own:

    my $c = ch();
    say $x . "-" . $c;

A `last` or `next` in a sub is for a loop of that sub.

### How deep

A sub may call itself, and subs may call each other. perl warns,
`Deep recursion`, when one sub has 100 calls of itself open at once;
the language says nothing there, and a program that goes that deep
carries one more line at its top, with the pragmas, so that perl is
as quiet:

    use v5.42;
    no warnings 'recursion';

The line changes nothing about what the program does, here or in
perl.

There is a limit all the same, and it is the implementation's, not
the language's: today the calls that are open may hold 4 MB between
them, about 3,700 calls deep for a small sub and fewer for a large
one. Past it the program stops with `fault: recursion too deep`. perl
has no such limit.

A fault names the line of the statement that was running: one in the
sub while the sub runs, and the caller's again once it has returned.

## Arrays and lists

An array is a row of values with a name:

    my @primes = (2, 3, 5, 7);
    say $primes[0];          # 2, the first
    say $primes[-1];         # 7, the last
    say scalar(@primes);     # 4, how many

`@primes` is the array, and `$primes[1]` one **element** of it. An
array's name is its own: `@x` and `$x` are two variables, and `$x[0]`
is an element of `@x`. An array may be called `@a` or `@b`, though a
variable may not be `$a` or `$b`.

`my @a;` makes an empty one. A `my` in a block, a loop or a sub makes
a new array each time it is reached.

### Lists

A **list** is values with commas between them, in brackets: `(1, 2,
3)`. It has no name, and it **flattens**: a list in a list, or an
array in a list, is its values, so `(0, (1, 2), @primes)` is seven
values in a row. `()` is the list of none. One comma may follow the
last value.

A list is a row of values, **copied as it is built**. What a list is
for:

    my @b = (1, 2, 3);          # assigned to an array
    @b = (@b, 4);               # the array's own values among them
    say "x", @b, "y";           # printed, one after another
    total(@b, 10);              # handed to a sub, as its arguments

`say` and `print` take a list, and print each value with nothing
between. `say @b;` prints `1234`.

A **range**, `1 .. 5`, is the whole numbers from one end to the other,
in a list. Each end is cut toward zero (`1.9 .. 4.1` is 1 to 4), and a
range whose first end is past its second is no values. A string for
either end is a fault: perl's range of strings (`"a" .. "e"`) is
another thing.

**`(LIST) x N`**, a list in brackets and a count, is the list N times,
where a list is wanted: `my @zeros = (0) x 10;`. Without the brackets,
or where one value is wanted, `x` repeats a string, as before.

In a branch of `? :`, or on the right of `&&`, `||` or `//` (and their
words), a list may not be repeated by 1, nor by a count perl works out
as it compiles (`(7) x 0x1`, `(7) x (2 - 1)`): perl 5.42 folds that
away as it compiles and then loses its place there, printing garbage or
running out of memory (D247). A count written as a number other than
the integer 1, a variable, or a string is fine, and so is `(LIST) x 1`
anywhere else.

A call of a sub in a list is its value; a sub that returned nothing
(`return;`) is no value there, so `(1, none(), 2)` is two values.

### Elements

`$a[I]` is the element at index I, counted from 0; a negative index
counts from the end, `$a[-1]` the last. The index is a whole number,
by the rule `substr` has for a position: a fraction is cut toward
zero, and an undef, a string that is no number, or a number too large
to be a whole one is a fault.

**Reading past either end gives undef**, in silence, and makes
nothing: the array is as long as it was.

**Storing past the end makes the array longer**, and the elements
between are undef:

    my @a = (1, 2);
    $a[4] = 5;               # (1, 2, undef, undef, 5)

Storing before the start (`$a[-3] = 0` in an array of two) is a
fault.

An element is assigned and worked on as a variable is: `$a[0] = 5`,
`$a[$i] += 2`, `$a[1] .= "x"`, `$a[3] //= 0`, `$a[0]++`. An operator
that reads the element and stores it (`+=`, `.=`, `||=`, `++` and the
rest) makes the element first, so `$a[9] //= 0` makes the array ten
long whatever it then stores.

The order things are worked out in is perl's. For `$a[I] = V`: V,
then I, then the store. For `$a[I] += V` and its kin: I first, then V.

`$#a` is the last index, which is one less than how many, and -1 for
an empty array.

### How many

`scalar(@a)` is how many values an array holds; `scalar @a` too, as
perl's named unary operator, and `scalar %h`, `scalar keys %h` and
`scalar $r->@*`. perl's `scalar` reads on through whatever binds
tighter than it (`scalar @a + 1` is `scalar(@a + 1)` to perl), so an
operator of that kind after the array is refused: write `scalar(@a) +
1`. And **wherever one
value is wanted, an array is that count**:

    my $n = @a;              # how many
    if (@a) { ... }          # true unless it is empty
    while (@a > 2) { ... }
    say "holds " . @a;

That goes for the left side of `||`, `&&` and `//` too: `@a || (9)`
is the count of `@a`, if it is not empty, and not `@a`.

`length(@a)` and `defined(@a)` are refused: perl warns of the first
and does not compile the second.

A list, a slice, a range and `splice` are refused where one value is
wanted: `my $x = (4, 5, 6);` gives 6 in perl, with warnings.

### List assignment

A list of variables in brackets, on the left of `=`, takes the values
of the list on the right, one each:

    my ($first, $second) = (10, 20);
    ($first, $second) = ($second, $first);     # a swap
    my ($head, @rest) = @a;

The right side is worked out first, the whole of it, which is why the
swap works. When the values run out the rest of the targets are
undef; values left over are dropped. A target may be a variable, an
element, `undef` (to skip a value), and, last, an array, which takes
every value that is left. `my ($x) = @a;` is the first element, where
`my $x = @a;` is the count.

`@a = LIST;` gives an array new values, and `my @b = @a;` copies one:
the two are then separate.

**An assignment of a list is a statement.** In perl it has a value,
the count of its right side, so that `if ((my @r = f()))` tests
whether `f` gave anything; here that is `my @r = f(); if (@r)`.

`my ($x, $y);` declares both, undef.

### push, pop, shift, unshift, splice

`push @a, LIST` adds values at the end, and `unshift @a, LIST` at the
start; each is worth the new count, and each needs a value to add.
With brackets or without: `push(@a, 1, 2)`.

`pop(@a)` takes the last value off and gives it, and `shift(@a)` the
first; from an empty array each gives undef. The brackets may be left
off only where the array ends the expression, `my $x = pop @a;`: perl
does not compile `pop @a + 1`. `shift` always names its array.

`splice(@a, OFFSET, LENGTH, LIST)` takes LENGTH values out at OFFSET,
puts LIST there, and gives what it took, as a list:

    my @a = (0, 1, 2, 3, 4, 5);
    my @gone = splice(@a, 1, 2);       # @gone is (1, 2); @a is (0, 3, 4, 5)
    splice(@a, 1, 0, 7, 8);            # nothing out, two in: (0, 7, 8, 3, 4, 5)
    splice(@a, -1);                    # the last one out

With no LENGTH, everything from OFFSET on; a negative OFFSET counts
from the end; a negative LENGTH leaves that many at the end. An
OFFSET past the end or before the start is a fault.

**`$#a = N;`** makes the array N + 1 long: shorter, losing what is
past the end, or longer, the new elements undef. `$#a = -1;` empties
it. N is cut toward zero as an index is; below -1 is a fault (perl
empties the array in silence). Through a reference, `$#{ $r } = N;` and
`$r->$#* = N;`, an undef `$r` is made an array first, as `push` makes
it. It is a statement of its own, with `=` alone: perl's has a value,
and takes `+=` and `++`, which are not in the language; nor may `or
die` or its kin follow it. It changes the
array as `splice` does: a loop over the array may not do it.

### Slices

`@a[1, 2]` is a **slice**: the elements at those indexes, as a list,
undef for an index past either end. The indexes are a list themselves,
so `@a[1 .. 3]` and `@a[@which]` are slices. `(LIST)[2]` and
`(LIST)[0, 2]` slice a list; a slice of a list with no values is no
values.

`@a[0]`, a slice with one index, is refused: perl warns that `$a[0]`
was meant. A slice may be assigned to, `@a[0, 1] = ("x", "y");`: that
is under "Slices", with a hash's.

### A loop over a list

    for my $x (LIST) {
        ...
    }

runs its block once for each value of the list, with `$x` that value.
`foreach` is another spelling of the same word:

    my @primes = (2, 3, 5, 7);
    my $sum = 0;
    foreach my $p (@primes) {
        $sum += $p;
    }

The list is any list: an array, several, values, a slice, a call,
`(@a, 0, @b)`. It is **worked out once, before the first time round,
and copied**. `$x` is the loop's own variable: new each time round,
gone when the loop ends, and another variable from any `$x` outside.
`last` and `next` and labels are as in any loop.

**`$x` is read-only.** In perl it is the element itself, so that `$x
*= 2` in the block rewrites the array; here it is a copy, and a
program that assigns it, steps it or appends to it is refused. Take
it into a `my` to change it, or store by index (below).

**A range alone is counted, and never built**: `for my $i (1 ..
1000000)` holds no list of a million numbers. Its ends are fixed when
the loop starts.

#### While the loop runs, its arrays are frozen

perl's loop walks the array itself: a `push` in the block makes the
loop longer, a `shift` makes it skip, a store shows up in `$x`. Here
the loop walks a copy, so those programs would print something else;
and so **every array named anywhere in the loop's list is frozen
until the loop is left**. Reading it is fine, by the block or by a
sub the block calls. Storing to an element of it, or changing its
size, by either, is a fault:

    for my $x (@a) {
        push @a, $x * 2;      # fault: an array was changed while a
    }                         # foreach is over it

The array is given back however the loop is left: at its end, by
`last`, by a `last` or `next` to a loop outside it, by `return`.

"Named anywhere" is meant: `(@a, @b)`, `@a[0, 1]`, `$a[0]`, `$#a` and
`scalar(@a)` in the list all name `@a`. **But a list that is one range
and nothing else freezes nothing**: perl works its two ends out once,
before the first time round, and nothing the block does can change the
loop. So the commonest loop there is runs as perl runs it:

    for my $i (0 .. $#a) {
        $a[$i] *= 2;          # fine: the range was fixed as it began
    }

and so does `for my $i (1 .. @a) { push @a, ... }`, which goes round as
many times as `@a` was long when it began. A range among other items,
`(0 .. $#a, 9)`, or under `reverse`, is a list, and freezes what it
names. (D259 is Stevan's to veto: if he does, take the count into a
`my` first.)

The same goes for a plain variable, where there is nothing to freeze:
**a loop whose block can change a variable its list names is
refused**, as the program compiles, the subs the block calls
included.

    for my $x ($lo, $hi) {
        $lo = 0;              # refused: the list names $lo
    }

That is one rule for every place the variable can stand in the list,
but a list that is one range: `for my $i (1 .. $n) { $n-- }` goes
round as many times as `$n` said when it began, as in perl.

**An element or a slice past either end of its array, in the loop's
list, is a fault**: perl would make the element, and the array
longer. (Read anywhere else it is undef, and makes nothing.)

A range in a loop of its own may not begin or end within 512 of the
smallest integer: perl refuses that loop, and so it is a fault.

#### What is refused

`for $x (LIST)`, with no `my`: perl lends the loop a variable from
outside and gives it its old value back after. `for my $x ()`,
which perl does not compile. `for my ($k, $v) (LIST)`, two at a time.
And `foreach (FIRST; TEST; EACH)`: to perl `foreach` and `for` are
one word, and here the loop of three parts is spelled `for`.

### `$_`, map and grep

Four constructs run a block, or one statement, once for each value of
a list, and call that value **`$_`**:

    for (LIST) { ... }            # the loop above, with $_ for its variable
    STATEMENT for LIST;           # the same for one statement
    map { ... } LIST              # a list made from a list
    grep { ... } LIST             # the values of a list that pass a test

    my @a = (3, 1, 4);
    for (@a) {
        say $_ * 2;
    }
    say "item: ", $_ for @a;
    my @doubled = map { $_ * 2 } @a;       # (6, 2, 8)
    my @big = grep { $_ > 2 } @a;          # (3, 4)

Each is the loop over a list of the section before, under another
spelling, and everything said there holds: the list is worked out
once and copied; `$_` is a copy, new each time round, and
**read-only**; every array named in the list is frozen while it runs;
a block that can change a variable the list names is refused; an
element or a slice past the end of its array, in the list, is a
fault.

**`$_` is seen in the block, or the statement, of the construct that
gives it, and nowhere else.** A sub called from the block does not
see it (hand it over: `f($_)`); outside all four there is no `$_`;
and it can not be declared. One of the four inside another has a
`$_` of its own, and the outer one is itself again after. The list of
an inner one is outside it, so it sees the outer `$_`:

    for (1, 2, 3) {
        my @upto = map { $_ * 10 } 1 .. $_;     # 1 .. $_ is the outer one
    }

**Where perl reads `$_` unwritten, so does the language**: `say for
@a;`, `print;`, `map { ucfirst lc } @words`, `grep { length } @lines`,
`next unless defined;`. The builtins that do it are `length`, `uc`,
`lc`, `ucfirst`, `lcfirst`, `quotemeta`, `ord`, `chr`, `defined`, `ref`,
`int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`, `hex` and `oct`, with
nothing where their argument would be: before `;`, `)`, `,`, `}`, `]`
or a modifier. Before an operator they are refused, `length == 1`,
`defined ? 1 : 0`, `ref eq ""`, since perl reads on there for an
argument where it can (`length / 2` is a pattern to it): write the
`$_`. So are empty brackets, `lc()`; `printf;`; `chomp;` and `chop;`,
which have no `$_` (D130); and `say {$fh};`, which perl does not
compile. The `$_` read is the one above: where no `for`, `map` or
`grep` gives one, the builtin is refused, and says it read `$_`. A
pattern alone matches `$_` too ("Patterns").

#### map

`map`'s block is statements and then an expression, which is the
block's value: one value, several, or none, and `map` gives all of
them in a row.

    my @pairs = map { ($_, $_ * $_) } 1 .. 3;            # (1, 1, 2, 4, 3, 9)
    my @evens = map { $_ % 2 == 0 ? ($_) : () } @a;      # some, by a test
    my @lens = map {
        my $w = $_;
        length($w)
    } @words;

A `my` in the block is new each time round.

#### grep

`grep`'s block ends in one value, which is tested for truth, and
`grep` gives the values of the list for which it was true, each a
copy.

#### Where one value is wanted

`map` and `grep` are **how many values they give**:

    my $n = grep { $_ > 2 } @a;          # 2
    if (grep { $_ eq "x" } @names) { ... }

After `return`, though, each is a list like any other, and a call
that wants one value is the fault (above).

#### How they are written

`map` and `grep` take a block, then a list with no comma between and
no brackets round the two: `map { ... } @a`. They **take every value
to the end of the list they stand in**, as perl's do: in `(0, map {
$_ * 2 } @a, 9)` the 9 is doubled too. Brackets round the whole end
it: `(0, (map { $_ * 2 } @a), 9)`.

The statement under a `for` is what may stand before an `if`: `say`,
`print`, an assignment, a step, `push` and its kin, a call. Not
`last`, `next` or `return` (to perl they would leave the `for`'s own
loop), not a `my`, and no second modifier.

In a block:

- **no `return`**: in perl it ends the sub from a `map` block. And
  **no `last` or `next` to a loop outside the block**; one for a loop
  written inside the block is fine.
- **the block ends in an expression**, with no modifier; or in a
  `say` or a `print`, and is then worth `true`. The last statement
  may be two values joined by `or` or `and`. A list assignment has no
  value, and may not end one.
- **what comes first in it** may not be a string or a number with a
  comma after it, nor another `{`, and the block may not be empty:
  perl takes each of those for a hash, not a block. `map { ($_, 1)
  }` and `map { "x" . $_ }` are blocks.

`map` and `grep` may stand as statements, for what their blocks do.

**`map EXPR, LIST`** and **`grep EXPR, LIST`** are the block with that
one expression in it: `map lc, @words`, `grep defined, @a`, `grep
/x/, @lines`, `map +($_ * 2), @a`. A bracket first is refused, `map
($_ * 2), @a`, which perl takes for all of `map`'s arguments; and so is
`=>` after the expression: `map $_ => 1, @a` maps the list `(1, @a)` to
itself, to perl. Write `map { ($_ => 1) } @a`.

For "what a list may not do", below: a block is part of its `map` or
`grep`, so what the block changes, they change; and `grep` hands on
the things it was given, so what its list names, it names. `map`
gives copies.

### sort

`sort LIST` is the list in order, as strings are ordered (`cmp`):

    my @words = ("pear", "fig", "apple");
    say join " ", sort @words;                 # apple fig pear
    say join " ", sort 10, 9, 100;             # 10 100 9: as strings

Every value is made a string first, so an undef in the list is a
fault.

With a block, the block says the order. It is handed two of the
values, as **`$a`** and **`$b`**, and gives a number: below zero if
`$a` comes first, above if `$b` does, zero if neither.

    say join " ", sort { $a <=> $b } 10, 9, 100;            # 9 10 100
    say join " ", sort { $b <=> $a } 10, 9, 100;            # 100 10 9
    say join " ", sort { length($a) <=> length($b) or $a cmp $b } @words;
    my @top3 = (sort { $b <=> $a } @scores)[0 .. 2];

The sort is **stable**: values the block calls equal stay in the
order they were given. `reverse sort { ... } @a` is the other way
round.

`$a` and `$b` are like `$_`: copies, read-only, seen in the block
alone (not in a sub it calls: hand them over), never declared. A
`sort` inside a `sort`'s block has its own. `$a[0]` is still an
element of an array called `@a`.

The block is a block as `map`'s is: statements, and then an
expression, which is its value. No `return`, no `last` or `next` to a
loop outside it. Its value is a whole number, by the rule an index
has: a fraction is cut toward zero (so 0.5 is "equal", as in perl),
an undef or a string that is no number is a fault, and so is a number
outside 32 bits, which perl would wrap.

**The comparisons are perl's, pair for pair and in perl's order.** A
block that counts or prints, and one whose answers are no consistent
order, give here exactly what they give in perl: the runtime's sort
is perl's own merge. `sort { $n++; $a <=> $b } 5, 3, 8, 1, 9, 2, 7`
leaves 14 in `$n`, there and here.

Like `map` and `grep`, `sort` works its list out once and copies it,
freezes every array named in it while it runs, faults for an element
or a slice past the end of its array there, and is refused when its
block can change a variable its list names. It takes everything to
the end of the list it stands in, or the list in brackets hard
against the word, `sort(keys %h)`, which is the same thing; with a
blank before the bracket it is refused, for perl warns of it, and
what may come first in the brackets is what may come first after a
bare `sort`. Unlike them it is a list only: **where one value is
wanted, `sort` is refused** (perl gives undef there). After `return`
it is a list like any other.

Three things perl reads another way:

- **What comes first after `sort`** may not be a word that is not
  one of perl's own, nor a scalar: `sort by_num @a`, `sort
  f(@a)`, `sort $x, $y`. perl takes the word, with its brackets too,
  for the name of a sub to compare by, and `true` there for the
  string `true`. A `+` before it says a value is meant, and so does a
  block: `sort +f(@a)`, `sort { $a cmp $b } $x, $y`.
- **`@a = sort { ... } @a;`**, an array sorted into itself with a
  block, faults if the array holds an undef. perl sorts that in
  place, and in doing so drops any element that was never stored to,
  which is a difference between two undefs that the language does not
  keep. `my @s = sort { ... } @a; @a = @s;` says it.
- A list of one value does not run the block; but for the four blocks
  perl never runs at all, `$a <=> $b`, `$b <=> $a`, `$a cmp $b` and
  `$b cmp $a`, the one value is still looked at, as a comparison
  would look at it, since perl turns it to a number or a string
  anyway.

For "what a list may not do", below: `sort` hands on the things it
was given, so what its list names, it names.

### Arrays and subs

An array among a call's arguments flattens, like any list: with `my
@p = (3, 4);`, `area(@p)` is `area(3, 4)`. So how many arguments a
call has may only be known as the program runs, and the fault for too
few or too many comes then.

A sub may use the file's arrays, those declared at the top level
above it, and its own. A file's array is empty from the moment the
program starts, and its `my` does not empty it again (as a file's
variable).

**A last parameter may take every argument that is left**, as an
array of the sub's own:

    sub largest($first, @rest) {
        my $most = $first;
        for my $x (@rest) {
            $most = $x if $x > $most;
        }
        return $most;
    }
    say largest(3, 9, 4);        # 9

`@rest` is a copy: changing it changes nothing of the caller's. It
may be empty. `@` alone takes the arguments and names nothing. Such
a parameter is the last, and has no default. It is filled when its
turn comes, after the defaults before it have run.

### A sub that gives back a list

`return` takes a list, and so does a sub's last statement:

    sub divide($n, $d) {
        return (($n - $n % $d) / $d, $n % $d);
    }
    my ($q, $r) = divide(17, 5);         # 3 and 2

    sub evens(@v) {
        my @out;
        for my $x (@v) {
            push @out, $x if $x % 2 == 0;
        }
        return @out;
    }
    my @e = evens(1 .. 10);

A list after `return` is in brackets, unless it is one thing that is
a list already (`return @out;`, `return reverse @v;`). `return ();`
is `return;`.

**Where a list is wanted, a call is every value its sub returned**:
none, one or many. So calls go wherever a list goes: `my @r = f();`,
`(f(), g())`, `for my $x (f())`, `say f();`, `g(f())`, `(f())[0]`.
What comes back is a copy, as an array assigned is: the caller's
array and the sub's are two, and a loop over `f()` freezes nothing.

**Where one value is wanted, a sub that returns a list is a fault.**
In perl such a call gives something else each time: the count for an
array, the last for a list in brackets, a string for `reverse`. Here:

    sub all() { return @a; }
    my $n = all();           # fault: all returned a list where one
                             # value is wanted

`my ($first) = all();` takes the first, `my @r = all(); my $n = @r;`
the count, and `return scalar(@a);` returns the count. What counts is
how the `return` is written, not what it holds as the program runs:
an array, a list of two or more, a range, a slice, `(LIST) x N`,
`splice`, `reverse`, and `? :` or `|| && //` with one of those for
an arm, whichever arm is taken. `return (7);` and `return $x;` are
one value. `return f();` hands on whatever its own call wanted. And
a call for nothing, `all();` as a statement, faults for nothing.

### join and reverse

`join(SEP, LIST)` is the values of the list as one string, with SEP
between them:

    my @parts = ("a", "b", "c");
    say join(", ", @parts);          # a, b, c
    say join("", reverse(@parts));   # cba
    say join "-", 1 .. 4;            # 1-2-3-4

Each value is made a string as `.` makes one, so an undef is a fault;
SEP is one value (an array there is its count) and is made a string
even if nothing is joined. A list of none joins to `""`.

`reverse(LIST)` is the list, last first. It is a list, and only where
a list is wanted: `my $s = reverse("abc");` is refused, since perl's
`reverse` there is another function, which reverses the characters
of a string.

Both may be written without brackets, and then take everything to
the end of the list they stand in: `say join ",", reverse @a;`. With
brackets, nothing may index them: `(reverse(@a))[0]`, not
`reverse(@a)[0]`.

For "what a list may not do", below: `reverse` hands on the things
it was given, so what its list names, it names; and `join` reads its
separator last, so a later item may not change it.

**`scalar reverse LIST`**, with brackets or without, is the other thing
perl's `reverse` does: the list joined into one string, its characters
in the other order. `scalar reverse "abc"` is `cba`. The `scalar` is
needed: perl does it wherever one value is wanted, by where the
`reverse` stands, and the language wants that said. A list with
nothing in it is a fault, for perl reverses `$_` then.

### What a list may not do

perl's lists are rows of the variables themselves, not of their
values, so a change made after a list was begun shows through it: in
perl, with a sub `bump` that changes `$x`, `my @b = ($x, bump());`
has the *new* `$x`. Here a list is a row of values. So that the two
never differ:

**A later part of an expression or a list may not change what an
earlier part names.** What is named is an element, a slice, an array
or `$#a`, and a variable that is an item of a list. "Change" is by
assigning it, storing to it, or changing its size, there or in a sub
that is called, however deep. The compiler works that out over the
whole program, and refuses:

    say $a[0] + shift(@a);        # refused: shift changes @a
    my @b = ($x, bump());         # refused: bump changes $x
    push @a, $a[0], grow();       # refused, if grow changes @a
    my $r = [$x, ($x = 5)];       # refused: [ ] and { } are lists too

The message says to take the value into a `my` first, which says
which value is meant:

    my $first = $a[0];
    say $first + shift(@a);

`$a[0] + $a[1]`, `($x, $y) = ($y, $x)`, `@a = (@a, 1)` and `push @a,
@a` change nothing they name after naming it, and are as they look.

**`substr` of two or three arguments names its string** wherever a
variable that is an item of a list is named, and among the arguments of
a call: to perl it is the piece of the string itself there, read when
the piece is read, so `two(substr($s, 0, 2), change())` is refused when
`change` can change `$s`, and so is `for my $x (substr($s, 0, 2),
change())`. (In a plain list perl's `substr` is a value; the language
has one rule for it, and the refusal costs a `my`.)

## Hashes

A hash is values with names: each value is stored under a **key**,
which is a string.

    my %age = (ann => 31, bob => 27, cy => 44, dee => 19);
    say $age{bob};                 # 27
    $age{eve} = 52;                # a new key
    say scalar(%age);              # 5, how many keys

`%age` is the hash, and `$age{bob}` one **element** of it. A hash's
name is its own: `%x`, `@x` and `$x` are three variables, `$x{k}` is
an element of `%x` and `$x[0]` one of `@x`.

`my %h;` makes an empty one, and a `my` in a block, a loop or a sub a
new hash each time it is reached. `my %h = LIST;` and `%h = LIST;`
fill it from a list of keys and values by turns. **A key given twice
keeps its last value. A list with an odd number of values is a
fault**: perl warns, and gives the last key no value.

### `=>`, and a word that is a string

`=>` is a comma that makes a string of the word before it. `(ann =>
31)` is `("ann", 31)`. Any word will do, one of perl's own or the name
of one of the program's subs: `(if => 1, print => 2, total => 3)` has
the keys `if`, `print` and `total`, and calls nothing.

**The word and its `=>` are on one line.** Across the end of a line
perl still makes a string of most words, and of `v65` it makes the
character `A`; that is refused. A minus before the word is refused
too: `-bar => 1` is the key `-bar` to perl, so write `"-bar"`.

What stands before `=>` and is no word is an expression like any
other: `(1 => "one", $k => 2, "two words" => 3)`.

### Elements

Between the braces is the key. **One word alone there is that
string**: `$age{bob}`, `$h{if}`, `$h{ name }`, on one line with its
braces. Anything else is an expression, worked out and **made a string
as `.` makes one**: `$h{$k}`, `$h{"two words"}`, `$h{$i + 1}`. So the
keys `1`, `1.0` and `"1"` are one key, and `true` in brackets,
`$h{(true)}`, is the key `1`. An undef for a key is a fault, where
perl warns and uses the empty string; so is a whole Num from 10^15 up,
which prints two ways.

**Reading a key that is not there gives undef**, and makes nothing.
**Storing makes the key.** Every operator that works on a variable
works on an element, and makes its key first: `$count{$word}++`,
`$h{k} += 2`, `$h{k} .= "x"`, `$h{k} //= 0`. (`$h{k} &&= 1` makes the
key and stores nothing, as in perl.)

The braces are hard against the name, `$h{k}`: perl takes a blank
there. A comma in the braces is refused. `$h{a}{b}` and `$h{a}[0]` are
elements of what `$h{a}` holds, a reference: "References", below.

### exists and delete

`exists $h{k}` is true if the key is there, whatever its value: a key
may hold undef, and `exists` is how to tell that from no key.

`delete $h{k}` takes the key away, and gives the value it had, or
undef if there was none.

Both take brackets or go without. Without them, an operator that
binds tighter than a comparison may not follow, since perl would read
it into the argument: `exists $h{a} + 1` is refused, `exists($h{a}) +
1` is 1 or 2, and `exists $h{a} && exists $h{b}` reads as it looks.
Both are for a hash's element alone: perl's `exists` and `delete` of
an array's are not in the language.

### keys, values and how many

`keys %h` is the hash's keys, in a list, and `values %h` its values.
`%h` itself, where a list is wanted, is its keys and values by turns:
`my %copy = %h;`, `my @flat = %h;`, `total(%h)`.

Where one value is wanted, each of the three is **how many keys there
are**: `my $n = %h;`, `if (%h) { ... }`, `keys(%h) + 0`,
`scalar(%h)`. An empty hash is false.

`keys` and `values` take brackets or go without, by the rule `exists`
has.

**A hash keeps its keys in the order they were first stored** (D27).
A key stored again keeps its place; a key deleted and stored again is
last. `keys`, `values` and the hash in a list all go in that order.
**This is the one place a program may print what perl does not**:
perl's order is its own, and another every run. A program that is to
print the same under perl sorts:

    for my $name (sort keys %age) {
        say $name, " is ", $age{$name};
    }

### A loop over a hash

A hash may stand in the list of a `for`, a `map`, a `grep` or a
`sort`: by its `keys`, by its `values`, by itself (keys and values by
turns), by a slice or by an element.

    for my $name (sort keys %age) { say "$name is $age{$name}"; }
    my $total = 0;
    $total += $_ for values %age;
    my @adults = grep { $age{$_} >= 18 } sort keys %age;

**While a loop is over a hash's `values`, the hash itself, a slice or
an element of it, the hash is frozen**, as an array is: the block may
read it (`$h{k}`, `exists`, `keys`, how many), and a store to it, a new
key, a `delete` or an assignment to it, from the block or from a sub
the block calls, is the fault `a hash was changed while a foreach is
over it`. In perl such a loop walks the hash's own values, and a
change under it shows through, or reads what was freed. The freeze is
given back on every way out of the loop.

**A loop over `keys` freezes nothing**: the keys are copies, so this
is the loop that changes a hash as it goes.

    for my $k (sort keys %h) { delete $h{$k} if $h{$k} == 0; }

How many keys there are, `scalar(%h)` or `keys %h` where one value is
wanted, freezes nothing either; `%h` itself as the end of a range, `1
.. %h`, names the hash and does. A hash's element in a string is a
copy, and freezes nothing.

**An element or a slice in such a list, whose key is not there, is a
fault** (`a key that is not there in a foreach, where perl would make
it`): perl makes the key, with undef. So is a slice with such a key
among a call's arguments.

### Slices

`@h{K1, K2, ...}` is the values at those keys, in the order asked, in
a list; undef for a key that is not there, and no key is made.

    my ($x, $y) = @point{"x", "y"};
    my @some = @age{@names};

The `@` says a list comes out, and the braces say it is a hash:
`@h{...}` is a slice of `%h`, and `@h[...]` of the array `@h`. A slice
by one key is refused, as perl warns of it: write the element. Where
one value is wanted a slice is refused.

**A slice may be assigned to**, a hash's or an array's, as a statement:

    @h{"a", "b"} = (1, 2);
    @h{"a", "b"} = @h{"b", "a"};      # a swap
    @row[0, 1] = ("x", "y");

The right side is worked out first, then every key or index, then the
stores, a value for each in turn. **A target the list does not reach
is stored an undef**, which makes its key, or grows the array, all the
same. A slice is the one target of its assignment: beside others in
brackets, `($x, @h{...}) = ...`, it is refused, and so are `@h{...} +=
1` and its kin.

`delete @h{K1, K2}` takes each key away and gives what each held, in a
list.

### A hash as the last parameter

A sub's last parameter may be a hash, which takes the arguments that
are left as keys and values by turns:

    sub box($text, %opt) {
        my %o = (left => "[", right => "]", %opt);
        return $o{left} . $text . $o{right};
    }
    say box("a"), box("b", left => "<", right => ">");

It is a copy, filled when its turn comes. `%` alone takes them and
names nothing. **An odd number of arguments left for it is a fault**,
raised as the sub is entered, before any default runs; perl dies
there too. It has no default, and nothing follows it.

### A hash's element in a string

`"$h{name}"` and `"$h{$k}"` are the element, made a string as `.`
makes one (an undef is a fault, as everywhere). **The key is a word or
a scalar variable, hard against its braces**, and nothing else: to
perl what stands there is code, with quotes, calls and arithmetic, so
`"$h{'a b'}"`, `"$h{ a }"`, `"$h{1}"` and `"$h{$i + 1}"` are refused.
Take the value into a `my` first, or join the pieces with `.`.

After the closing brace `[`, `{`, and an arrow before one of them go
on through the reference the element holds ("References in a
string"), and `->` before `@` or `$` is refused unless it is one of the
postfix forms there; anything else is text: `"$h{a}::x"`,
`"$h{a}->x"`. A slice in a string, `"@h{...}"`, is refused: join it.
`"%h"` is text, as it is to perl.

### What a hash may not do

`map { $_ => 1 } @list` is refused, for the comma in the block (perl
has to guess whether those braces are a block or a hash): put the pair
in brackets, `map { ($_ => 1) } @list`.

Not in the language: `each`; `%h{...}`, a slice of keys and values;
`keys %h = N`; `length(%h)` and `defined(%h)`.

**A later part of an expression or a list may not change a hash that
an earlier part names**, as with an array: an element, `values` and
the hash itself name it, `keys` does not, and a store, a `delete` and
an assignment to the hash are changes. `say $h{a}, delete $h{a};` is
refused: take the value into a `my` first.

**The key or the index of an element that is stored to may not
change a variable that a concatenation on the right reads**: `$a[$i++]
= $i . "v";` and `$h{$k = "x"} = "$k-$k";` are refused. perl joins
such a string as it stores it, after the index is worked out, and
would read the changed variable. Take the string into a `my` first.

## References

A **reference** is a value that says where an array, a hash or a
scalar is (the scalar's, `\$x`, below). It
is how one container holds another, and how a sub is handed one
without a copy.

    my $point = { x => 3, y => 4 };        # a new hash
    my $row = [1, 2, 3];                   # a new array
    my @grid = ([1, 2], [3, 4]);           # an array of arrays
    say $point->{x}, $row->[2], $grid[1][0];   # 333

`[ LIST ]` makes a new array holding the list's values and gives a
reference to it; `{ LIST }` a new hash, made from keys and values by
turns as `my %h = LIST` makes one (a key given twice keeps its last
value, and **an odd number of values is a fault**). `\@a` and `\%h`
are references to the variable's own array or hash: a store through
the reference is a store to `@a`, and the other way round.

    my @list = (1, 2);
    my $r = \@list;
    $r->[2] = 3;
    say scalar(@list);                     # 3

### Elements through a reference

`EXPR->[I]` is an element of the array a reference points at, and
`EXPR->{K}` one of the hash, with the index or the key as `$a[I]` and
`$h{K}` have them (one word alone in the braces is that string). What
stands before the arrow is a scalar variable, an element, a call, `[ ]`
or `{ }`, or brackets round one value: `$r->[0]`, `$h{list}->[0]`,
`make()->{name}`, `[1, 2]->[1]`.

**Between two subscripts the arrow may be left out**: `$grid[1][0]` is
`$grid[1]->[0]`, `$h{a}{b}` is `$h{a}->{b}`, and `$r->[0]{name}` goes
two hops. After a variable it may not: `$r[0]` is an element of `@r`,
and `$r->[0]` one of what `$r` points at. The subscripts are hard
against each other, and the arrow against its bracket.

**Reading through what is not a reference is a fault**: through undef,
or an element or a key that is not there, `undef where a reference is
wanted`; through anything else, a number, a string, or a reference to
the other kind of container, `not a reference to an array` (or `to a
hash`). perl makes the container as it reads, in silence, the variable
included: after `my $r; my $x = $r->{a};` perl's `$r` is a hash. So
`if ($seen{$x}{$y})` faults where `$seen{$x}` was never stored, and is
written `if ($seen{$x} && $seen{$x}{$y})`. `exists` and `delete` read
through their chain too: `exists $h{a}{b}` faults if there is no
`$h{a}`.

**Storing through undef makes it**, as perl does: in `$h{a}{b} = 1`,
`$r->[0]++`, `$tree->{left}{count} += 1`, every hop on the way that is
undef or not there becomes a new array or hash, by the subscript after
it, and the variable at the head too if it holds undef. An array grows
to hold an index, as it does for `$a[I] = V`. A hop that holds
something else faults, an empty string and `false` included. Only a
variable or an element is made: `f()->[0] = 5` with `f` giving undef
faults, and so does `($r || $s)->[0] = 5`. A loop's variable, `$_`,
`$a` and `$b` hold a copy, so a store through one that holds undef
faults (perl's array would land in the list); through a parameter
that holds undef it is made, in the parameter, as in perl.

The order is an element's (D80): for `=` the right side, then the
chain from left to right, making as it goes, then the store; for every
other assigning operator and for `++` and `--`, the chain, then the
right side.

### The whole container through a reference

`EXPR->@*` is the whole array a reference points at, `EXPR->%*` the
whole hash, and `EXPR->$#*` the array's last index; with braces round
the reference, `@{ EXPR }`, `%{ EXPR }` and `$#{ EXPR }` are the same.
What may stand before the postfix forms is what may stand before an
arrow (a scalar variable, an element, a call, `[ ]`, `{ }`, brackets
round one value), and in the braces any expression of one value.

    my $people = [{name => "ann", age => 31}, {name => "bob", age => 27}];
    say scalar($people->@*);                        # 2
    for my $p (sort { $a->{age} <=> $b->{age} } @{$people}) {
        say $p->{name};                             # bob, ann
    }
    my %count = (x => [1, 2], y => [3]);
    push $count{y}->@*, 4;
    say join(",", sort keys %count), " ", $#{ $count{y} };   # x,y 1

Each stands wherever `@a`, `%h` and `$#a` stand, and is what they are
there: in a list its values (a hash's keys and values by turns); where
one value is wanted, its count, or the last index (`$r->@* + 1`, `if
($r->@*)`, `my $n = %{$h};`); copied by `my @c = $r->@*;`; the array of
`push`, `pop`, `shift`, `unshift` and `splice`, and the hash of `keys`,
`values` and `scalar`; in the list of a `for`, a `map`, a `grep` and a
`sort`; among a call's arguments; after `return`, where it is a list
(D18); and on the left of `=`: `$r->@* = (1, 2);`, `%{$h} = (a => 1);`,
and last among a list assignment's targets, `($x, $r->@*) = LIST;`.

**Without braces**, a scalar variable's name after the sigil, as
perl has them: `@$r` is `$r->@*`, `%$h` is `$h->%*`, `$#$r` is
`$r->$#*`, `$$s` is `$s->$*`, `$$r[0]` is `$r->[0]` and `$$h{k}` is
`$h->{k}` (the chain goes on after them, `$$r[0][1]`), and `@$r[0, 1]`
and `@$h{qw(a b)}` are the slices below. The name is the reference's
alone: `$$r[0]` is an element of the array `$r` points at, never the
scalar `$r[0]` points at. `$_` may be the name, `map { scalar @$_ }
@rows`, and so may `$a` and `$b` in a sort's block, `sort { $$a[0] <=>
$$b[0] } @rows`. After a value `%` is the modulus, `$n %$r`, to perl as
here. Refused: a blank before a subscript (`@$r [0]` is a slice to
perl); an arrow after (`@$r->[0]`); a third sigil, `@$$r` or `$$$r`;
`%$h{...}`; and `$$s` first after `say`, `print` or `printf` with a
value after it, `print $$s "a"`, which perl takes for a file handle
(write `print {$$s} ...` for that, or `$s->$*`).

**Slices**: `EXPR->@[I, J]` and `EXPR->@{K1, K2}`, read as `@a[...]` and
`@h{...}` are (a slice of one is allowed here, which perl does not warn
of), the one target of a list assignment (`$r->@[0, 1] = (5, 6);`), and
`delete $h->@{"a", "b"}`, which gives what it deleted.

**Reading through undef, or through what is not there, is a fault**, as
for an element: `undef where a reference is wanted`, or `not a
reference to an array` (to a hash). perl dies for some of these and
makes the container in silence for the others (a `for`, `keys`, `pop`,
a slice); here every read faults. So `for my $x (@{ $h{list} })` faults
where `$h{list}` was never stored: write `@{ $h{list} // [] }`.
**`push`, `unshift`, `splice`, an assignment to the whole and a slice
on the left make what they go through**, as perl does: `push
$h{$k}->@*, $v` makes the array the first time, and the hash element
that holds it. Only a variable or an element is made; a loop's
variable, `$_`, `$a` and `$b` holding undef fault, as for an element.
The order is perl's: `push` and `unshift` make the container before
their list is worked out; an assignment works its right side out
first, then the container, then stores.

**A loop over a container through a reference freezes it**, and every
container on the way to it, while the loop runs: `for my $x
($h->{list}->@*)` faults if anything stores to that array or to `%$h`,
by any name, from the block or a sub it calls. Not through `keys`,
which are copies, nor through a count: `for my $k (sort keys $h->%*) {
delete $h->{$k} }` is fine. The block may not assign a variable the
list reads through, nor `push` through it.

### A reference as a value

A reference is true and defined. **`==` and `!=` between two
references say whether they are one container**: `[] == []` is false,
`$r == $s` true when `$s` is a copy of `$r`. `ref EXPR` is `ARRAY` or
`HASH` for a reference, and the empty string for anything else, undef
too; it is a named unary operator, so `ref $r eq "ARRAY"` reads as it
looks, and `ref $r . "x"` is refused (perl takes the whole of it for
the argument).

**Anywhere else a number or a string is wanted, a reference is a
fault**: `a reference where a number is wanted`, `a reference where a
string is wanted`. That is arithmetic, `<` and `<=>`, `==` beside what
is not a reference, `.`, a string the reference stands in, `say`, a
hash's key, `x`, `length`, `++`, `join`, and `sort` with no block.
perl gives an address in each, which no program means.

**Copies are shallow.** `my @c = @rows;` copies the references, not
what they point at: `$c[0][0] = 9` changes `$rows[0][0]` too. `[@a]`
is a new array holding copies of `@a`'s values. `([0]) x 2` is one
reference twice.

**A `my` reached again is a new array or hash**, so a loop that takes
`\@row` of a `my @row` in its block gathers a new array each time
round, and a sub that returns `\%h` of its own `my %h` gives a new
hash each call.

A cycle, `$node->{self} = $node`, is fine: memory a program can no
longer reach is freed, whatever holds what.

### References in loops, sorts and subs

A loop's variable, `$_`, `$a`, `$b` and a parameter may hold a
reference, and an element through it is read and stored as through any
other:

    for my $row (@grid) { say $row->[0] }
    my @by_age = sort { $a->{age} <=> $b->{age} } @people;
    my @names = map { $_->{name} } @people;

**An element through a reference in the list of a `for`, a `map`, a
`grep` or a `sort` freezes every container on its way** while the loop
runs, as an array named there is frozen: `for my $x ($r->[0],
$r->[1]) { ... }` faults if the block stores to what `$r` points at,
by any name. perl walks the element itself there, and would show the
store, or a freed value. The block may not assign a variable the list
reads through, either.

### References to scalars

**`\$x`** is a reference to the scalar variable `$x`: a `my`, a
parameter, or a `catch`'s variable. **`$r->$*`** and **`${ $r }`** are
the scalar it points at, and stand wherever a scalar variable may:
read, the target of `=`, of every assigning operator and of `++` and
`--`, and a target of a list assignment.

    my $count = 0;
    my $r = \$count;
    $r->$* += 2;
    ${ $r }++;
    say $count;                   # 3
    sub bump($c) { $c->$* += 10; return; }
    bump(\$count);

Two references to one scalar are `==`. `ref` of one is `SCALAR`, or
`REF` when the scalar holds a reference now. **Reading through undef,
or through an element or a key that is not there, is a fault**, `undef
where a reference is wanted` (perl makes the scalar in silence for
`defined $$r`, in a loop's list and among a call's arguments, and dies
everywhere else); through anything else, `not a reference to a
scalar`. **A store makes the scalar** where its head is undef, as a
store through an element makes its hops: `my $r; $r->$* = 5;` leaves
`$r` a reference to a new scalar holding 5, and so does `$h{k}->$* =
5` for `$h{k}`. `=` works its right side out first and then makes the
scalar; the assigning operators and the steps make it first.

**A `my` that is reached again is a new variable**, to every
reference taken to it:

    my @cells;
    for my $i (1 .. 3) {
        my $v = $i * 10;
        push @cells, \$v;
    }
    say join(",", map { $_->$* } @cells);   # 10,20,30

A sub's `my` and its parameters are new at every call. The first part
of a C-style `for` is one variable for the whole loop, and a file's
variable is one from the start: a sub may take `\$x` before the `my`
that declares `$x` has run.

Not in the language: a reference to a loop's variable, to `$_`, `$a` or `$b`, which perl
makes the list's own element; `\$r->$*` and `\${ $r }`, where the
reference itself is the reference; and anything after the scalar
through a reference, `$r->$*->[0]` or `${ $r }->{k}`, which perl takes
through the reference the scalar holds: write `my $s = $r->$*;
$s->[0]`.

**The scalar through a reference is read where it stands**, as an
element through one is, and perl reads it when its operator runs: so
`say $$r + ($x = 5)` and `say ${ $r }, set($r)` are refused when the
later part can store to a scalar a reference reaches. A variable whose
reference is taken is read late, as any variable is: `$x + (${ $r } =
5)` is 10 here as in perl. **A loop over the scalar through a
reference, or over a scalar whose reference is taken, may not store to
a scalar a reference reaches** in its block, by any name, or in a sub
the block calls: perl's loop walks the scalar itself. A store through
an element or a whole container through a reference is allowed there.

### References in a string

In double quotes, `qq` and a heredoc, what an element through a
reference is outside a string it is inside one:

    my $user = {name => "Ada", langs => ["Perl", "C"]};
    say "$user->{name} writes $user->{langs}[0] and $user->{langs}->[1].";
    say "@{$user->{langs}} ($user->{langs}->$#* is the last index)";

- **A chain** after a scalar variable, or after an element of a named
  array or hash: `"$r->[0]"`, `"$r->{k}"`, `"$a[0][1]"`, `"$h{a}{b}"`,
  `"$r->[1]->[0]{k}"`. After a variable the arrow is written; between
  two subscripts it may be left out. **Each index is a whole number or
  a scalar variable and each key a word or a scalar variable**, as for
  a named array and hash, hard against its brackets.
- **After the chain, one postfix form**: `->@*`, the array's values
  with one space between each two; `->$#*`, its last index; `->$*`, the
  scalar; `->@[0, 1]` or `->@[0 .. 2]`, a slice, joined with a space.
- **In braces**, `"@{$r}"`, `"$#{$r}"` and `"${$s}"`, with blanks round
  what they hold if wanted, `"@{ $r->[1] }"`: what stands in them is a
  scalar variable, with its subscripts or without, hard together.
- **Without braces**, as outside a string: `"@$r"`, `"@$r[0, 1]"`,
  `"$#$r"`, `"$$s"`, and `"$$r[0]"`, `"$$h{k}"` with the chain going on
  after them, `"$$r[0]{k}"`. `"@$h{...}"`, a hash's slice, is refused,
  as `"$h->@{...}"` is.

Each is made a string where it stands, as `.` makes one, and the
string is one value, made before anything after it in the statement
runs, as every interpolated string is. **Reading through undef, or
through an element or a key that is not there, is a fault**, as it is
outside a string: `"$seen->{$k}{x}"` faults when `$seen->{$k}` was
never stored. An element that holds a reference is a fault too, `a
reference where a string is wanted`, where perl prints an address.

**Where a chain ends.** To perl it goes on while `[`, `{`, or an arrow
before one of them, stands hard after it, and the language takes each
such subscript as part of the chain. What else follows is text:
`"$r->[0] [1]"`, `"$r->[0]->x"`, `"$r->[0]::x"`, `"$r->[0]."`. An arrow
before `@` or `$` that is not one of the postfix forms is refused
(`"$r->[0]->@x"` is text and the array `@x` to perl): write `\->`.
**After a postfix form or the braces nothing may be subscripted**:
`"$r->@*[0]"` is text to perl and `"@{$r}[0]"` a slice, so a `[`, a
`{`, or an arrow before one of `[ { @ $` hard after either is refused.

Mind `qq<...>`: the `>` of an arrow ends it, to perl, so `qq<$r->[0]>`
does not compile; take another bracket.

### What references may not do, and what is to come

Not in the language: a subscript after
the braces, `@{$r}[0]`, `${$r}[0]`, `%{$h}{...}` (perl reads on, past a
blank too), and after a postfix form, `$r->@*[0]`, which perl does not
compile: the slice is `$r->@[0]`. The key-and-value slices,
`$h->%{...}`. A word alone in the braces, `@{name}`, which is `@name`
to perl, and `{` first in them. `defined` and `length` of a whole
container, as of `@a`. `\` before a dereference (a list of references
to each element, to perl). A reference to an element, `\$a[0]`, `\$h{k}`, and
`\` before a list or a slice. `{ LIST }` first after `say` or `print`,
or first inside their brackets (perl takes it for a block): write
`+{ ... }`; and so first in a hash's key, `$h{{ ... }->{k}}`, and
first in the brackets, however many, hard after `sort`, `say`, `print`
or `printf`, `sort(({ ... }->{k}), 1)`, where perl guesses: there a
brace is a new hash only when `}` is next or a word, a whole number or
a string and `=>` or a comma begin it, `$h{{ k => 1 }->{k}}`, and
anything else perl does not compile. A block that begins with a word, a string or a
number and a comma, which perl guesses to be a hash.

**The items of `[ LIST ]` and `{ LIST }` are a list's**: a later item
may not change what an earlier one names, `[$x, bump()]` being refused
when `bump` changes `$x`, since perl copies the items when the
container is made, after every one is worked out.

**A later part of an expression or a list may not change what a
reference reaches, when an earlier part reads through one**, as for an
array: `say $r->[0], bump($r);` is refused when `bump`, or anything it
calls, stores through any reference at all, since perl reads the
element after the store. A variable whose reference is taken anywhere
in the program counts as reached by every reference. A store through a
chain also changes the variable it starts from, since a hop that is
undef is made in it: `my @l = ($r, ($r->[0] = 1));` is refused. Take
the value into a `my` first.

**An index or a key in a chain may not change what holds the container
it is an index of**: `$v->{f()}` is refused when `f`, or anything it
calls, assigns `$v`; `$a[0][f()]` when it changes `@a`; and
`$r->[0][f()]`, or a chain that starts from an element, when it stores
through any reference. perl takes each container before it works out
the index after it, and keeps no hold on it, so an index that lets go
of it leaves perl reading undef from a container that is gone, or dying
with `Modification of a read-only value attempted`, where the language
would read or store what it took (D246). Work the index out first, into
a `my`.

In a string: code, `"@{[ ... ]}"`, `"${\ ... }"`; anything but a
scalar variable and its subscripts in the braces; a slice of a hash through a reference,
`"$r->@{...}"` ("References in a string").

## Subs with no name

**`sub (PARAMETERS) { ... }`** and **`sub { ... }`**, where a value may
begin, are a sub with no name: its value is a reference to the sub. Its
body is a sub's, by the rules of a named one: a signature with its
defaults, or none, and then it takes any arguments and sees none;
`return`; the value of its last statement. It may stand anywhere a value
may: in a sub, a block, a loop, another sub with no name, a list, a
hash's value, a `return`.

    my $add = sub ($x, $y) { $x + $y };
    say $add->(1, 2);
    my %dispatch = (inc => sub ($n) { $n + 1 }, dec => sub ($n) { $n - 1 });
    say $dispatch{inc}(5);

**A call through a reference** is `EXPR->(ARGUMENTS)`, by the rules of
a call by name: a wrong number of arguments is a fault, after they have
all been worked out; an array among them flattens; the call's context is
handed on, so a sub that returns a list to a call for one value is the
fault `an anonymous sub returned a list where one value is wanted`.
**Its arguments are worked out first, and then what stands before the
arrow**, as perl has it: `$fs[$i]->($i = 1)` calls `$fs[1]`. After a
subscript, or after the brackets of another such call, the arrow may be
left out: `$h{add}(1, 2)`, `$f->(1)(2)`, and `$f->()[0]` is an element
of what the call gives. **Calling undef is the fault `undef where a
reference is wanted`, and calling anything else that is not a sub's
reference `not a reference to a sub`.**

**`\&name`** is a reference to one of the program's named subs, the
same value each time. **`__SUB__`**, in a sub with no name, is that
sub's own reference, for a sub that calls itself:

    my $fact = sub ($n) { return $n <= 1 ? 1 : $n * __SUB__->($n - 1) };

**A sub's reference is a reference** ("A reference as a value"): true,
defined, `==` and `!=` to another by identity, `ref` gives `CODE`, and a
fault wherever else a number or a string is wanted. A sub with no name
gives a new reference each time it is reached if it uses any variable
from outside it, a file's variable too; otherwise it is one reference
for the whole run, as perl has it.

### Closures

**A sub with no name may use every variable in scope where it is
written, and uses the variable, not its value**: it reads it when it
runs, and a store from it is a store to the variable.

    my $n = 0;
    my $count = sub { return ++$n };
    $count->();
    say $n;         # 1

**A `my` reached again is a new variable**, so each sub made in a loop,
or in a call of a sub, has its own:

    sub counter() { my $c = 0; return sub { return $c++ } }
    my @subs;
    for my $i (1 .. 3) { push @subs, sub { $i * 10 } }    # 10, 20, 30

and one made in a C-style `for` shares the loop's one variable, which is
3 once the loop `for (my $i = 0; $i < 3; $i++)` has run. What a sub
uses lives as long as the sub does; a sub that holds the variable that
holds it is freed like any other cycle.

**A sub that takes a loop's variable takes a copy of it, and every
array and hash the loop froze stays frozen for good** from the moment
the sub is made: a later store to one is the fault `an array was changed
while a foreach is over it`. To perl the variable is the array's own
element, and the sub would see the store. The loop's variable is still
read-only, in every sub written in the loop. A loop whose list names a
scalar variable anywhere, `for my $x ($p, $q)`, or `1 .. $n`, or
`$r->@*`, or reads through a reference to a scalar, may not have its
variable taken: a scalar has no freeze. `my $y = $x;` in the block, and
the sub taking `$y`, says it, and freezes nothing.

**`$_`, `$a` and `$b` are not seen inside a sub with no name**: to perl
each is a global, read when the sub runs, not the value its `for`,
`map`, `grep` or `sort` had. Take the value into a `my` first.

### What a call through a reference may change

The compiler cannot tell which sub a reference will hold, so **a call
through a reference is, to every rule about what a call may change or
give back, a call of any sub a reference can be to**: every sub with no
name in the program, and every named sub with a `\&name` somewhere.
`my @l = ($x, $f->());` is refused if any of them may store to `$x`, and
the arguments of a call are built as one list (and a variable among
them copied as it is met) if any of them may return a list.

### What subs with no name may not do

Not in the language: `&$f(...)`, `&{$f}(...)`, `&name`, `$f->&*`, perl's
older ways of calling (call by name with brackets, or through an arrow);
`$f(...)`, which is not perl's; `sort $f LIST` (a block says it); `last`
and `next` out of a sub with no name, which leave the loop of whatever
called it, to perl, with a warning; a prototype or an attribute; `@_`
and `wantarray`; a named sub inside one. `\&name` before `->`, `(`, `[`
or `{`, which perl takes for a call: `(\&name)->(...)` says it. `my $f =
sub { $f->() };`, where the sub would use a `$f` not yet declared: `my
$f; $f = sub { ... };`, or `__SUB__`. `__SUB__` outside a sub with no
name. Not yet: `state` and `my sub`.

## Classes

**`class NAME { DECLARATIONS }`**, at the top level of the file, declares
a class, and **`class NAME :isa(PARENT) { ... }`** one below a parent
declared above it. A class may be used above its declaration: every class
is made before the program's first statement runs. A program that
declares a class says **`use experimental 'class';`** among its pragmas,
as perl 5.42 needs.

    use v5.42;
    use experimental 'class';

    class Point {
        field $x :param :reader = 0;
        field $y :param :reader = 0;
        method plus($o) { Point->new(x => $x + $o->x, y => $y + $o->y) }
        method show { "($x, $y)" }
    }
    say Point->new(x => 1)->plus(Point->new(y => 2))->show;    # (1, 2)

A class's name is a word, or words joined by `::`, each beginning with a
capital letter; not `Object`, `Role` or `Class`, which the language
holds for itself; not one of perl's own names or a package perl has loaded
by the end of the pragmas (`Carp`, `IO`, `UNIVERSAL` and the rest); not
a name perl gives as a reftype (`ARRAY`, `HASH`, `CODE`, `SCALAR`, `REF`,
`OBJECT` and the rest), since perl's `isa` is true of such a name for
any object of that reftype, whatever its class, so `$o isa OBJECT` is
true of every object; not the name of a sub of the program's; and
declared once. `$o isa ARRAY` is refused for the same reason: `ref` or
`reftype` says it.

**A class's block holds declarations, and nothing else**: `field`,
`method`, `my method` and `ADJUST`. To perl a class's block is code that
runs where it stands, so a `my` in it is undef for a method called before
then; here there is no `my`, no statement, no `sub` and no pragma in it.

### Fields

**`field $x`, `field @a` and `field %h`** declare the variables every
object of the class has a copy of. A default, `field $n = 1;`, is worked
out for each new object; an array's or a hash's is a list (an odd number
of values for a hash is a fault). **A field is seen from its declaration
on**, in the methods, `ADJUST` blocks and defaults below it in its own
class, and in no other class: a subclass may declare a field of the same
name, which is another. A default may read the fields above it; it may
not name `$self`.

**`:param`** makes a scalar field an argument of `new`, by its own name
or by `:param(NAME)`. A default with `=` is used when the argument is not
given, with `//=` also when it is undef, and with `||=` when it is false;
a parameter with no default must be given. **`:reader`** makes a method
that gives a copy of the field, of the field's name or `:reader(NAME)`;
the reader of an array or a hash gives a list, so where one value is
wanted it is the fault `P->a returned a list where one value is wanted`,
where perl gives the count. **`:writer`** on a scalar field makes
`set_x`, or `:writer(NAME)`, which stores its one argument and gives the
object back. An attribute is written hard against its colon, its
argument in brackets hard against it, and once.

**A field is a container**: a loop over a field's array or hash freezes
it, as over any array or hash, and a method that changes it from the loop
is the fault `an array was changed while a foreach is over it`; `\@a`,
`\%h` and `\$x` of a field are references to the object's own, and `\$x`
of a scalar field is the same reference for the object's whole life.

### Methods

**`method NAME (SIGNATURE) { ... }`**, or `method NAME { ... }` with no
signature, which takes any number of arguments and sees none, is a sub
of the class: every rule of a sub holds, its count of arguments (the
object not counted), `return`, the value of its last statement, a list
or not. An empty method with no signature, `method m { }`, is the
object to perl where a list is wanted, and so a fault there; for
nothing and for one value it is as for a sub. **`$self`** is the object, and read-only; it may not be declared
again, as a parameter, a `my` or a field, and no `my` or parameter may
take a field's name. A method may be named for most of perl's own words
(`method keys`, `method length`), but not `new`, `isa`, `can`, `DOES`,
`VERSION`, `DESTROY`, `AUTOLOAD`, `import`, `unimport`, a special block
(`BEGIN`, `END` and the rest), a function `use v5.42` brings in (`floor`,
`trim`, `blessed` and the rest), a file handle, `_` or `SIG` (perl keeps
those names in `main`, and the class never has the method), nor for a
class: perl gives each of those a meaning of its own. A method's name is given once
in its class, readers and writers counted.

**`my method NAME ...`** is a method seen only in its class, called as
**`$self->&NAME(...)`**, below its declaration, on `$self` alone, with no
dispatch. It is not named for one of perl's words. **It is not seen in
its own body**: perl 5.42 dies there, `Undefined subroutine`, so a
method that calls itself is a `method`.

**An empty method with no signature, `method hook { }`, has no list to
give**: called for nothing it does nothing, and where one value is
wanted it is undef, but where a list is wanted perl gives the object
and the arguments back, and the language faults, `P->hook is an empty
method with no signature, called where a list is wanted`. `method
hook() { }` and `method hook { return }` give nothing.

**`ADJUST { ... }`** runs as each object is made, after every field of
it; it sees `$self` and the fields above it, and `return` leaves it.

**A sub of the program's is called from a class by its whole name,
`main::helper(...)`**: to perl a bare `helper(...)` in a class is the
class's own `P::helper`, and dies; here it is refused.

### Making an object

**`NAME->new(NAME => VALUE, ...)`** makes an object of a class, and
**`__CLASS__->new(...)`**, in a method, an `ADJUST` block or a default,
one of the object's own class. `new` is called on a class's name and on
nothing else. **Its arguments are looked at before anything is made**: an
odd number of them, a name that is no parameter of the class or of a
parent, a name given twice, and a parameter with no default not given,
are each a fault, `P->new was given x twice` and its kin.

**Construction is two passes, as perl has it**: every field of every
class, the root's first and each class's in order, and only then every
`ADJUST` block, the root's first. Each argument is copied at its field's
turn, after the defaults above it have run, as perl copies it:

    my $v = "old";
    sub change() { $v = "new"; return 1 }
    class Late { field $w = main::change(); field $got :param :reader; }
    say Late->new(got => $v)->got;      # new

**`__CLASS__`** alone is the name of the object's own class.

### Class methods

**`sub NAME (SIGNATURE) { ... }` in a class's block is a class method**,
called on a class's name, **`P->NAME(...)`**, with that name handed to it
first, as a string: its first parameter is the class it was called on.
A subclass that has no class method of the name answers with its
parent's, and the parent's is handed the subclass's name, so a
constructor of one's own makes an object of whatever class it was
called on:

    class Shape {
        field $name :param :reader;
        sub named ($class, $name) { return $class->new(name => $name) }
    }
    class Square :isa(Shape) { }
    say ref Square->named("sq");      # Square

**On its first parameter a class method may call `new` and other class
methods, `$class->new(...)` and `$class->kind`**, which reach the class
the parameter names, found as the program runs; and in a method,
**`__CLASS__->kind`** calls the class method of the object's own class.
That parameter is read-only, and nothing else that holds a class's name
can be called on: `my $c = $class; $c->new` is refused. A class method
sees no field, no `$self` and no `__CLASS__`, as perl has it. It is called
on a class and on nothing else: `$obj->kind` is refused (perl would hand
it the object), and so is `P->m` of a method `m` (perl dies). So **a name
is a method or a class method in the whole program, never both**. A class
method is named as a method may be and also as a sub of the program may
be: not for one of perl's words (`sub length` is refused, as perl warns
of an ambiguous call wherever the class says `length`). A class that has
no class method a call reaches is a fault, `the class has no class method
NAME`, where perl dies.

### Calling a method

**`EXPR->NAME(ARGUMENTS)`**, or `EXPR->NAME` with none, calls the
method its object's class has for the name, its own or its parent's.
The object is worked out first, then the arguments, and **the object is
read when the call is made**, as an argument that is a variable is:
`$o->m(($o = P->new) ? 1 : 0)` calls the new object's method. A blank
before the bracket is refused. **`$self->SUPER::NAME(...)`** calls the
method of the parent of the class it is written in, whatever the object.
Calling a method on undef is the fault `undef where an object is wanted`,
on anything that is no object `not an object`, and on an object whose
class has no such method `an object of P has no method m`.

**A method call is, to every rule about what a call may change or give
back, a call of every method of its name**, in any class: so `my @l = ($x,
$o->m);` is refused if any method called `m` may store to `$x`, and a
call's arguments are built as one list if any method of a name among them
may return a list. **`NAME->new` is a call of every field's default and
`ADJUST` block of the class and its parents**, and `__CLASS__->new` of
every class below too: a `new` among the pieces of a row of dots is
refused where an `ADJUST` may change what an earlier piece reads. A reader
reads its field, and a writer stores to it.

### Objects

**An object is a reference**: true, defined, `==` and `!=` to another by
identity; `ref` and `blessed` give its class's name and `reftype` gives
`OBJECT` (`blessed` gives undef for anything else, `reftype` the kind of
a reference, or undef); and wherever else a number or a string is wanted,
printing and a hash's key among them, the fault `a reference where a
string is wanted`, where perl uses its address. **`refaddr($r)`** gives
that address as a whole number, for any reference, and undef for what is
no reference: two references give one number exactly when `==` is true of
them, so it serves as a key for a set of objects; the number is the
machine's, and changes from run to run, as perl's does. **`EXPR isa NAME`** is
true for an object of the class or a class below it, and false for
anything else; NAME is a class of the program's. It binds as perl has
it, more loosely than arithmetic and `.`, so brackets go round it before
one of those, `($o isa A) + 1`, and beside `<`, `>`, `<=`, `>=`, `lt`,
`gt`, `le` or `ge`, where perl compiles neither `$o isa A < 2` nor `2 <
$o isa A`; `==`, `&&`, `? :` and what is looser follow it bare. `die`
throws an object as itself, and a `catch` has it.

    class Err { field $msg :param :reader; }
    try { die Err->new(msg => "boom") } catch ($e) { say $e->msg if $e isa Err }

### What classes may not do, and what is to come

Not in the language: a class's block with anything but declarations;
`$obj->new` and `ref($self)->new` (`__CLASS__->new` says it); a method
called on the class's name, `P->m`, and a class method on an object; a
method or a class named by what a value holds, `$o->$name`, and
`$class->new` on any variable but a class method's first parameter;
`$class->SUPER::m`; `P::m($obj)`; `$o->A::m`;
`next::method`; `isa`, `can`, `DOES` and `VERSION` as methods (the `isa`
operator says the first); `method m;` with no block in a class (a role's
says it); `\$self`; `bless`, `@ISA` and `package` as classes. Not yet:
`class NAME;` with no block, and a class's version.

### Representations

An object of a class as perl 5.42 has it is an `OBJECT`, its fields
reached by its methods alone. **A class may instead name a
representation**, and then each of its objects *is* a scalar, an array,
a hash or a sub, which its methods read and change through `$self` as
any reference:

    class Stack :repr(ARRAY) {
        method push (@items) { push @$self, @items; return }
        method pop () { return pop @$self }
        method peek () { return $self->[-1] }
    }
    my $stack = Stack->new(1, 2, 3);
    $stack->push(4);
    say $stack->pop, $stack->peek;    # 43

The four are named as `reftype` names them: `:repr(SCALAR)`,
`:repr(ARRAY)`, `:repr(HASH)` and `:repr(CODE)`. **`new` copies what it
is given**: a `SCALAR`'s one value, an `ARRAY`'s list, a `HASH`'s keys
and values by turns; so writing to the object writes to nothing of the
caller's. A `CODE`'s `new` takes one code reference and holds it; the
code given is never changed, and a call through the object, `$self->()`,
is a call of that code (in it, `__SUB__` is the code given). Then every
`ADJUST` runs, the root class's first, each seeing the object made.

    class Record :repr(HASH) {
        method get ($key) { return $self->{$key} }
    }
    class User :isa(Record) {
        ADJUST { die "no name\n" unless exists $self->{name} }
    }
    say User->new(name => "Ada")->get("name");    # Ada

perl 5.42's `class` has no representations, so what such a class means
is what the referee says (D338): the class written as the package of
blessed references it is, which perl runs. Perl has meant this since
5.000, as `bless [@items], 'Stack'`; `class` only gives it a spelling.

`ref` of the object is its class's name; `reftype` what it is, `SCALAR`
(or `REF` while it holds a reference), `ARRAY`, `HASH` or `CODE`;
`blessed`, `isa`, `__CLASS__` and `__CLASS__->new` as for any object.
The class is the object's own: a copy of its contents, `[@$self]`, is a
plain array.

**Faults**: a `SCALAR`'s or a `CODE`'s `new` given other than one value,
a `CODE`'s given what is not code, a `HASH`'s given an odd number of
values, a key twice, or a key that is undef or a reference; each before
any `ADJUST` runs. **Refused**: another name in `:repr(...)`, `STR`,
`INT` or `NUM` among them (perl cannot tell a string's scalar from a
number's, and that is a type's work); `:repr` beside `:isa` (a subclass
has its parent's representation, and a class with one is no subclass of
a class without); a `field` or `:does` in such a class or a subclass of
it; and `sub :isa(Class) () { ... }`, which perl refuses too.
`BUILDARGS` and its kin, hooks into the construction, are not in the
language until a program needs one (D340).

## Modules and packages

A program may be several files: the main file, `something.pl`, and the
modules it uses, each a file whose name ends `.pm`. A module is found as
the program compiles, never as it runs, and the binary is one program.

    node bin/curlyc.ts -I lib -o shapes shapes.pl

    # shapes.pl
    use v5.42;
    use Geo::Point;
    use Util;
    say Util::twice(4);
    say Geo::Point->new(x => 3)->x;

    # lib/Util.pm
    use v5.42;
    package Util;
    my $calls = 0;
    sub twice($x) {
        $calls++;
        return $x * 2;
    }

**`use Name;`** names a file of the program's own: `use Geo::Point;` is
`Geo/Point.pm` under the first directory given with `-I` that has it,
in the order given. No directory is looked in unless it is named, as
perl looks in none of the program's own without `-I`. Every part of the
name begins with a capital letter. The line stands at the top of the
file, after `use v5.42;` and among the pragmas. A version after the
name is refused.

**An import** is a sub of a module called by its bare name. The module
marks the sub, and the file that uses the module lists it:

    # lib/Test.pm
    use v5.42;
    package Test;
    my $count = 0;
    sub ok :export ($test, $name) {
        $count++;
        say $test ? "ok" : "not ok", " $count - $name";
        return $test;
    }
    sub is :export ($got, $want, $name) {
        return ok($got eq $want, $name);
    }

    # main.pl
    use v5.42;
    use Test qw(ok is);
    ok(1, "one");
    is("a", "a", "two");

The list is `qw(...)` or plain strings, `use Test 'ok', 'is';`, in
brackets or not. `use Test;` and `use Test ();` import nothing, and
`Test::ok(...)` names the sub from any file that uses `Test`, imported
or not. An import lasts from its `use` to the end of the file, in every
package block and every class of it, methods included. It belongs to
that file alone: a file that uses this one does not get it, the sub is
not a sub of the using file's package, and it is not a method of a class
that calls it. `\&ok` is a reference to it. A class is never in a list:
a file names the classes of every file it uses.

`:export` is written hard against its colon, with a blank between it
and the signature: `sub ok :export($t)` is refused, since perl reads the
bracket as the attribute's argument. It marks a sub with a name, of the
package the module's file is named for: not a sub of the main file, of
a `package NAME { }` block, of a class or a role, and not a method.

Refused, each because perl would do something quiet with it: a name in
a list that its module does not mark; a sub, a class's sub or a method
whose name is one the file imports (perl takes it for a new body of the
import and makes no sub or method of it); one name imported from two
modules (perl takes the later); and a list that is not written out,
`use Test @names;`.

perl 5.42 does not have `:export` of its own. `t/oracle/importer.pm`
gives it to perl, and a program with an export is run as `perl
-It/oracle -Mimporter -Ilib main.pl`: there an import is a lexical sub,
by `builtin::export_lexically`.

**A module's file** is written as a program is: `use v5.42;` first,
then its pragmas and its own `use` lines, then statements, subs,
classes and roles. Its statements run once, when the first `use` of it
is reached and after those of the modules it uses itself: so every
module's statements have run before the main file's first. A module
used by two files, or twice by one, is loaded once. A last `1;` in a
module is taken and does nothing.

**A file's variables are its own.** A `my` at the top level of a file
is seen by that file's subs, classes and statements and by no other
file's. A variable of a module that none of its subs or methods names
ends when the module's statements end, and a file handle it held is
closed before the next `open`. (One it had read a line from is, after
that, the handle of "When a program stops": a `die` or a `warn` with no
newline is a fault while perl may or may not still name it, as for a
handle a block's end let go.)

**`package Name;`** makes every sub of the file a sub of `Name`. It
stands at the top, with the `use` lines, once in a file; in a module it
says the name the module is used by, and a module with a sub in it has
one. **`package Name { ... }`** stands anywhere at the top level of any
file and holds subs, and nothing else: they are subs of `Name`. A
package's name begins each part with a capital letter, is not `main`
and is not one of perl's own; it is declared once in the program, and
is not also a class's or a role's. No sub of a package has the name of a
class or a role of the program: in the package perl would call the sub
wherever the bare name stands before `->`. A package is a name for subs
and nothing more: it has no variables and no methods.

**A sub of a package is called by its whole name**, `Util::twice(4)`,
with its brackets, and `\&Util::twice` is a reference to it. Where the
call stands in the package itself, the bare name is enough: `twice(4)`
in `Util.pm`, or in a `package Util { ... }` block. A bare name is
always a sub of the package it stands in, so in a file with a package
line `main::f(...)` is refused, the file having no sub of `main`. In a
class a bare name is refused as before, and a sub of the file's package
is called by its whole name there. `Name->f` of a package is refused:
perl would hand the name over as the first argument.

**A file names what it uses.** The packages, classes and roles a file
may name are its own and those of the files it uses itself, with a `use`
line of its own: not those of a file that some other file happened to
load. And no module names a sub of the main file. A cycle of `use`
lines is refused. Together these mean that whatever a file's code can
reach by name has been loaded in full before any of that file runs,
which is what perl needs and does not check.

**`__PACKAGE__`** is the name of the package it stands in, a string
fixed as the program compiles: `main`, the file's package, a block's,
and in a class or a role the class's or the role's. `__PACKAGE__->m` is
refused; `__CLASS__` is the class of the object. At the top level of a
module that has no package line it is refused: perl compiles such a file
in the package of whichever `use` loads it first, so the name would be
another file's.

**A role's method keeps its file.** A role declared in one file and
done by a class of another reads its own file's variables, calls what
its own file uses, and names its own file and lines in a `die`. One
shape is refused: a class that does such a role after other fields, its
parent's or an earlier role's, where the role's code reads a variable of
the role's file. The roles perl loses the variable there. Name the role
first in `:does`, or read the variable through a sub of the role's
file.

**`use open ':std', ':encoding(UTF-8)';`** is said by every file of a
program or by none, and stands above a file's first `use` of a module.
Every other pragma is its own file's: a module with a class says `use
experimental 'class';` itself, and one with a character past ASCII
`use utf8;`.

**When a module's statements die**, and nothing catches it, the message
is perl's: the `die`'s own, and then two lines for each `use` on the way
in from the main file, innermost first,

    boom at lib/In.pm line 4.
    Compilation failed in require at lib/Out.pm line 3.
    BEGIN failed--compilation aborted at lib/Out.pm line 3.
    Compilation failed in require at main.pl line 2.
    BEGIN failed--compilation aborted at main.pl line 2.

and the program exits as for any uncaught `die`. A module's file is
named in a message as perl names it, the `-I` directory, a slash and the
module's path; so `-I` is written with no leading `./` and no trailing
slash, and not as `.`, which perl would spell another way.

**What a directory given with `-I` may not hold**, because perl would
load it in place of what the program means: a `Name.pmc` beside a
`Name.pm`; a directory named for a version of perl or a kind of machine
(`5.42.0`, `x86_64-linux`); and a file with the name of one perl's own
`use v5.42;` and the pragmas load (`strict.pm`, `open.pm`, `Carp.pm` and
the rest, and the few it looks for and does not find, such as
`Encode/ConfigLocal.pm`), whatever its case, or the `.pmc` of one. A
directory named with `-I` is there: one that is not is refused, where
perl passes over it. And a `use` inside a `use` goes 999 files deep and
no further, perl's own limit.

Not in the language: `Exporter` and its tags and package variables, a
list of imports that `use Name;` gives without being asked, perl's own
modules (`List::Util`, `POSIX`), `require`, `use lib`, and a
sub named `import` or `unimport`.

## Roles

perl 5.42 has no roles. A program with a role in it is refereed by perl
5.42 with Stevan's roles, the roles perl (`tools/perl-roles/`), and
prints what that perl prints. A role is a set of fields and methods that
classes take in whole:

    role Counter {
        field $count :param = 0;
        method bump { ++$count }
        method count { $count }
    }
    class Clicker :does(Counter) {
        field $label :param = "clicks";
    }
    my $c = Clicker->new(count => 10);
    $c->bump;
    say $c->count;                # 11

**`role NAME { ... }`** stands at the top level, as a class does, and its
block holds what a class's holds, `field`, `method`, `my method` and
`ADJUST`, and one thing more: **`method NAME;`**, a method the role
requires of whatever does it, its name alone, with no signature and no
attribute. A `sub` is not in a role's block: the roles perl leaves it out
of the classes that do the role. A role's name obeys a class's rules,
every part beginning with a capital letter, and a role and a class never
share a name; nothing else in the program may be named for a role, no
sub, method, reader, writer or `my method`.

**`:does(A, B)`** on a class or on a role names the roles it does, each
declared above it, in one attribute, a comma and one blank between the
names. A role that does roles gives what they give, its own methods over
theirs. A role reached by two paths, two roles that share a sub-role or a
role named beside its own sub-role, is taken once.

**What a class takes.** Every field, method, reader, writer, `my method`
and `ADJUST` of each role it does, and of their roles, as if written in
the class, with one difference: a role's fields are seen by the role's
own code alone, so the class's methods and the role's do not see each
other's fields, and a `my` in one may take the name of a field of the
other. A field's name, with its sigil, is once in a class and every role
it is made of; a parameter's name is once among the class, its parents
and all their roles. The class's own method is over a role's of the same
name, and a role's is over one the class inherits. Two roles that give
methods of one name are a conflict, which the class's own method of that
name resolves, and nothing else does: not a reader or a writer of the
class's, not an inherited method. A class's reader or writer beside a
role's method of its name is a conflict too. Each required method must be
met: by a method, a reader or a writer of the class, of a parent, or of
another of the roles; a `my method` or a class method meets none. A
class may not do a role that a parent of it does already, through any
role. Each of these is refused as the program compiles, with what perl
would have done.

**The order of construction** is still perl's two passes: every field,
then every `ADJUST`, class by class from the root. In the first, a class's
roles' fields come before its own, and a role's roles' before the role's;
in the second, a class's own `ADJUST` blocks come first, then its roles',
a role's before its roles'. So the two passes go through the roles in
opposite orders:

    role Y { field $y = note("Y.f"); ADJUST { note("Y") } }
    role X :does(Y) { field $x = note("X.f"); ADJUST { note("X") } }
    class C :does(X) { field $c = note("C.f"); ADJUST { note("C") } }
    C->new;                       # Y.f X.f C.f C X Y

A role's code is read where the role is written, against the file as it
stands there, whether or not a class does it: a `my` declared below a
role is not seen in it. In a role, `SUPER::` is not in the language, and a
call of the program's sub is written `main::NAME(...)`, as in a class.
`__CLASS__` is the object's class, and `__CLASS__->new` makes another;
a role knows nothing of the classes that do it, so its code calls no
class method of theirs. A `my method` of a role names no field: the roles
perl finds the field at its place in the role, which in a class is
another's.

**`EXPR does NAME`** is true of an object whose class, or a parent of it,
does the role, through its roles' roles too; false of undef; and a fault
for anything else, where the roles perl would take a string for a class's
name. NAME is a role's name, as written; `does` of a class's name, and
`isa` of a role's, are refused, being false whatever the object. `does`
stands in `isa`'s row, with its rules: `$o does R ? 1 : 0` and
`$o does R == 1` need no brackets, and `!$o does R` is refused. A role is
no class: `R->new` and `R->m` are refused, and no object is of a role.

Not in the language: `role NAME;` with no block and a role's version;
`->does(...)` and `->DOES(...)` (the operator says it); a role named by
what a value holds, `$o does $name`.

## die, try and catch

A program stops itself with `die`:

    die "usage: count FILE\n" unless $ok;

**`die LIST`** makes a message of its list, the values joined with
nothing between, each made a string as `.` makes one, and throws it.
If nothing catches it, the program writes the message to stderr,
after everything it printed, and exits with status 255.

If the message does not end in a newline, `die` adds where it was:
` at FILE line N.` and a newline, where FILE is the path the program
was compiled by and N the line the `die`'s statement is on:

    die "no such user";      # no such user at count.pl line 12.
    die "no such user\n";    # no such user

A message that is empty, from `die;`, `die "";`, `die false;` or an
empty array, is `Died`. An undef in the list is a fault, `undef where
a string is wanted`, and so is a whole number from 10^15 written as a
float, as everywhere a number is made a string.

**`die` given one value that is a reference throws the reference
itself**, and the `catch` gets the very container:

    try { die { code => 404, path => $path } }
    catch ($e) { say "not found: ", $e->{path} if $e->{code} == 404 }

Uncaught, perl writes the reference's address, so that is a fault, `a
reference where a string is wanted`; so is a reference among several
values of a `die`, or in a `warn`, which perl makes a string.

`die` is a value wherever a value may stand, with brackets or without:

    my $port = $opt{port} // die "no port\n";
    my $sign = $n > 0 ? "+" : $n < 0 ? "-" : die("zero\n");

It is never tested, and never the left operand of an operator:
`if (die ...)`, `say "x" if die ...;` and `die("a") . "b"` are refused,
since perl warns that none of them means what it looks like. Nor does
a word operator join it to a statement, but in the one shape that is
a statement's: `$ok or die "...";`, as under "A statement that is an
expression".

**Where the line goes into the message, the statement is on one
line.** perl's own idea of which line a statement is on is not always
the line it starts on: for a statement over several lines it may be a
later one, and for a `while`'s test it is the last statement the
loop's block ran. So a `die` whose message is not written to end in a
newline may not stand in a statement, a test, a loop's header or a
sub's default that is over more than one line, nor in the test of a
`while` or an `until`. A message written to end in a newline carries
no line, and may stand anywhere:

    die "the file ", $name,
        " is empty\n";       # fine: the last string ends in a newline

The last argument may also be a concatenation whose last piece ends in
a newline as written, or a `sprintf` whose format ends in one: perl
adds no line to either. A `join` is not looked into.

A `die` in a block, or in a sub, is in a statement of its own, and
only that statement's lines count.

`...` alone as a statement is a `die` with the message
`Unimplemented`: a sub not yet written can say so.

### try and catch

    try {
        my $n = parse($text);
        say "read $n";
    }
    catch ($e) {
        print "could not read it: $e";
    }

The first block runs. If a `die` happens in it, however deep in the
subs it calls, the rest of the block is left, and the second block
runs with `$e` holding the message, ` at FILE line N.` and all. If no
`die` happens, the second block doesn't run.

`$e` is the catch's own variable, new each time, and the block may
assign it. Any name will do but `$a`, `$b` and `$_`. Either block may
be empty: `catch ($e) { }` ignores what was thrown. A `try` is a
statement, and has a `catch` always; it is not a value, and takes no
label.

**Everything the block had open is put back**: a loop over an array
that the `die` left has ended, and the array may be changed again; a
`sort` or a `map` that it left is over. What the statement that died
had already done stays done, as in perl: a list assignment, `push`,
`splice` and `@a = LIST` change nothing when their list dies, but
`$h{k} .= f()` has made `$h{k}` before `f` dies, as every assigning
operator makes its element first.

`return` in a `try` or a `catch` returns from the sub, and `last` and
`next` go to their loop, as anywhere else. A `die` in a `catch` goes
to the `try` round this one, or out of the program, and `die $e`
throws the message again as it was.

A sub that ends in a `try` has no value, as a sub that ends in an `if`
has none: calling it for its value is the fault `f has no value`,
unless every way through it ends in a `return`.

**What a `try` catches is a `die`, and nothing else.** A fault, such
as `division by zero`, is not a `die`: it goes past every `try` and
stops the program, where perl would run the `catch` with its own
message. `finally` and `defer` are not in the language.

### warn, and stderr

**`warn LIST`** writes a message made as a `die`'s is to stderr, and
the program goes on; an empty message is `Warning: something's wrong`.
Its value is `true`.

    warn "skipping line $n\n" if $line eq "";

`say STDERR LIST;` and `print STDERR LIST;` print to stderr as `say`
and `print` print to stdout, and `printf STDERR FORMAT, LIST;` prints
what `sprintf` makes there. `STDOUT` may be written the same way, and
is where `say` goes anyway. The list is not in brackets of its own, and
the handle is not in brackets either: `printf STDOUT "%d\n", $n;`,
never `printf(STDOUT ...)`. What goes to stderr follows `say`'s rules
for characters past ASCII: it needs `use open`.

Each stream is what perl writes to it. When both go to one pipe or one
file, their order there is not perl's: a compiled program writes what
it had for stdout before each thing it writes to stderr, so the two are
in the order the program wrote them, and perl holds stdout back until
its buffer fills or the program ends (to a terminal, until a line
ends). The tests keep the two apart.

## The outside

A program reads its arguments, its environment and its stdin, and it
may say what status it exits with; and it reads and writes files
("Files", below).

### Reading stdin

**`<STDIN>`** reads stdin. Where one value is wanted it is the next
line, its newline kept (the last line of the input may have none), or
undef when no line is left, and undef every time after that:

    my $name = <STDIN>;
    chomp($name);
    say "hello, $name";

Where a list is wanted, it is every line that is left, read at once:
on the right of a list assignment, among a call's arguments, in the
list of a `for`, in a `map`'s block, after `say` and `print`, in
brackets before `x`. That is the split an array has between its count
and its elements, in the same places.

    my @lines = <STDIN>;
    say scalar(@lines), " lines";

To read a line at a time, test the line in a `while`:

    while (my $line = <STDIN>) {
        chomp($line);
        say length($line);
    }

There, and only there, the test is whether a line was read, not
whether it is true, as perl has it: a last line `0` with no newline is
read. A `<STDIN>` alone in a loop's test is refused (perl would store
the line in its own `$_`), and so is a line read in the test of
`until`, of a `for (;;)`, or of a loop modifier: write the `while`.
Anywhere else a line is tested as any string is, so the test of `if
(my $l = <STDIN>) { ... } else { ... }` is false for a line `0`.

perl warns that a line assigned can be `"0"` where it is the left
operand of `&&` or `||`, and an `if` or an `unless` with no `else` is
that to perl; so those are refused, and `//` with them:

    if (my $l = <STDIN>) { print $l }          # refused: no else
    print "more" if $l = <STDIN>;              # refused
    my $x = ($l = <STDIN>) || "nothing";       # refused

Read the line in a statement of its own and test it with `defined`.
With an `else` or an `elsif` after the block, in an `elsif`'s own test,
as the test of `? :`, under `!`, and on the right of `&&` and `||`,
perl says nothing and the line is tested as a string.

A line read may not stand beside a test that is a constant, `1 &&
<STDIN>`, `1 ? <STDIN> : 0`: perl folds the constant away as it
compiles and reads the line as if it stood alone, which in a loop's
test is the test above and on the right of an element is the other
order.

`chomp(my $line = <STDIN>);` reads and chomps in one statement, and
`chomp($line = <STDIN>);` does it to a variable declared before. Like
`chomp($line);` it has no value: a sub that ends in one gives nothing
back, and it is not the value of a `map`'s block.

A sub that gives `<STDIN>` back, `return <STDIN>;`, gives every line
that is left to a call that wants a list, and is a fault for one that
wants one value. Called for nothing, `lines();` as a statement, it
reads one line, as perl does.

**`eof(STDIN)`** is true when no line is left. It is written with its
brackets and `STDIN` in them.

A line is bytes. Without `use open ':std', ':encoding(UTF-8)';` each
byte is one character, so `é` read is two characters; with it, the
input is UTF-8, and what is not UTF-8, a surrogate, a noncharacter, or
a character cut short by the end of the input, is the fault
`malformed UTF-8 read`. A line read with its newline is a number where
a number is wanted, as perl has it.

Once a line has been read, the message a `die` or a `warn` makes for
itself names the handle and how many lines it has given, as perl's
does: `oops at prog.pl line 7, <STDIN> line 2.`

An element may be assigned a line, `$lines[$n] = <STDIN>;`, but not
when working out which element would read a line or call a sub: perl
works the element out first and reads after, which is the other way
round from every other assignment.

`readline`, `<>`, `<<>>`, a bareword handle such as `<FH>`, and a glob
such as `<*.txt>` are not in the language.

### @ARGV

**`@ARGV`** holds the program's arguments, each a string of its bytes,
one character to a byte. It is an array like any other, and the
program may change it: `my $first = shift @ARGV;`. A program does not
declare it, and may not declare an `@ARGV` of its own.

### %ENV

**`%ENV`** holds the environment, each name and value a string of its
bytes. It is read-only: a store, a `delete` or an assignment to it is
the fault `%ENV is read-only`. Its keys are in the order the
environment had them; sort them, as for any hash, before printing.

    my $home = $ENV{HOME} // "nowhere";

### exit

**`exit;`** and **`exit EXPR;`** end the program there, with status 0
or the low eight bits of the whole number given (`exit 256` is 0,
`exit -1` is 255), after what it printed. It is a statement, with an
`if` or `unless`:

    exit 1 unless @ARGV;

Its argument is a named unary operator's: `exit 1 + 1` exits 2, and an
operator that binds more loosely after it is refused, `exit $x || 1`;
write `exit($x || 1)`. A sign after it is the sign of its argument,
`exit -1`; `exit - 1` and `exit-1` are refused, as after `length`:
perl warns that they are ambiguous. A `try` does not catch an `exit`, and it leaves
from anywhere, a sub or a `sort`'s block too.

### Files

A file is read and written through a **file handle**, which is a value:
`open` puts one in a scalar variable.

    open(my $in, '<', 'names.txt') or die "cannot open names.txt: $!\n";
    while (my $line = <$in>) {
        chomp($line);
        say length($line);
    }
    close($in);

**`open(my $fh, MODE, PATH)`** has brackets and three arguments, always.
The first is `my $fh`, or a scalar variable declared before. MODE is one
of three string literals: `'<'` reads a file that is there, `'>'` writes
one, emptying it first, `'>>'` adds to its end, and both make a file that
is not there. PATH is one value, a string, the file's name (an array or
a line read there is refused: to perl it would be a list of names). `open` is worth 1, or
undef when the system refuses, and the variable holds a handle either
way. A variable that already holds a handle has that same handle opened
again, so every copy of it sees the new file. The handle is made, or
the variable looked at, before the name is worked out, as in perl: a
name that reads the variable finds a handle there. A name that could
change the variable, by an assignment, a sub it calls or a reference,
is refused: perl would open a handle that nothing holds any more.

The statement **`open(...) or die LIST;`** is the usual way to write it,
and `open(...) || die LIST;` says the same. It is any statement joined
to `die`, `return`, `last` or `next` by `or` or `and` (D260, D290):
`open(my $fh, '<', $path) or return;` and `open(...) or next;` too;
anything else after the `or` is refused, and an `if` says it: `if
(open(my $fh, '<', $path)) { ... } else { ... }`, `die "..." unless
open($fh, '<', $path);`. A `my` in `open` is the
statement's own, or stands in the test of an `if`, an `unless` or a
`while`; it does not stand under a modifier or inside another call.

**`$!`** is why the last `open` failed, in the system's words (`No such
file or directory`). It stands in a string, `"cannot open $path: $!"`,
or alone on the right of an assignment to a scalar variable, `my $why =
$!;`, and nowhere else: it is perl's own variable, which perl reads as
late as it reads any variable, so `say $!, f();` says what `f` left in
it. And it may be read only while the last `open` is one that failed: read after an `open`
that worked, or before any, or after a read met the end of its input, it
is the fault `$! where no open has just failed`, where perl gives
whatever was left there. It is a string; the number of the error is not
in the language.

**`<$fh>`** reads the handle in the scalar variable, and is `<STDIN>` in
every way: a line or undef where one value is wanted, every line that is
left where a list is, `while (my $line = <$fh>)` tested for whether a line
was read, and the same refusals. Only a scalar variable stands in the
angle brackets: for a handle in a hash or an array, take it into a `my`
first. **`eof($fh)`** is true when no line is left.

**`print $fh LIST;`**, `say $fh LIST;` and `printf $fh FORMAT, LIST;`
write to the handle: the variable, a blank, and the list, with no comma
after the handle and no brackets round the list. **`print { EXPR } LIST;`**
takes the handle from any one expression:

    open(my $out, '>', 'report.txt') or die "cannot write report.txt: $!\n";
    print $out "total ", $n, "\n";
    printf $out "%5.1f%%\n", $share;
    say { $log{out} } "done";
    close($out) or die "cannot close report.txt: $!\n";

The handle is worked out before the list, and the list may not change
what gave it: an item that assigns the handle's variable, changes the
array or hash it was an element of, or stores through a reference it
was reached by, is refused, itself or in a sub it calls (perl would
write to a handle that is no more, `print() on unopened filehandle`).
Take the handle into a `my` of its own first. `print $fh;` and `print $fh,
"x";` print the handle itself, to perl, and are faults here.

**`close($fh)`** writes what is not yet written and closes the file;
`close $fh;` is the same, as a statement. What a program writes reaches
its file when the handle is closed, or when the program ends, however it
ends; a handle that is dropped without `close` is closed for it. **But
a file you wrote through a handle you did not close cannot be opened
again, or measured, by the same program**: see below.

**A handle is a reference** (`ref` gives `GLOB`): it is copied, stored
in arrays and hashes, handed to subs and given back, captured by subs
with no name, and thrown by `die`. It is true, defined, and `==` to
another by identity; where a number or a string is wanted it is the
fault a reference is, since perl would write its address.

**Bytes and characters** are as stdin's and stdout's: without `use open
':std', ':encoding(UTF-8)';` each byte read is one character, and a
character past ASCII written is a fault; with it a file is UTF-8 both
ways, and a malformed or cut sequence read is the fault `malformed UTF-8
read`.

What is stricter than perl, each a fault as the program runs:

- **A file is not open twice when one of the two writes.** perl holds
  back what is written until there is enough of it, so a second handle on
  the file sees it late; here the second `open` is the fault `open of a
  file the program has open, one of the two for writing`. Close the
  first.
- **A file written through a handle that was dropped and never closed is
  not opened again, and its size is not asked.** A handle is dropped when
  nothing in the program can reach it any more: its `my`'s block has
  ended, the array that held it was emptied, the sub that opened it has
  returned. perl closes a handle when it frees it, and when that is is
  not something a program can count on: at once, usually; at the end of
  the block round the `if`, for `if (open(my $fh, '>', $name)) { ... }`;
  never, for a handle held by a structure that refers to itself. Until
  then what was printed is in perl's hands and not in the file, and a
  program that reads the file back gets what perl has let go of so far.
  So here the next `open` of that file, to read or to write, and `-s` and
  `-z` of it, are the fault `open of a file whose handle was dropped
  without close: perl may not have written it yet` (or `the size of
  ...`). **Close what you write**:

      sub logit($line) {
          open(my $fh, '>>', 'log.txt') or die "no log: $!\n";
          print $fh "$line\n";
          close($fh);          # without this, the second call is a fault
          return;
      }

  A handle for reading may be dropped freely. A file that has been
  unlinked is forgotten, and a new file of its name is a new file.
- **Only plain files open**: a directory, a device or a pipe is the fault
  `open of what is not a plain file`. A file's name holds no NUL and no
  character past ASCII.
- **A handle is used the way it was opened**: a read or `eof` of one that
  is closed or was opened to write, a write to one that is closed or was
  opened to read, and `close` of one that is not open are faults. perl
  warns of most, and of a second `close` says nothing.
- **A `die` or a `warn` with no newline at the end of its message, while
  a file is being read.** perl adds the handle and its line to such a
  message, `bad line at FILE line 9, <$in> line 3.`, for as long as the
  handle that was read last lives, and when a handle stops living is
  something only perl's counting of references knows. So once a line has
  been read from a file's handle, a message with no newline is a fault
  until that handle is closed, or another handle (stdin too) is read
  that has no line to name. End the message in a newline, or close the
  file first.

**An uncaught `die` exits with perl's status**, which is not always 255:
perl exits with the system's last error number when there is one, and an
`open` sets it, to 2 when a file is not there, and to 25 when the `open`
*worked* (perl asks whether the file is a terminal, and the answer no is
an error number too). A read that meets the end of its input sets it back
to 0. So `open(...) or die` of a file that is not there exits with 2, a
`die` after reading a file to its end with 255, and a `die` after an
`open` and no read to the end with 25, here as under perl.

Not in the language: `open` with two arguments, a mode with a layer or a
`+` in it, a bareword handle, pipes, `binmode`, `seek`, `tell`,
`readline`, `$/`, `$.`.

### Asking about a file

Eight tests ask about a file by its name: `-e` (it is there), `-f` (a
plain file), `-d` (a directory), `-s` (its size in bytes), `-z` (it is
empty), and `-r`, `-w`, `-x` (the program may read it, write it, run
it).

    say -e "notes.txt" ? "there" : "not there";
    say -s "notes.txt";                 # 6
    say "a directory" if -d ".";
    if (-s "notes.txt" > 3) { ... }

A test gives `1` when it holds, false when the file is there and it
does not, and undef when the file could not be asked about, most often
because it is not there; then `$!` says why. `-s` gives the size, a
whole number, and 0 for an empty file. The name is a string, as
`open`'s is; a test of a file handle is a fault.

A test is written hard against its letter and reads what follows as a
named operator does, up to a comparison: `-s $f > 3` compares the size,
and `-e "a" . "b"` asks about `ab`. **Its brackets do not end what it
reads.** To perl `-s($f) + 1` is the size of a file named by `$f + 1`,
so that is refused; put the brackets round the whole test, `(-s $f) +
1`. With nothing after it, before a `;`, a `)` or a `,`, a test is of
`$_`. Anywhere else write it out: `grep { -f $_ } @names`, `-s $_ > 3`.

Refused: a test of a test, `-f -e $name`, which to perl is two tests of
one file (write `-e $name && -f $name`); `-e _`; and perl's other
tests (`-l`, `-M` and the rest), `stat`, `chmod`, `chdir` and `glob`,
which are not in the language.

Two faults keep the language to what perl prints. **`-s` and `-z` of a
file the program has open for writing**: perl has not yet written
everything printed to it, and says a smaller size. `close` it first; a
handle that was dropped instead bars the file for the rest of the run
(see "Files"). The same for the
file the program's own output is going to. And **a test that fails, of
a name that ends in a newline**: a line read and not chomped, which
perl warns of.

### Removing, renaming, and directories

`unlink(NAME)` removes a file, `rename(OLD, NEW)` moves one,
`mkdir(NAME)` and `rmdir(NAME)` make and remove a directory. Each is
written with brackets and gives `1`, or `0` with `$!` saying why, and
each may stand as a statement alone.

    mkdir("logs") or die "no logs: $!\n";
    rename("notes.txt", "logs/notes.txt") or die "not moved: $!\n";
    say unlink("nope");                 # 0

`unlink` takes one name. perl's takes a list and gives how many it
removed; here that is a loop. It never removes a directory. `mkdir`
takes a mode as a second argument, a whole number from 0 to 0o7777;
a string is a fault, since perl would read `"0755"` as 755 in decimal.

A directory is read through a handle, as a file is. `opendir(my $dh,
NAME)` is written as `open` is, without the mode, and gives 1 or
undef. `readdir($dh)` gives the next name and undef after the last;
where a list is wanted it gives every name that is left.
`closedir($dh)` closes it.

    opendir(my $dh, "logs") or die "no logs: $!\n";
    my @names = sort grep { $_ ne "." && $_ ne ".." } readdir($dh);
    closedir($dh);

The names come in the system's order, with `.` and `..` among them, so
a program sorts them and skips those two. In a `while`'s test, `while
(my $name = readdir($dh))` runs until there are no more names, and
does not stop at a file called `0`: it is tested with `defined`, as a
line read is.

A handle is a file's or a directory's, not both at once: `opendir` of
a handle whose file is open is a fault, and so are `readdir` of a
file's handle and `<$dh>` of a directory's. A directory's handle that
nothing holds is closed for you.

A call here that fails sets the error that `$!` reads and that an
uncaught `die` exits with; one that works leaves it alone. So `$!` may
be read after any of them fails, as after an `open` that failed.

## Numbers and time

### int, abs and the float functions

`int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`, `hex` and `oct` are
perl's named unary operators, written as `length` is: with brackets or
without, and without them the argument is everything that binds more
tightly, so `sqrt 4 * 9` is 6. Each needs its argument written: perl's
`$_` is not in the language. A sign after the name with a blank before
it is refused, as perl warns that `abs - 5` is ambiguous. `atan2(Y, X)`
takes two, always in brackets.

`int` cuts toward zero, and gives an Int wherever perl gives an integer:

    say int(7.9);       # 7
    say int(-7.9);      # -7
    say int(1e17);      # 100000000000000000

A float from 2^63 up to 2^64 is a fault: perl's answer is an unsigned
integer, which the language does not have. A float of 2^64 or more, or
of -2^63 or less, stays a float, as perl keeps it. `abs` of an Int is
an Int (of -2^63 a fault, for the same reason), and of a float that is
a whole number below 2^53 an Int too; of any other float, and of a
string with a point and no exponent, it is a float:

    say abs(-3);           # 3
    say abs(-1e15);        # 1000000000000000
    say abs(-2 ** 60);     # 1.15292150460685e+18

`sqrt`, `sin`, `cos`, `exp`, `log` and `atan2` give a float, the C
library's, which is perl's too. `sqrt` of a number below zero and `log`
of zero or below are faults (perl dies); an answer too large is a
float overflow. A negative zero given to `atan2`, and a string that is
a zero with a minus given to any of the six, are faults: perl's answer
there turns on what was done with the zero before.

    say atan2(1, 1) * 4;   # 3.14159265358979
    say exp(1);            # 2.71828182845905

### hex and oct

`hex` and `oct` read their argument as a string, as `.` makes one, and
give an Int. `hex` takes an optional `0x` (or `x`, in either case) and
hex digits; `oct` takes blanks first, then `0x` and hex digits, `0b`
and binary ones, `0o` and octal ones, or octal digits alone. One `_`
may stand before the first digit or between two. No digits at all is
0. Anything else is a fault, where perl would warn or stop reading in
silence (`oct("755 ")` is 493 to perl), and so is an answer past
0xFFFFFFFF, which perl warns is not portable:

    say hex("ff");         # 255
    say oct("0b101");      # 5
    say oct("755");        # 493

### The bit operators

`&`, `|`, `^`, `<<`, `>>`, and `~` before a value, with `&=`, `|=`,
`^=`, `<<=` and `>>=`, work on numbers, as they do under `use v5.42`.
Each operand is a whole number by the rule `substr` has for a
position, cut toward zero, and is taken as its 64 bits, so `-1` is all
ones. The answer is perl's, an unsigned integer, and from 2^63 up a
fault, as the language has no unsigned integer:

    say 12 & 10;       # 8
    say -1 & 255;      # 255
    say -8 >> 1;       # 9223372036854775804
    say ~5;            # fault

A shift by a negative count shifts the other way, and by 64 or more
either way gives 0. An undef on the left of `|=` and `^=` is 0, as in
perl; anywhere else it is the fault for undef. `&`, `|` and `^` bind
more loosely than the comparisons, so `$x & $y == 3` is `$x & ($y ==
3)`, and perl warns of it: a numeric comparison without brackets as an
operand of one of the three is refused. Bracket the one that is meant. perl's string bitwise operators, `&.`, `|.`, `^.`
and `~.`, are not in the language. After `say $x` and a blank, `~`,
and `<<` hard against anything but a blank, are refused: perl takes
`$x` for a file handle there.

### rand, srand and time

`rand` is perl's own generator, so a program that seeds it prints what
perl prints, on every machine. `rand(N)` is a float from 0 up to N,
`rand` and `rand()` up to 1, and `rand(0)` up to 1 too; `srand(N)`
seeds it, and gives N, or `0 but true` for 0. A `rand` before any
`srand` seeds itself, and `srand()` seeds with a seed of the runtime's
choosing, and gives it.

    srand(42);
    say rand();             # 0.744525000061007
    say int(rand(6)) + 1;   # a die

`srand`'s argument is an Int of 0 or more, a whole float below 10^15,
or a string of digits alone; anything else is a fault, as perl reads
the argument as a string (`srand(-1)` is `srand(1)` to perl). `rand`
and `srand` may be written with no argument where an expression ends,
or before `==`, `!=`, `>`, `>=`, `|`, `^`, `>>`, `&&`, `||` and `?`;
before anything else perl would take what follows for the argument,
so write `rand()`. Both may stand alone as a statement.

`time` is the seconds since 1970, an Int, and takes no argument (`time()`
too). A program reads one more environment variable as it starts,
`CURLY_TIME`, a whole number: when it is set, and not 0, `time` is it,
always. The tests set it, so no test sees the real clock.

### Dates, and sleep

`gmtime(N)` takes seconds since 1970 and gives the date in UTC: as a
string where one value is wanted, and as nine whole numbers where a
list is, the seconds, minutes, hours, day of the month, month (from
0), year (less 1900), day of the week (Sunday is 0), day of the year
(from 0), and a 0, which for `localtime` is 1 while summer time
holds.

    say scalar gmtime(0);               # Thu Jan  1 00:00:00 1970
    my ($sec, $min, $hour, $mday, $mon, $year) = gmtime(86400 * 365);
    say sprintf("%04d-%02d-%02d", $year + 1900, $mon + 1, $mday);   # 1971-01-01
    my $then = gmtime(1800000000);      # Fri Jan 15 08:00:00 2027

`localtime` is the same in the machine's time zone, the one the
environment's `TZ` names. Both are named operators: `gmtime $t` and
`gmtime($t)`. With no argument, where the expression ends, they are of
`time`. A float is cut down to the whole second below it. The time
must be from the year 0 through the year 9999; outside that is a
fault, where perl prints years of many digits and then gives up with
a warning.

`sleep(N)` waits N whole seconds and gives N. When `CURLY_TIME` is set
it waits for nothing and moves `time` on by N, so a test that sleeps
takes no time. A time below zero is a fault. `sleep` alone, which
sleeps forever, is refused.

`times` and `use integer` are not in the language.

### floor and ceil

`floor(N)` is the greatest whole number not above N and `ceil(N)` the
least not below it; `use v5.42` brings both in.

    say floor(2.7), " ", ceil(2.1), " ", floor(-2.5), " ", ceil(-2.5);   # 2 3 -3 -2
    say $a[floor(5 / 2)];

The result is a whole number you can index and shift by. From 10^15 on
it stays a float, as it is in perl, which prints `floor(1e15)` as
`1e+15`; printing a whole float of that size is a fault here, as
everywhere (add 0 to it first).

## Patterns

A pattern matches a string: `$s =~ /PATTERN/` asks whether it does,
and `$s !~ /PATTERN/` whether it does not. The pattern is written in
the program, and known when it compiles: it is compiled into a program
for the runtime's matcher, which tries the ways of matching in perl's
order, so that the match found, and what each group captures, is
perl's.

    say "found" if $line =~ /^\s*#/;
    my ($key, $value) = $line =~ /^(\w+)\s*=\s*(.*)$/;
    my @numbers = $text =~ /(\d+)/g;

The left side is one value, made a string as `.` makes one: undef, a
reference and a whole float from 10^15 are faults there, as they are
for `.`. An array, a hash or a list on the left is refused (perl would
match a count, or the last), and so is `!` before it without brackets
(perl applies the `!` first). The right side is a pattern and nothing
else.

### Writing a pattern

A pattern is written `/.../`, or `m` with one of the four brackets hard
against it: `m{...}`, `m(...)`, `m[...]`, `m<...>`. Brackets of its
kind nest inside it, and a backslash before one is the character. In
`/.../` a slash in the pattern is `\/`. The flags are the letters hard
after it.

In a pattern:

- a character is itself: a character past ASCII too, under `use utf8`;
- `\n \t \r \f \e \a`, `\xHH`, `\x{...}`, `\o{...}` and `\N{U+...}`
  are the characters they are in a double-quoted string, and a
  backslash before any punctuation is that character: `\.`, `\/`,
  `\$`, `\{`;
- `.` is any character but a newline, and with `/s` any character;
- `[...]` is one of the characters in it, `[^...]` one not in it: a
  character, a range `a-z` by code point, or `\d \w \s \D \W \S`; a
  `-` first or last is itself;
- `\d` is a digit, `\w` a word character and `\s` a blank, each as
  perl has it: Unicode's, for every string (`"٣" =~ /\d/`, `"é" =~
  /\w/`, the no-break space is a blank); `\D \W \S` are the rest;
- `^` is the start, `$` the end or before a newline that ends the
  string; with `/m`, `^` is also after any newline but one that ends
  the string, and `$` also before any newline. `\A` is the start,
  `\z` the end, `\Z` the end or before a last newline, whatever the
  flags; `\b` is between a word character and something else, `\B`
  anywhere else;
- `*`, `+`, `?`, `{n}`, `{n,}` and `{n,m}` repeat what comes before
  them, as many times as will do, and with a `?` after them as few;
- `(...)` is a group that captures, `(?:...)` one that does not, and
  `|` is one side or the other, the left tried first;
- `\1` to `\9` are what that group captured, and match nothing if it
  took no part.

The flags are `i` (letters either case: ASCII's, below), `m`, `s`, `x`
(blanks, and `#` to the end of a line, are dropped between the pieces
of the pattern; `\ ` and `\#` are themselves) and `g` (below).

**A pattern alone matches `$_`**, as `$_ =~ /.../` would: `next if
/^#/;`, `grep { /x/ } @lines`, `grep /x/, @lines`. Everything below
holds of it as of the match it is.

### What a match gives

**Where one value is wanted** a match is `true` or `false`: in a test,
in an operator, assigned to a scalar. `!~` is always that, the other
way round.

**Where a list is wanted** a match gives what it captured: each group's
string, in order, undef for a group that took no part, or nothing at
all if it does not match. With no group it gives `(1)`, or nothing.
So a list assignment takes the pieces of a match:

    my ($y, $m, $d) = $date =~ /^(\d+)-(\d+)-(\d+)$/;
    say "no date" unless defined $y;

**With `/g`**, where a list is wanted, it gives every match from the
start of the string, left to right: each one's captures, or with no
group what it matched. After a match of no length, the next is not one
of no length in the same place.

    for my $word ($line =~ /(\w+)/g) {
        say $word;
    }

A sub that gives back a match gives what it gives where its caller
wants it: `return $s =~ /(\d+)/;` is the digits to a list and `true`
to a test. A match with two groups or more, or with `/g`, is a list
by how it is written, and a sub that gives one back to a caller that
wants one value is a fault, as for every list-shaped `return`.

### What a pattern may not do

- **`/i` is ASCII's.** A character past ASCII in a pattern under `/i`
  is refused, and a match under `/i` of a string that holds one is the
  fault `a match without regard to case of a string with a character
  past ASCII`: perl folds those by Unicode's tables, one character to
  two.
- **A match takes time in proportion to the pattern and the string**,
  whether it matches or not, when the pattern has no backreference:
  the matcher remembers where it has been, and does not try twice what
  failed once. `/x+y/` on a million `x` says no in a twentieth of a
  second, and `/^(?:a|aa)*$/` on five thousand `a` and a `b` at once.
  A string of megabytes is matched in megabytes of memory or less,
  except by a loop of a group, `(?:a|b)*`, which holds some tens of
  bytes for each time round until the match is over.
- **A pattern with a backreference is tried every way there is**, as
  perl tries it, and a match of one that takes more than ten million
  steps of the matcher, and four more for each instruction of the
  pattern at each byte of the string, is the fault `pattern match too
  long`: `/^(c?)(?:a|aa)*\1c$/` on sixty `a` and a `b`, which perl
  says no to at once because there is no `c`; `/(y?)x+\1z/` on twelve
  thousand `x`. (So is a pattern with no backreference when what the
  matcher would have to remember, a bit for each alternation and loop
  of the pattern at each byte of the string, is more than 64 MB or
  more than the program may hold.)
- **No variable in a pattern**: a `$` stands last, or before `)` or
  `|`, and `@` is written `\@`. **No `$1`**, `$&` and their kin but in
  an `s///`'s replacement: take the captures from the list the match
  gives.
- **No `/g` where one value is wanted**, and so no `while ($s =~
  /x/g)`: perl goes on from where the last match left off, and `pos`
  is not in the language. Take the matches as a list.
- Refused because perl would warn of them, read them otherwise, or
  decide by rules of its own: the empty pattern; a quantifier on what
  can match the empty string; a group that captures inside a repeated
  group, unless it is the repeated group itself with no group in it
  (`(a|b)*` is in, `(?:(a)|b)*` is not); `{,n}`, blanks in a
  quantifier's braces, a `{` or `}` that is no quantifier's, `{n}?`;
  an escape perl does not know, `\0` and octal; a backreference to a
  group not closed before it; `]` or `--` first in a class, `[` in
  one, a range backwards or with a class at one end; other delimiters
  than `/` and the brackets; `\x` and one hex digit (write `\x04`); a
  count with a leading zero, `{02}`; a class that looks like a POSIX
  class without its brackets, which is one with `:`, `=` or `.` twice,
  or one of them and three letters in a row (write `\.`: `[\w.]` and
  `[a-z.]` are in, `[aeiou.]` is `[aeiou\.]`); a negated class that
  leaves no character, `[^\d\D]`; under `/x`, `$#` and `\N{U+...}`
  before a blank in a class; a lazy quantifier and a character past
  U+00FF in one pattern, where perl 5.42 has two answers; a count of a
  string inside a group repeated at least twice, `(?:ab{2}){2}`, which
  perl 5.42 answers wrongly (write `(?:abb){2}`; `(?:\d{2}:){2}` is
  in).
- **A match is bracketed** before `**`, and a `!~` match before another
  `=~`: `($s =~ /a/) ** 2`. `**` binds tighter than `=~`, and to perl
  `$s =~ /a/ ** 2` matches `$_`.
- **A failing match that begins with a repeat is slow**: `/x+y/` on a
  string of `x` with no `y` tries every start and every length, and
  past about 2,250 characters that is the fault above, where perl
  answers at once. Anchor it (`/^x+y/`), or look for the `y` first.
  The limit is the same for a string of any length, so a match over
  some megabytes meets it whatever the pattern: `/(\w+)/g` over four
  megabytes of words is the fault.
- Not in the language yet: lookaround, possessive quantifiers,
  `(?i)` and the other `(?...)` forms but `(?:...)`, named captures,
  POSIX classes, `\p{...}`, `\h \v \R \N \X \K \G`, `\g` and `\k`, and
  the flags `a u l n p o xx`; and step 20's `qr` (20d).

### tr

`tr` changes characters one for one: `$s =~ tr/SEARCH/REPLACEMENT/`
makes each character of the search list in `$s` the character at the
same place in the replacement list, and is worth how many it found.
`y` is another spelling of `tr`. It is not a pattern: the two lists are
characters, and nothing in them is interpolated.

    my $word = "hello";
    my $n = ($word =~ tr/a-y/b-z/);     # "ifmmp", 5
    (my $upper = $word) =~ tr/a-z/A-Z/;  # a copy, changed
    my $commas = ($line =~ tr/,//);      # a count: nothing changes

**The lists** are characters; a range `a-z`, upward, by code point;
the escapes a double-quoted string has for characters (`\n`, `\t`,
`\x41`, `\x{263A}`, `\o{101}`, `\101`, `\0`, `\N{U+41}`); and a
backslash before any other punctuation, or a blank, is that character:
`\-`, `\\`, `\/`. A `-` first or last in a list is itself, and only a
`-` written as itself makes a range, so `\-` and `\x2d` are the
character. A list is written `tr/.../.../`, or each part in brackets,
any of the four, with blanks or new lines between: `tr{a-z}{A-Z}`,
`tr[a-z] [A-Z]`.

**What each character becomes**: the one at its place in the
replacement; past the replacement's end, the replacement's last
character again. A character given twice in the search list takes its
first place. An empty replacement is the search list again, so the
characters stay as they are and are only counted. The flags change
that:

- `d` deletes the characters past the replacement's end, and with an
  empty replacement every character of the search list: `tr/a-zA-Z//cd`
  keeps the letters alone;
- `s` makes a run of one character that the table made into one
  character: `tr/ //s` squeezes blanks; a character `d` deleted does not
  end a run, and a character the table does not take does;
- `c` is every character the search list does not hold, which all
  become the replacement's one character, or are deleted with `d`, or
  are counted: `tr/a-z/_/c`;
- `r` leaves its subject as it was and gives the new string: `my $up =
  $word =~ tr/a-z/A-Z/r;`, `map { tr/a-z/A-Z/r } @words`.

**What it is worth**: how many characters it found, an Int, `0` for
none (not false, as a match is). Under `r`, the new string, which is a
string even if nothing changed.

**What it changes** is a place: a scalar variable, an element, by name
or through references, the scalar through a reference, or one of those
assigned in brackets, `(my $copy = $s) =~ tr/.../.../;`. Its index or
key is worked out once, before the tr. A tr that changes stores the
string it made whether or not a character changed, as perl does, so a
number becomes the string it prints as: `my $x = 1/3; $x =~ tr/z/y/;`
leaves the string `0.333333333333333` in `$x`. A count (an empty
replacement, and neither `d` nor `s`) changes nothing, and may be of any
one value: `"banana" =~ tr/a//` is 3. Under `r` too, any value.

Without `=~` a tr is of `$_`, which is read-only, as a loop's own
variable is: so only a count and `r` stand there, `grep { tr/a// }
@words`. `tr/a-z/A-Z/ for @words;` is refused; write `@words = map {
tr/a-z/A-Z/r } @words;`.

Refused, each by name:

- in a list, an unescaped `$` or `@` (perl takes it for the character,
  and a reader for a variable: write `\$`), an escape perl does not know
  there, the case escapes `\U \L \u \l \Q \E \F` among them, a range
  downward, and a `-` hard after a range that is not last (`a-c-e`);
- a replacement longer than the search list, and `d` with a replacement
  as long, where perl warns;
- under `c`, a replacement of more than one character, and with `d` one
  of any length: perl maps each character by its place among those the
  list does not hold, which nobody means;
- a table that makes a character below U+0100 one past U+00FF, without
  `c`: perl 5.42 answers some of those by how it holds the string, which
  a string here does not have;
- a written replacement that makes every character itself,
  `tr/0-9/0-9/`: perl leaves its place alone where every other tr makes
  it a string; write `tr/0-9//` to count;
- a tr that changes, with no place on its left, `"abc" =~ tr/a/b/`
  (perl does not compile it); `!~` with a tr; `**` after one, which
  binds tighter; a count or an `r` whose value nothing takes, alone as a
  statement; other delimiters than `/` and the brackets, a `#` between
  the two parts, and a blank between `tr` and its first delimiter;
- a tr that changes a variable an earlier part of the same expression
  names, `say $s . ($s =~ tr/a/b/);`: perl reads `$s` after the change.
  A change in an earlier part, read in a later one, is fine.

A tr that changes an element of an array or a hash a `foreach` is over
is the fault `an array was changed while a foreach is over it`, whether
or not a character changed.

### split

`split /PATTERN/, STRING` gives the pieces of a string between the
matches of a pattern: its fields.

    my @fields = split /,/, "a,b,,c";        # ("a", "b", "", "c")
    my ($key, $value) = split /\s*=\s*/, $line;
    my @words = split ' ', "  two  words ";  # ("two", "words")
    my @chars = split //, "abc";             # ("a", "b", "c")

**The pattern** is written out, `/.../` or `m{...}`, a pattern as any
other (the flags `i`, `m`, `s`, `x`), or it is a string literal:

- **a string of one space**, `' '` or `" "`, is awk's way: the blanks the
  string begins with are skipped, and the fields are what lies between
  runs of blanks (perl's `\s`, past ASCII too). `split / /` is not that:
  it splits at each single space;
- a string none of whose characters means anything in a pattern, `split
  ","`, `split "::"`, `split "\t"`, is the pattern of its characters; one
  with any of `\ ^ $ . | ? * + ( ) [ {` in it is refused, since perl
  reads it as a pattern and `split "."` gives nothing at all; write the
  pattern, `split /\./`.

`//` splits between characters. A pattern that is `^` and nothing more
splits at the start of each line, as if written `/^/m`.

**The fields**: a field ends where a match begins and the next begins
where it ends. A match of no length is never where a field begins, so
`split /x*/, "axxb"` is `("a", "b")`. A string that begins with a match
of some length begins with an empty field: `split /,/, ",a"` is `("",
"a")`. When the pattern has groups, what each captured stands between
the fields, undef for a group that took no part: `split /(,)/, "a,b"` is
`("a", ",", "b")`.

**The limit**, a third argument, is an Int. Above 0 it is the most
fields there are: `split /,/, "a,b,c", 2` is `("a", "b,c")`. Without
one, or 0, **every value at the end that is the empty string or undef is
taken away**, fields and captures alike: `split /,/, "a,b,,,"` is `("a",
"b")`. A limit below 0 keeps them, and sets no bound. A limit that is
not an Int is a fault, where perl takes `"2"` and `2.5` for numbers in
silence; one written as constants, `1 + 1`, is refused: write the
number.

**Assigned to a list of scalars**, `my ($a, $b, $c) = split ...`, a
split with no limit has one more than the number of scalars, as perl
gives it: so `$c` is `""` for `"a,b,,,"`, not undef. Not with an array
or a hash among the targets, and not when anything else stands with the
split on the right.

**Where one value is wanted**, a split is how many values its list has:
`my $n = split /,/, "a,b,c";` is 3, and `if (split ...)` tests whether
there are any. One whose pattern captures is refused there, perl's count
then being wrong for some patterns; a sub that gives such a split back to
a caller that wants one value faults.

Without a string a split splits `$_`, and `split` alone is awk's way of
`$_`, where a `for`, a `map` or a `grep` gives `$_`: `map { [split /=/]
} split /,/, $s`.

The string is made a string as `=~` makes one: undef and a reference
are faults. What the split gives are new strings. A split as a statement
alone is refused, its value going nowhere; so is a fourth argument, a
pattern in a variable, `/g` on the pattern, and anything but a comma
after the pattern (`split "," . "", $s` is a pattern made as the
program runs, to perl).


### Substitution

`$s =~ s/PATTERN/REPLACEMENT/` replaces the first match of a pattern in
`$s`, and with `/g` every match, left to right: the matches a list `/g`
finds, an empty one among them.

    (my $name = $line) =~ s/^\s+|\s+$//g;       # trimmed, in a copy
    $path =~ s{/}{::}g;
    $title =~ s/(\w+)/\u$1/g;                  # each word capitalised
    $tmpl =~ s/\{(\w+)\}/$vars{$1}/g;
    $s =~ s/(\d+)/$1 * 2/ge;                   # /e: the replacement is code

**The pattern** is a pattern as any other, written `s/.../.../` or with
two parts in brackets, `s{...}{...}`, `s(...)[...]`, blanks and new
lines between them and no `#`. The flags are `g`, `i`, `m`, `s`, `x`,
and `e` and `r`, below.

**The replacement** is a double-quoted string by the rules a string has
(its escapes, its variables, `\U...\E` and `\u`), worked out once a
match; and in it **`$1` to `$9`** are what that group of the match being
replaced captured, **`$&`** the whole of it. `${1}` is `$1` with text
hard after it, `${1}0`; a group may be a key or an index, `$h{$1}`,
`$a[$1]`. A group that took no part is undef, which a string faults on;
a group the pattern does not have, `$10` and up, `$0` (perl's program
name), `\1` (write `$1`), and `[` or `{` hard after `$1` or `$&` (write
`$1\[`, or `${1}[`) are refused, and so are `` $` ``, `$'` and `$+`.
Between brackets a backslash before the replacement's own bracket is
refused, as it is in a `qq`. `$1` and its kin are read-only, and are
nowhere else: after a match, take what it captured from the list it
gives.

**With `/e`** the replacement is code: one expression, worked out once a
match where one value is wanted, made a string as `.` makes one, with
`$1` to `$9` and `$&` in it, and in the strings in it, as in a string
replacement. It may call subs and read anything, the place too, which
holds its old value until the end. It may not change the place or what
the place names, nor `$1` and its kin; nor hold a match, an `s///`, a
`split` or a `tr`, a `sub { }`, a `my`, a `;` or a comma; nor, between
slashes, a backslash before a slash (perl takes it away before it reads
the code). Its end is found by counting brackets in the text as it
stands, quotes and comments unseen, and then the code between is read.
`/ee` is not in the language: it is a string `eval`.

**The place**, what stands left of `=~`, is a scalar variable, an
element (by name, or through references), the scalar through a
reference, or one of those assigned in brackets, `(my $t = $s) =~
s/...//`. Its value is made a string as `=~` makes one: undef and a
reference are faults. Its index or key, and the calls in it, are worked
out once, before the first match. The new string is stored in it once,
at the end, and only when something was replaced: until then, and if a
`die` leaves the replacement, it holds what it held. `$_`, and a loop's
own variable, may not be changed: use `/r`, `map { s/a/b/r } @list`.

**What it is worth** is how many matches it replaced, an Int, or false
when none: `if ($s =~ s/^-//)`, `while ($s =~ s/  / /) { }`. Where a
list is wanted it is that one value. **With `/r`** nothing is changed:
the left side is any one value, and the `s///` is the new string, or
when nothing matched that value as it was, a number still. `s///r` with
nothing to take its value is refused; so are `!~` with an `s///`, and
`**` after one without brackets (perl binds `**` tighter, and works the
`s///` on `$_`). `1 while COND;` is refused, `while (COND) { }` saying
the same.

## Types

A program need not have any. A scalar variable, a parameter, a field
and what a sub gives back may each be given a type, and the compiler
then holds every value that reaches it to the type: it refuses the
program where it can see the value is wrong, and where it cannot see,
the program tests the value as it runs and stops if it is wrong. A
type does nothing else. It converts nothing and chooses nothing, so a
program with types prints what the same program without them prints,
until a type stops it.

    use v5.42;
    my Int $count = 0;
    sub area(Num $w, Num $h = $w) returns Num {
        return $w * $h;
    }
    $count++;
    say area(3), " ", area(2, 2.5), " $count";

The annotations are not Perl. Take them out, each character made a
blank, and what is left is the Perl program this one was written
over, with every line and column where it was:

    node bin/curlyc.ts --erase area.pl

prints it (`--module Name` for a module's file), and perl runs what it
prints. That is how every test with a type in it is refereed.

### Where a type is written

Before the variable it is the type of, wherever a scalar is declared:
`my Int $n = 0;`, in a list, `my (Int $n, Str $s) = (1, "a");`, a
loop's variable, `for my Int $i (1 .. 3)`, a parameter, `sub f(Int
$x, Str $s = "a")`, and a field, `field Int $n :param;`. What a sub
gives back has its type after the signature, behind the word
`returns`: `sub f(Int $x) returns Str { ... }`, and after the name
when there is no signature, `method name returns Str { ... }`, `sub
returns Int { ... }` for a sub with no name. `returns` may stand on a
line of its own; a type itself is written on one line, the line of
its variable.

Before an array or a hash a type says what each element may be: `my
Int @counts`, `my Str %name_of`, a slurpy parameter, `sub total(Int
@rest)`, and a field, `field Point @points;` ("Arrays and hashes",
below). The variable of a `catch` takes no type.

### The types

`Int`, a whole number; `Num`, any number; `Str`, a string or a
number; `Bool`, `true` or `false`; `Any`, any one value, which is
also what a variable with no type is. `ArrayRef`, `HashRef` and
`CodeRef` are references, and say nothing of what is in them or what
the sub takes; `ArrayRef[T]` and `HashRef[T]` are references to an
array and a hash declared with the type `T` ("References to typed
arrays and hashes", below). The name of a class of the program is the type of its
objects, and of the objects of the classes below it; the name of a
role, of the objects of every class that does it. `Maybe[T]` is a
`T` or undef: no other type but `Any` holds undef.

An `Int` may stand where a `Num` or a `Str` is wanted, and a `Num`
where a `Str` is: a number is a string to every string operation, as
in Perl. Nothing else goes the other way or sideways. A `Bool` is
neither a `Str` nor an `Int`, though `true + true` is 2: `my Bool $ok
= 1;` is refused, and so is `my Str $s = ($x == $y);`.

A type is what a value *is*, not what it could be made into. The
string `"42"` is no `Int`, and neither is `10 / 2`: division gives a
`Num`, whatever its value, and `int(10 / 2)` is the whole number.

    my Int $n = "42";            # refused: a Str
    my Int $n = 10 / 2;          # compiles, and stops as it runs: a Num
    my Int $n = int(10 / 2);     # 5

Which of the two a whole number is, an `Int` or a `Num`, is the
arithmetic's own rule and not always the one a reader would guess.
`/` and `**` give a `Num`, and so does a literal written with a
point or an exponent, `5.0`; but `+`, `-` and `*` work in whole
numbers whenever both operands are whole, so `10 / 2 + 0` and `5.0 +
0` are `Int`s, while `2.5 + 2.5` is the `Num` 5, and so is `-(10 /
2)`. A string made a number has its own: `"5.0" + 0` is a `Num` and
`"5e0" + 0` an `Int`. perl prints `5` for every one of them. The compiler
calls all of these `Num` and tests them where they reach an `Int`;
`int(...)` is the one spelling that is always an `Int`, short of the
largest numbers.

The names are not reserved words. A sub, a method or a hash's key may
be called `Int` or `returns`. A class, a role or a package may not be
called `Int`, `Num`, `Str`, `Bool`, `Any`, `Maybe`, `ArrayRef`,
`HashRef` or `CodeRef`.

### What is refused, and what is tested

Every expression has a type the compiler works out: a literal's, an
operator's or a builtin's result, a typed variable's, the `returns`
of the sub called, the class of `Point->new(...)`. Everything else is
`Any`: a variable with no type, an element of an array or a hash, a
call of a sub with no `returns`, and for now every method call.

Where a value reaches a typed place, one of three things holds. Its
type is the place's, or one that may stand for it: nothing more is
done. Its type is `Any`, or it is a `Num` reaching an `Int`: the
program is compiled, and the value is tested when it gets there.
Anything else is refused as the program compiles, with both types
named.

    my $from_outside = shift @ARGV;
    my Str $name = "x";
    my Int $a = $from_outside;   # tested as the program runs
    my Int $b = $name;           # refused: a Str

A test that fails is a fault, and stops the program:

    fault: type: $a is Int, and was given a Str at t.pl line 3.

So code with types and code without call each other freely, and the
line between them is where the tests are.

A typed variable is held on every write: `=`, the `OP=` operators
(`$n .= "a"` on an `Int` is refused, `$n /= 2` tested), `++` and
`--`, a list assignment (each typed variable on its left is tested,
and one that gets no value is undef), and the builtins that change
their argument: `chop`, `substr` with four arguments, `s///` and a
`tr` that changes each store a string, so each is refused of an
`Int`, a `Num` or a `Bool`. A parameter is tested inside the sub, as
it is entered, whoever calls and however; the fault names the line
of the call. A field is tested as the object is made.

`\$n` of a typed variable is refused, a `my`, a parameter or a
field: a reference would let it be written with nothing looking. A
sub with no name that uses the variable is fine.

One more write has no assignment in it. A store through a variable
that is undef makes the array, the hash or the scalar it needs, and
puts a reference to it in the variable: `my $list; push @$list, 1;`.
A typed variable is tested there too, so `my Maybe[ArrayRef] $list;
push @$list, 1;` is as it was and `my Maybe[Int] $m; $m->[0] = 1;`
stops.

### undef

A typed variable that is not a `Maybe` or `Any` has a value from the
start: `my Int $n;` is refused, and a field with a type has a default
or a `:param`. A `Maybe[Int]` becomes an `Int` through `//`:

    my Maybe[Int] $found = $index{$key};
    my Int $n = $found // 0;
    my Int $m = $found // die "no $key";

Nothing else does it yet. Inside `if (defined $found) { ... }` the
variable is still a `Maybe[Int]`. A line read is a `Maybe[Str]`,
undef at the end of the input, and `length` of what may be undef is
a `Maybe[Int]`.

One place a typed variable can be undef all the same, and the
language tests for it: a named sub or a method is compiled before
anything runs, and may be called before a `my` of the file above it
has. So a typed variable of the file, read in a named sub, is read as
`Any` there, and tested where it goes into a typed place.

### returns

A sub with `returns` gives back one value, of the type, wherever it
is called: where a list is wanted too. Each `return` has a value
(`return;` is refused: `return undef;` in a `Maybe`), a list written
out is refused, and a last statement that is an expression is the
value, as in any sub. What the sub gives back is tested as it leaves,
so `return helper($x);` is tested there when `helper` has no type of
its own; and a call of the sub has its type.

    sub first_word(Str $line) returns Maybe[Str] {
        my ($w) = $line =~ /(\w+)/;
        return $w;
    }

A call for nothing, `f();`, is asked nothing.

### Arrays and hashes

    my Int @counts = (3, 1, 2);
    my Str %name_of = (1 => "one");
    push @counts, 4;
    $name_of{2} = "two";

The type is of the elements: of an array's values, and of a hash's
values, its keys being strings as ever. It may be any type a scalar
has but a `Maybe` and another container's insides: `my Shape @shapes`
holds objects of `Shape` and of the classes below it, `my ArrayRef
@rows` holds references to arrays and says nothing of what is in
them.

A scalar is written only where the program names it. An array is
not: hand a reference to it to a sub, and the sub can push anything.
So a typed array or hash carries its type with it as the program
runs, and every value stored in it is tested, whoever stores it and
through whatever reference:

    my Int @counts = (1, 2);
    my $r = \@counts;
    push @$r, "three";
    # fault: type: an element of an Int array was given a Str

The compiler refuses what it can see is wrong, a plain value written
where it cannot go: `push @counts, "x"`, `$counts[0] = "x"`, `my Int
@a = (1, "two")`. The rest is tested as it is stored: `my Int @n =
split /,/, $line;` compiles, and stops, because `split` gives
strings; `map { int($_) } split /,/, $line` gives whole numbers.

**An element is of the type or undef.** Perl's containers have gaps:
`$counts[9] = 1` leaves undefs before it, `$seen{$k}++` makes its
element before it adds to it, and a key that is not there reads as
undef. A typed container is the same, so undef may always be stored,
and `my Maybe[Int] @a` says nothing `my Int @a` does not and is
refused.

So a read of an element is a `Maybe[T]`. Written straight at a typed
place it is tested there, and the program stops if nothing was
there:

    my Int $first = $counts[0];          # tested: an Int, or a fault
    my Int $last  = pop @counts;         # the same
    my Int $ninth = $counts[9] // 0;     # an Int, by //

Through anything else it is a `Maybe` like any other: `my Int $x =
$ok ? $counts[5] : 0;` is refused, and written `$counts[5] // 0`.
(`$counts[5] || 1` is an `Int` too: `||` hands its left side on only
when it is true.)
Arithmetic and tests are not typed places, so `$total += $counts[$i]`
and `if ($counts[$i] > 3)` are as they were.

A copy is a new container with no type: `my @plain = @counts;`,
`[@counts]`. A typed container keeps its type when it is emptied.
`keys`, `values`, a slice and every other list has no type; its
values are tested where they are stored or bound, so `for my Int $n
(@counts)` tests each. A typed slurpy parameter tests each argument
as the sub is entered, and the fault names the line of the call.

### References to typed arrays and hashes

    sub total(ArrayRef[Int] $xs) returns Int {
        my Int $t = 0;
        $t += $_ for @$xs;
        return $t;
    }
    my Int @counts = (3, 1, 2);
    say total(\@counts);                 # 6
    say total([4, 5, 6]);                # 15

`ArrayRef[T]` is a reference to an array whose type is `T`, and
`HashRef[T]` to a hash whose values' is. What stands in the brackets
is what may stand before an array: any type a scalar has but a
`Maybe` and another reference's insides, so `ArrayRef[Shape]` and
`HashRef[Str]`, and not `ArrayRef[ArrayRef[Int]]`.
`Maybe[ArrayRef[Int]]` is such a reference or undef. `ArrayRef[Any]`
is `ArrayRef`.

There are two ways to have one. `\@counts`, of an array declared `my
Int @counts`, is an `ArrayRef[Int]`. And `[ ... ]` or `{ ... }`
**written at a typed place** is a new array or hash made with that
type, each element tested as it is stored:

    my ArrayRef[Int] $r = [1, 2, 3];
    my HashRef[Str] $name_of = { 1 => "one" };
    say total([map { int($_) } split /,/, $line]);
    sub evens() returns ArrayRef[Int] { return [2, 4, 6]; }

The typed places are the right side of `=`, `//=` and `||=` of a
typed variable, a parameter's or a field's default, what a sub with
`returns` gives back, and an argument of a sub called by its name
when each argument before it is plainly one value: a literal, a
variable, an element of a named array or hash, `\@a`, or an
operator's result. After a call, `total(uc($label), [1, 2])`, or an
element through a reference, `total($names->[0], [1, 2])`, the
compiler does not say which parameter the `[ ... ]` reaches, and it
is made with no type. A `[ ... ]` anywhere else is an array with no
type, as it always was.

**The type is exact.** A reference to an array with no type is no
`ArrayRef[Int]`, whatever is in the array: nothing holds the next
`push` to it. So

    my @plain = (1, 2);
    say total(\@plain);
    # fault: type: the parameter $xs of total is ArrayRef[Int], and
    #        was given an ArrayRef whose array has no type
    say total([@plain]);                 # 3: a copy, made with the type

and the copy is how it is said: `[@plain]` at the typed place is a new
`Int` array, each element tested on its way in. An `Int` array is no
`ArrayRef[Num]` either, though every `Int` is a `Num`: a `2.5` could
be stored through the reference, into an array that promised whole
numbers. And an array of `Square`s is no `ArrayRef[Shape]`. A sub
that wants both takes `ArrayRef[Num]` and is given `Num` arrays, or
takes `ArrayRef` and promises nothing. The compiler refuses a
reference whose type it knows is another (`my ArrayRef[Int] $r =
\@strs;`), and a plain value in the brackets that cannot go (`[1,
"two"]`); the rest is tested where the reference reaches the typed
place.

What is not a typed place, yet: a `[ ... ]` through `?:` or `//`, in
a list assigned, or handed to a method or among the pairs of `new`.
There it has no type, and the program stops at the typed parameter or
field. Take it into a typed variable first:

    my ArrayRef[Int] $items = [1, 2];
    my $bag = Bag->new(items => $items);     # field ArrayRef[Int] $items :param

A typed reference promises what its array holds, and every store
through it is tested, as through any reference to a typed array. What
is read through it has no type of its own: `$r->[0]` is tested where
it goes into a typed place, like any value of no known type.

### Methods

    class Shape {
        field Num $w :param :reader;
        method area() returns Num { return $w * $w; }
        method scale(Num $by) returns Num { return $w * $by; }
    }
    class Square :isa(Shape) {
        method area() returns Int { return 4; }
        method side() returns Num { return 2; }
    }
    my Shape $s = Square->new(w => 3);
    my Num $area = $s->area;             # a Num: what Shape's area returns

A call through a receiver with a class's type has the type its method
declares. The receiver is a variable declared with a class's or a
role's name, what `NAME->new(...)` gives, a call that `returns` one,
an element of a typed array, or `$self`, which is of the class its
method is written in. A typed scalar field's reader returns the
field's type, so `$s->w` is a `Num`. Through a variable with no type a
call is what it always was, any value, tested where it lands.

The object may be of a class below the receiver's, and it is that
class's method that runs. So **a class keeps every declaration above
it**, its parent's and its roles': where one of them says what a
method returns, the method the class ends with returns that type or
one under it (`returns Int` for `returns Num`); where one gives a
parameter a type, the class's method has a parameter of that type
there, exactly. A method with no `returns` over one that has it is
refused:

    class Circle :isa(Shape) { method area() { return 3.14; } }
    # class Circle: the method area, its own, has no returns, and
    # class Shape's area returns Num ... write returns Num, or a
    # type under it

It is the method the class *ends with* that is held, whoever wrote
it: a role's method goes over an inherited one, a reader can stand
where a method was, and a role's requirement can be met by a parent's
method; the refusal names where the method came from. Where the
declaration above says nothing the class is free, and may add types;
what it adds is its own to test, and a call through the class above
knows nothing of it, so a `[ ... ]` given there to a parameter only
the class below gave a type is made with none, and stops the program
in the method.

The compiler refuses, where the call is written, an argument that
cannot fit, and a result put where it cannot go: `$s->scale("x")`,
`my Bool $ok = $s->area;`. And a `[ ... ]` or `{ ... }` given to a
method's typed parameter, or to a typed field among the pairs of
`NAME->new(...)`, is at a typed place, and is made with its type:

    class Bag {
        field ArrayRef[Int] $items :param;
        method add(ArrayRef[Int] $more) { push @$items, @$more; return scalar(@$items); }
    }
    my Bag $bag = Bag->new(items => [1, 2]);
    $bag->add([3, 4]);

(each argument or pair before it being plainly one value, as for a
sub; and not through `__CLASS__->new` or a class method's `$class->new`,
where the class is found as the program runs).

**A method the receiver's type does not have is refused**: `$s->side`
above, `side` being `Square`'s alone, though perl would run it for
this object. The program that means it says so through a variable
with no type, `my $any = $s; $any->side`. `$self` is never refused a
method, so a class may call what its subclasses supply; nor is what
`new` gives where it stands. No type says "the class I was called
on": a method written `returns Shape { ...; return $self }` ends a
chain to a subclass's methods, and is better written with no
`returns`.

A `Maybe[Shape]` receiver is called as a `Shape`, and stops the
program if it is undef, as a call on undef always did.

A role's requirement may say what it returns, on one line, and each
class that does the role is held to it; a call through a variable
typed with the role then has that type:

    role Named {
        method name returns Str;
        method greet(Str $who) returns Str { return "hi $who from " . $self->name; }
    }

It cannot say what the method takes: perl has no signature on a
requirement. A class method, `sub` in a class, has its type when it
is called on the class's name, `Shape->unit`; on a class method's
first parameter or on `__CLASS__` it is found as the program runs,
and is any value.

### A test narrows a type

    sub shout(Maybe[Str] $s) returns Str {
        return "" unless defined $s;
        return uc($s);                   # a Str here: the guard left otherwise
    }

Where a test has shown what a typed variable holds, the variable has
the narrower type: a `Maybe[T]` is a `T` inside `if (defined $v) { }`,
in the `else` of `if (!defined $v)`, in the statement before `if
defined $v`, in an arm of `defined($v) ? ... : ...`, on the right of
`defined($v) && ...`, in the body of `while (defined $v)`, and in the
rest of a block after a guard, a statement that leaves when the test
fails: `return ... unless defined $v;`, `die ... if !defined $v;`,
`defined($v) or return ...;`, `next unless defined $v;`, or `if
(!defined $v) { ...; return ...; }`.

The tests are `defined`; `isa` and `does`, which narrow to a class or
a role under the variable's own type, so that a method the type had
not can be called:

    sub describe(Shape $s) returns Str {
        if ($s isa Square) { return "side " . $s->side; }
        return "area " . $s->area;
    }

and the variable alone, for a `Maybe` of an object or a reference,
which is true whenever it is defined. Not for a `Maybe[Int]` or a
`Maybe[Str]`: `if ($count)` is a test of the number, and one that
takes `0` for missing; say `defined`. They combine through `!`, `&&`
and `||` as they read.

**A narrowing lasts until the variable is written.** In a block, the
statements before the first one that assigns the variable anywhere in
it are narrowed; that statement and everything after it are not. The
one exception is the right side of a plain assignment to the variable
itself, so the usual loop works:

    my Maybe[Int] $m = 1;
    my Int $t = 0;
    while (defined $m) {
        $t += $m;
        $m = $m < 3 ? $m + 1 : undef;    # $m + 1 is read with $m an Int
    }

A test that itself assigns the variable narrows nothing, but for
`defined($v = E)`, the queue's loop: `while (defined(my Maybe[Int] $x
= shift @q))`.

**Only a variable the function itself writes is narrowed.** If a
named sub, a closure, a method or a signature's default assigns the
variable, a call between the test and the read could change it, so no
test narrows it, and the refusal says so:

    my Maybe[Int] $m = 3;
    sub clear() { $m = undef; }
    if (defined $m) { clear(); my Int $n = $m; }
    # $n is Int, and this is a Maybe[Int] ... no test narrows $m,
    # which a sub, a method or a default writes

For the same reason a field is not narrowed, nor an element of an
array or a hash: take it into a `my` of the block and test that
(`my $n = $next; return 0 unless defined $n;`). A
narrowing does not reach into a sub written inside the region. A
variable with no type is never narrowed, so a program with no
annotation is as it was.

`$v //= E;`, a statement of its own, narrows `$v` for the rest of the
block when `E` is of the type: `$port //= 80;`. When `E` might be
undef, a call of a sub with no `returns` or an element of a hash with
no type, it does not; write `$v //= E // 0`.

A typed loop over input is written as it reads. Perl tests the line
for defined, so in the body it is a `Str`:

    while (my Str $line = <STDIN>) {
        chomp($line);
        ...
    }

### What is to come

A type inside a type; and a sub's own type, `CodeRef` with what it
takes and gives.

## Memory

A program doesn't manage memory. A string the program can no longer
reach is freed by the runtime, sooner or later; the program can't
tell when, and nothing runs when it happens. A loop that makes a
gigabyte of strings one after another, keeping none, runs in a few
megabytes.

A program that needs more memory than there is stops with the fault
`out of memory`, at the statement that asked for it.

Four environment variables change how the runtime goes about this.
They are for testing the runtime itself, and none of them changes
what a program prints, short of `out of memory` and `pattern match
too long`:

- `CURLY_HEAP_CAP=BYTES`: the program may hold no more than this
  much, and faults with `out of memory` if it would.
- `CURLY_GC_STRESS=N`: look for strings to free at every Nth one
  made, and not when the runtime would have chosen to. Slower.
- `CURLY_GC_POISON=1`: never use a freed string's memory again, so
  that a mistake in the runtime shows itself at once.
- `CURLY_RE_PLAIN=1`: match a pattern by trying every way there is,
  remembering nothing. Much slower, and the answer is the same.

Each is a whole number written in digits, and 0 or nothing turns it
off. Anything else stops the program before it starts, with a message
and exit status 2.

## When a program stops

A program that reaches its end exits with status 0, having printed
what it printed, and one that says `exit` with the status it gives.

A **fault** stops it early: whatever it had printed, then one line on
stderr,

    fault: integer overflow at hello.pl line 3.

and exit status 1. The line is the one the statement starts on. A
fault can't be caught, and nothing the program would have printed
after it is printed. What a faulting program does print is always the
beginning of what perl prints for the same file: the language stops
early, and loudly, and never says anything perl wouldn't.

An uncaught `die` stops it too ("die, try and catch", above):
whatever it had printed, then the message on stderr, and exit status
255. perl exits with the status of `$!` there when it is set, which a
string read as a number that underflows sets; after one, an uncaught
`die` is the fault `an uncaught die after a number underflowed`.

A line that begins `internal:`, with exit status 2, is something else:
a mistake in the compiler or the runtime that was caught as the
program ran, and never the program's doing. It is a bug to report.

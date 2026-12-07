#!/usr/bin/env python3
"""The census: other people's probes, each given a verdict (step 11b; D11,
D96, D97).

    python3 t/census.py            # make census: run every probe of t/census/run/, write t/census/census.json
    python3 t/census.py --sort     # the same, and a probe refused by design is moved to t/census/by-design/
    python3 t/census.py --self     # the census's own tests: the judge, the reasons, the check
    python3 t/census.py NAME ...   # those probes alone, their verdicts printed, nothing written

A probe is a Perl program nobody wrote for this language (t/census/
import.py says where they came from). It is compiled, run with the knobs
every test runs with, and held to what perl 5.42 prints for it, run plain
under eight hash seeds. Its verdict:

    SAME      it prints what perl prints, and perl says nothing more; or,
              from step 15, it dies or warns with perl's status and
              stdout and writes what perl writes on stderr (D148)
    WARNS     it prints what perl prints, and perl warns: no agreement
              (D15), and a place to look
    LOUD      it faults, having printed the start of what perl prints
    REFUSED   it does not compile; with the reason, by the compiler's
              message: `later N`, a step will take it; `open`, nobody has
              said; (`design Dn` is by design, and --sort moves it away)
    UNJUDGED  perl's own output moves with the hash seed, or perl does not
              end
    WRONG     anything else: it ran, did not fault, and differed; or
              faulted after printing what perl does not; or did not end;
              or broke

t/census/census.json is written by this and by nothing else, one probe a
line, and is kept in git: its history is the census's. t/checks.py holds
it to the files of run/, to no WRONG, and to the last commit's: a probe
that was SAME there is SAME here, or is named in t/census/LEFT-SAME.tsv
with the decision that moved it.

A probe's reason is its first refusal's (D97): a program refused for `@_`
on its first line may want a hash on its third.
"""

import collections
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks

RUN = 't/census/run'
BY_DESIGN = 't/census/by-design'
NOT_PERL = 't/census/not-perl'
JSON = 't/census/census.json'
SORTED = 't/census/BY-DESIGN.tsv'
LEFT = 't/census/LEFT-SAME.tsv'
BUILD = 'build/census'
VERDICTS = ('SAME', 'WARNS', 'LOUD', 'REFUSED', 'UNJUDGED', 'WRONG')
# A probe is small: one that runs this long has not ended.
OURS_LIMIT = 60

# ---- why a probe is refused: the compiler's message, to its reason.
# The first that matches. `design`: a decision cut it, and the probe will
# never run. `later`: the step that will take it. Anything else is `open`:
# the message is one a program of the language's own could meet too, or
# nobody has said. This table is what the language has decided about
# Perl, as far as the probes ask; a step that takes a construct in takes
# its row out.
N = r"'[^']*'"
REASONS = [
    # ---- by design
    (r'^@_ is not in the language', 'design', 'D17'),
    (r"is an element of perl's own @_ or %_", 'design', 'D17'),
    (r'is read-only: in perl, changing it changes', 'design', 'D17'),
    (r"is its loop's variable, and read-only", 'design', 'D17'),
    (r"is its loop's own element", 'design', 'D17'),
    (r'borrows a variable from outside the loop', 'design', 'D17'),
    (r"^'(our|local|package)' is not in the language$", 'design', 'D19'),
    (r"^'::' hard after", 'design', 'D19'),
    (r"^'(eval|redo|goto|continue|BEGIN|END|require|wantarray|caller)' is not in the language$", 'design', 'D13'),
    (r"^expected a value, found '(eval|caller|wantarray)'$", 'design', 'D13'),
    # D322: the parser names the cut word and its decision. The census keeps
    # the numbers it filed these under.
    (r"^'(eval|wantarray)' is not in the language \(D(20|18)\)$", 'design', 'D13'),
    (r"^'each' is not in the language \(D101\)$", 'design', 'D17'),
    (r"^'bless' is not in the language \(D19\)$", 'design', 'D19'),
    (r"^(say|print) with no argument: perl prints \$_", 'design', 'D85'),
    (r"^'use (feature|strict|warnings)' is not in the language$", 'design', 'D16'),
    (r"^'(use|no) \w+' goes at the top", 'design', 'D16'),
    # (Step 13a: what references reach is D109's name in D76's walk, and
    # making a hop changes the head of its chain, D114.)
    (r"can change what references reach", 'design', 'D109'),
    # (Step 13c: and its part, the scalars references reach, in D77's.)
    (r"can change a scalar that a reference reaches", 'design', 'D109'),
    (r"^the store makes what", 'design', 'D114'),
    (r"^a later part of .* can change .* which an earlier part names", 'design', 'D76'),
    (r"^a later piece of a concatenation", 'design', 'D57'),
    (r"of an assignment of (a concatenation|an interpolated string)", 'design', 'D57'),
    (r"^this can change .* which the list of the loop it is in names", 'design', 'D77'),
    (r"^an assignment of a list is a statement", 'design', 'D78'),
    (r"is not a name a program may declare", 'design', 'D55'),
    (r"outside the block of a (sort|for)", 'design', 'D55'),
    (r"is past the largest integer", 'design', 'D38'),
    (r"starts with a zero: perl reads that as octal", 'design', 'D38'),
    (r"ends with a point", 'design', 'D38'),
    (r"is not a number in the language", 'design', 'D38'),
    # (Before the line below, which would take it: step 20b.)
    (r"^split where one value is wanted, with a pattern that captures", 'design', 'D359'),
    (r"where one value is wanted", 'design', 'D80'),
    (r"^else after unless", 'design', 'D54'),
    (r"^a sub may not be called", 'design', 'D21'),
    (r"^(print|say) is a statement, and has no value", 'design', 'D21'),
    (r"^sort, a blank and a bracket|^'\[' after sort\(\.\.\.\)", 'design', 'D262'),
    (r"here: a my begins a statement", 'design', 'D56'),
    (r"again in one scope", 'design', 'D56'),
    (r"^in a string an index is a whole number or a scalar variable", 'design', 'D91'),
    (r"in a double-quoted string begins a (variable|array), and no name is hard against it", 'design', 'D92'),
    (r"^'\[' hard after .* in a string: another index, to perl; write", 'design', 'D92'),
    (r"with nothing but a constant on its right", 'design', 'D53'),
    (r"perl chains two comparisons", 'design', 'D50'),
    (r"perl takes .* for a file handle", 'design', 'D21'),
    (r"^a line that starts '#!'", 'design', 'D33'),
    (r"only has a value, and nothing is done with it", 'design', 'D15'),
    (r"^'(chop|local|tie|format|write|each)' is not in the language$", 'design', 'D17'),
    (r"^in a string a key is a word or a scalar variable", 'design', 'D99'),
    (r"a slice of a hash, to perl, which is not in a string", 'design', 'D99'),
    (r"^a hash was changed while a foreach is over it", 'design', 'D17'),
    (r"are on one line: across the end of a line", 'design', 'D102'),
    (r"is on one line with them: across the end of a line", 'design', 'D102'),
    (r"which is a string here: perl makes one string of the two", 'design', 'D102'),
    (r"alone in a hash's braces is the string", 'design', 'D102'),
    (r"^a comma in the block of a map, a grep or a sort", 'design', 'D102'),
    (r"perl reads on for (exists|delete|keys|values)'s argument", 'design', 'D102'),
    # Step 16's (D121, D125, D130).
    (r"takes a bracket hard against it, and no other delimiter", 'design', 'D121'),
    (r"in (s)?printf's format$", 'design', 'D125'),
    (r"^(chomp|chop) is a statement here, and has no value", 'design', 'D130'),
    (r"^(chomp|chop) takes one scalar variable here", 'design', 'D130'),
    (r"^expected a value, found '(chop|each)'$", 'design', 'D17'),
    # ---- step 13a's (D108, D110, D112, D113)
    (r"is cut \(D108\)", 'design', 'D108'),
    (r"\(D110\)", 'design', 'D110'),
    (r"^ref before '", 'design', 'D112'),
    (r"perl guesses that it is a new hash", 'design', 'D113'),
    (r"^'\{' first (after|in) (say|print)", 'design', 'D113'),
    (r"^a blank between (two subscripts|a subscript and)", 'design', 'D104'),
    # ---- step 13b's (D108, D114); its own row, `(step 13b)`, went with it
    (r"\(D108\)", 'design', 'D108'),
    (r"^a subscript after ->", 'design', 'D108'),
    (r"D114 refuses it|^'\{' first in the braces of", 'design', 'D114'),
    # ---- step 13d's (D92, D111, D114); its own row, `(step 13d)`, went with it
    (r"\(D111\)", 'design', 'D111'),
    (r"\(D114; perl reads on after braces", 'design', 'D114'),
    (r"^'\{' hard after .* in a string: perl reads on, and does not compile it", 'design', 'D92'),
    (r"^'->.' hard after .* in a string: a dereference of what that gives, to perl, which is no reference", 'design', 'D92'),
    # ---- step 17a's (D171, D173, D174, D177, D178, D187); its own rows,
    # `(step 17)` and `class`, `method` and `field` not in the language,
    # went with it
    (r"\(D171", 'design', 'D171'),
    (r"\(D173\)", 'design', 'D173'),
    (r"\(D174\)", 'later', '18'),
    (r"\(D177", 'design', 'D177'),
    (r"\(D178", 'design', 'D178'),
    (r"\(T411\)|\(T416\)|\(T417\)|\(T419\)", 'design', 'D19'),
    (r"^class needs use experimental 'class'", 'design', 'D16'),
    (r"^an attribute is written hard against its colon|\(T434\)", 'design', 'D178'),
    # ---- later, by the step (step 13c's and 13d's rows went with them)
    # Step 14's (D21, D55, D162, D165, D166); its own rows, `(step 14)`,
    # a sub with no name as a value and `&`, went with it, and `&` after a
    # value is the bitwise operator, step 22's.
    (r"^'&' before a sub's name or a reference: a call by '&' is cut", 'design', 'D21'),
    (r"^->&\*: a call by '&' is cut", 'design', 'D21'),
    (r"out of a sub with no name: perl leaves the loop", 'design', 'D165'),
    (r"in a sub with no name: to perl it is the global", 'design', 'D162'),
    (r"^a sub with no name takes \$\w+, the variable of a loop whose list names", 'design', 'D166'),
    (r"^a bracket after (a call by name|brackets): perl does not compile", 'design', 'D166'),
    (r"after \\&\w+: perl calls \w+ and takes a reference", 'design', 'D166'),
    (r"^__SUB__ outside a sub with no name", 'design', 'D166'),
    (r"is not declared yet: a my is seen from the statement after it", 'design', 'D55'),
    (r"is not perl's: a call through a reference is", 'design', 'D165'),
    (r"^a blank before the bracket of a call through a reference", 'design', 'D104'),
    (r"^'\{' hard after a call through a reference", 'design', 'D104'),
    (r"^after sub comes its signature or its block, found .*: a prototype or an attribute", 'design', 'D165'),
    # (Step 15's rows went with it: `die`, `warn`, `try`, `catch`.)
    (r"^expected a value, found '(sprintf|qw|q|qq|ucfirst|lcfirst|rindex|join|reverse|sprintf|chomp)'$", 'later', '16'),
    (r"^'(printf|chomp|qw|q|qq)' is not in the language$", 'later', '16'),
    # (`bless` is cut by D19: `class` and `new` say it.)
    (r"^'bless' is not in the language$", 'design', 'D19'),
    (r"^expected a value, found 'bless'$", 'design', 'D19'),
    # (Since step 17a the message has the module's whole name, `use Scalar::Util`.)
    # (Since step 18a a capitalised name is a module of the program's own,
    # looked for and not found: perl's own are step 18d's and 23's.)
    # (Before the next row, which took it for a module; D412 cuts it.)
    (r"^'use integer' is not in the language$", 'design', 'D412'),
    (r"^'use [\w:]+' is not in the language(: no \S+ under any -I directory.*)?$", 'later', '18'),
    # (Since step 18d, D350, a list is read once the module is found, so
    # these are a module of a program's own; no probe has one.)
    (r"^use [\w:]+ (and .*: the names of an import are written out|with '.*' in its list: an import is a sub's plain name|\S+: a version of a module is not in the language)", 'later', '18'),
    # Step 22d's (D407 to D412): `use integer` and `times` are cut.
    (r"\(D411\)", 'design', 'D411'),
    (r"\(D407\)", 'design', 'D407'),
    (r"\(D409\)", 'design', 'D409'),
    (r"is perl's string bitwise operator, which is cut \(D204\)", 'design', 'D204'),
    (r"as an operand of '[&|^]': perl warns of a precedence problem", 'design', 'D208'),
    (r"^s?rand before '", 'design', 'D207'),
    (r"^'(finally|defer)' is not in the language|^finally: perl 5.42 warns", 'design', 'D221'),
    # Step 21a's (D211 to D218).
    (r"^a <(STDIN|\$\w+)> alone in a loop's test|^a line read in the test of", 'design', 'D212'),
    (r"^a line read into an element whose", 'design', 'D213'),
    (r"^<<?>>? reads the files named in @ARGV|a bareword file handle, which is not in the language|^'<' where a value begins is a readline or a glob|^STDIN is read by <STDIN>|^expected a value, found 'readline'$", 'design', 'D211'),
    (r"^eof\(\) is the files named in @ARGV|^eof is written with brackets|^eof\(\w+\): eof takes STDIN", 'design', 'D214'),
    # Step 21b's (D270 to D283); its own rows, `21`, are 21c's: file tests,
    # `unlink` and its kin, directories.
    (r"^open (without brackets|with two arguments|with more than three arguments)|^open\(\w+, \.\.\.\): a bareword file handle|^open's second argument is one of the literals", 'design', 'D270'),
    (r"^open's first argument is my \$fh|after open's first argument|^after 'my' in open", 'design', 'D271'),
    (r"^\$\{!\}|^\$!. is an element of perl's own|hard after \$! in a string", 'design', 'D273'),
    (r"after (open|close)\(\.\.\.\): what may follow it as a statement", 'design', 'D274'),
    (r"^(print|say|printf) to a file handle|^(print|say|printf) \{|^a brace first after (print|say|printf)|^',' after the file handle", 'design', 'D278'),
    (r"anything more in the angle brackets is a glob to perl|^eof takes one file handle", 'design', 'D281'),
    (r"after close \$\w+: without brackets|^close\(\) with no file handle", 'design', 'D283'),
    (r"^'(binmode|seek|tell|fileno|truncate|flock|select|read|sysopen|sysread|syswrite|sysseek|getc|pipe|fcntl|ioctl|utime|chmod|chown|umask|link|symlink|readlink)' is not in the language$", 'design', 'D270'),
    (r"^expected a value, found '(binmode|seek|tell|fileno|select|read|getc|sysopen)'$", 'design', 'D270'),
    # Step 21c's (D399 to D404). What it left is refused by name until a
    # program asks (D399): later, with no step of its own.
    (r"\(D399\)", 'later', '21'),
    (r"\(D400\)", 'design', 'D400'),
    (r"\(D403\)", 'design', 'D403'),
    (r"\(D404\)", 'design', 'D404'),
    (r"^my @ARGV: perl takes it", 'design', 'D215'),
    (r"^my %ENV: perl takes it", 'design', 'D216'),
    (r"^exit is a statement, not a value|after exit's argument", 'design', 'D217'),
    (r"stands right after say, print or printf", 'design', 'D218'),
    # (Step 19 took `=~`, `!~` and m// in: these are step 20's.)
    (r"^'(s|tr|y|split)' is not in the language$", 'later', '20'),
    (r"^expected a value, found '(split|s|tr|y)'$", 'later', '20'),
    (r"^(s|tr|y)/// is not in the language yet \(step 20c?\)", 'later', '20'),
    # (Step 20a took tr and y in, D351 to D361: what it refuses.)
    (r"is no place, and this (tr|y) changes what it is given|in brackets before a (tr|y) that changes it", 'design', 'D354'),
    (r"^'!~' with (tr|y)|^'\*\*' after the (tr|y) of|^this tr///r makes a new string|^this tr counts and changes nothing", 'design', 'D355'),
    # (Step 20b took split in, D356, D357, D359.)
    (r"^a string as split's pattern with|^split's pattern is written out|after split's pattern: perl takes|^/g on split's pattern|^a fourth argument of split", 'design', 'D356'),
    (r"^split's limit is made of constants", 'design', 'D357'),
    # (Step 20c took s/// in, D352 to D355, D364.)
    (r"is no place, and this s/// changes what it is given|in brackets before an s/// that changes it", 'design', 'D354'),
    (r"^'!~' with s///|^'\*\*' after the s/// of|^this s///r makes a new string", 'design', 'D355'),
    (r"in a replacement, and the pattern has|in a replacement: perl reads|in a replacement: of the groups|hard after \$[1-9&] in a replacement|in a replacement: of what a match sets|in a replacement between those brackets|is read-only: perl dies, \"Modification of a read-only value|^a sub made in an /e replacement|^in a replacement a group in braces", 'design', 'D352'),
    (r"in an /e replacement|^/ee: perl works the replacement out|^this replacement can change", 'design', 'D353'),
    (r"^s.\.\.\.: an s///'s delimiters|a blank between s and its parts|^an s/// whose pattern is in brackets|^a '#' between the two parts of an s///|^an s/// that never ends", 'design', 'D227'),
    (r"of a (tr|y)\b|after (tr|y)/// is no flag|^(tr|y).\.\.\.: a (tr|y)'s delimiters|a blank between (tr|y) and its lists|^a replacement list longer than the search list|^/d with a replacement as long|^under /c |^a (tr|y) that makes|^a replacement that makes every character itself|^a (tr|y) that never ends|^a (tr|y) whose first part is in brackets", 'design', 'D358'),
    (r"^expected a value, found 'qr'$", 'later', '20'),
    (r"^expected a value, found 'pos'$", 'design', 'D233'),
    (r"is not in the language yet \(D226\)$|is not in the language: of its forms, \(\?:\.\.\.\) is \(D226\)|in a pattern is not in the language yet \(D226\)|is not in the language yet: write \\1 to \\9 \(D226\)|\\N\{NAME\}, in a pattern are not in the language|the flag /\w.* is not in the language \(D226\)", 'later', '19'),
    (r"a variable a match sets, is not in the language", 'design', 'D228'),
    # (Code in a pattern runs code made as the program runs: D20.)
    (r"^code in a pattern is cut$", 'design', 'D20'),
    (r"perl may take it for (a variable|an array) \(D229|anything else is matched as a pattern made as the program runs|the case escapes, and \\Q", 'design', 'D229'),
    (r"a pattern's delimiters are '/' and", 'design', 'D227'),
    (r"^the empty pattern: perl matches the last pattern", 'design', 'D227'),
    (r"^a pattern alone matches \$_", 'design', 'D234'),
    (r"on the left of '[=!]~': perl matches one value|before the left side of '[=!]~': perl warns", 'design', 'D234'),
    (r"\(D231, T55[23]\)|\(D231, T540\)", 'design', 'D231'),
    (r"under /i: perl folds it", 'design', 'D230'),
    (r"a match under /g where one value is wanted|/g with '!~'", 'design', 'D233'),
    (r"\(D236, T542\)|in a pattern \(D236\)", 'design', 'D236'),
    (r"^expected a value, found '(time|localtime|gmtime|rand)'$", 'later', '22'),
    (r"^expected a value, found '(STDOUT|STDIN|open)'$", 'later', '21'),
    (r"^'(finally|defer)' is not in the language|^finally: perl 5.42 warns", 'later', '21'),
    (r"^'exit' is not in the language$", 'later', '21'),
    (r"is a line directive, to perl", 'design', 'D147'),
    (r"^a die (on the left|that is tested)", 'design', 'D146'),
    (r"^'(or|and) die' after a statement", 'design', 'D146'),
    (r"^a (die|warn) in (a statement, a test|the test of a while)", 'design', 'D150'),
    # ---- the open refusals, read (2026-11-27; docs/briefs/census-open/).
    # Each was refused with no step and no decision named; each row says
    # which decision refuses it, or which step will take it. Where the
    # message is one the compiler gives for more than one thing (`after
    # '$' comes a name`), a row also asks the text at the place: the line
    # before it, and from it on (`before`, `after`).
    (r"^(shift|pop) names an array, found '(;|\}|\)|//|,)'", 'design', 'D17'),
    (r"^@_ is not declared", 'design', 'D17'),
    (r"^after '\$' comes a name", 'design', 'D20', None, r"^\$@"),
    (r"^after '[$@%]' comes a name|^expected '[;)]', found ':'$", 'design', 'D19', None, r"^[$@%]::|^::|^:"),
    (r'^after \'\$\' comes a name', 'design', 'D22', None, r'^\$[,"/\\]'),
    (r"^after '\$' comes a name", 'later', '21', None, r"^\$[|0$]|^\$\^[OX]"),
    (r"^after '\$' comes a name", 'later', '19', None, r"^\$\d"),
    (r"^after '\$' comes a name", 'design', 'D21', None, r"^\$\)"),
    (r"^after '@' comes a name", 'design', 'D22', None, r"^@[<>|]"),
    (r"^after '%' comes a name", 'later', '22'),
    (r"^the left side of '[^']+' is a variable, an element", 'design', 'D56'),
    (r"^expected ';', found '(\+\+|--)'$|^'\+\+' is for a variable", 'design', 'D56'),
    (r"^'(or|and)' after a statement joins it|^'=-' with a blank after it|^my under a modifier", 'design', 'D56'),
    (r"^scalar names an array, found '(\(|my)'|^expected '\)', found '='$", 'design', 'D78'),
    (r"^an array among the targets takes every value that is left|^a comma after an assignment's right side|^splice needs brackets", 'design', 'D80'),
    (r"^a target of a list assignment is a variable", 'design', 'D100'),
    (r"is a slice of (keys|indexes) and values|with one key: perl warns", 'design', 'D104'),
    (r"^(map|grep) takes no brackets of its own|first after sort: perl takes a (word|scalar) there", 'design', 'D87'),
    (r"^'no warnings' is written", 'design', 'D16'),
    (r"^'(INIT|CHECK|UNITCHECK)' is not in the language$", 'design', 'D20'),
    (r"^expected a value, found '<'$", 'design', 'D20', None, r"^<DATA>"),
    (r"^(length|lc|uc|ucfirst|lcfirst|ord|chr|defined) needs an argument$", 'design', 'D85'),
    (r"^expected a value, found '(;|\}|for|\])'$", 'design', 'D85', r"(\bprint|\buc|\blength)\s*$"),
    (r"^map's block ends in an expression|^last out of the block of a map|^'\{' first in map's block", 'design', 'D85'),
    (r"a minus hard against one letter is a file test|after print \(\.\.\.\): perl takes the brackets|^printf is a statement, and has no value", 'design', 'D21'),
    (r"^expected a value, found 'prototype'$", 'design', 'D21'),
    (r"^a sub stands at the top level", 'design', 'D72'),
    (r"^after sub \S+ comes its signature", 'design', 'D165'),
    (r"^a list after return is in brackets", 'design', 'D18'),
    (r"^a label is on a loop", 'design', 'D61'),
    (r"^expected a value, found '\*'$", 'design', 'D4'),
    (r"^expected a value, found v\d", 'design', 'D38'),
    (r"^'(lock|select)' is not in the language$", 'design', 'D22'),
    (r"^undef before '\.\.'", 'design', 'D15'),
    (r"^(%ENV|@ARGV) is not declared|^'open' is not in the language$|^expected a value, found '(glob|<)'$", 'later', '21'),
    (r"^'(\^|\^\.|\|)' is not in the language yet", 'later', '19', r"(s/|qr/|split\s*\(?\s*/|=~)"),
    (r"^'(\^|\||&|~|<<|>>)=?' is not in the language yet", 'later', '22'),
    (r"^expected a value, found '(hex|log|oct|exp)'$", 'later', '22'),
    # Step 16d, and what the census's reading asked for (D250 to D262).
    (r"^scalar without brackets takes an array or a hash|^scalar @a before", 'design', 'D250'),
    (r"^\$#\S+ = N is a statement of its own|: the last index is set with =", 'design', 'D251'),
    (r"^undef takes a scalar variable, an element, an array or a hash here|^undef \.\.\. is a statement of its own", 'design', 'D252'),
    (r"with no label in do \{ \} (while|until)|^(my|die) in the test of do \{ \}|^a second modifier after do \{ \}", 'design', 'D253'),
    (r"^substr of \d+ arguments (is a statement of its own|changes its first)", 'design', 'D254'),
    (r"^a line that begins = and a word in the middle|^a line '# line' and a number in POD|^__(END|DATA)__ in the middle|^__FILE__ of a path", 'design', 'D255'),
    (r"^\\F, the fold case|^\\E with no|that has not ended: perl's rules|^\\[ul] inside a run of", 'design', 'D256'),
    (r"' after an assignment of a list: perl tests the count|a statement joined by (or|and) ends there here", 'design', 'D260'),
    (r"^expected a value, found '(pack|unpack)'$", 'later', 'bytes'),
    (r"^'`' is not in the language yet|^expected a value, found 'qx'$", 'later', 'library'),
    (r"^'state' is not in the language$", 'later', 'D160'),
    # And the new corpus's (t/census/import_more.py): perl's pods and the rest.
    (r"^a backslash in qw\(", 'design', 'D121'),
    (r"^a heredoc's terminator is a word|^a blank after '<<': a heredoc's terminator", 'design', 'D123'),
    (r"^'utf8' is not in the language; a call of a sub", 'design', 'D19'),
    (r"^reverse of nothing", 'design', 'D85'),
    (r"^'@' in a double-quoted string begins an array, and no name is hard against it", 'design', 'D92'),
    (r"in a string: perl warns that it is ambiguous", 'design', 'D15'),
    (r"runs into '.*': perl reads a version only before a blank", 'design', 'D38'),
    (r"^after '\$' comes a name", 'later', '21', None, r"^\$(\?|\^V)"),
    (r"^after '\$' comes a name", 'later', '19', None, r"^\$\^N"),
    (r"^\\N\{\.\.\.\} is not an escape", 'design', 'D43'),
]
REASONS = [(re.compile(row[0]), row[1], row[2],
            re.compile(row[3]) if len(row) > 3 and row[3] else None,
            re.compile(row[4]) if len(row) > 4 and row[4] else None) for row in REASONS]

def reason(message, before='', after=''):
    """A refusal's reason, by its message and, for a row that asks, the
    text of its line before the place and from it on."""
    for pattern, kind, ref, b, a in REASONS:
        if pattern.search(message) and (b is None or b.search(before)) and (a is None or a.search(after)):
            return 'open' if kind == 'open' else f'{kind} {ref}'
    return 'open'

def place(path, at):
    """The line a refusal names, cut at its place: (before, after)."""
    try:
        line, col = map(int, at.split(':')[:2])
        text = open(path, encoding='utf-8', errors='replace').read().split('\n')[line - 1]
    except (ValueError, IndexError, OSError):
        return '', ''
    return text[:col - 1], text[col - 1:]

# ---- the judge

def clip(data, n=120):
    text = data.decode('utf-8', 'replace') if isinstance(data, bytes) else data
    return text if len(text) <= n else text[:n] + '...'

def judge(perl, ours):
    """A verdict and what to say of it, from perl's runs (one a seed: each
    None for one that did not end, or (status, stdout, stderr)) and the
    compiled program's run (None, or the same three)."""
    if any(p is None for p in perl):
        return 'UNJUDGED', 'perl does not end'
    if len(set(p[1] for p in perl)) > 1 or len(set(p[0] for p in perl)) > 1:
        return 'UNJUDGED', "perl's output moves with the hash seed"
    status, out, err = perl[0]
    if ours is None:
        return 'WRONG', f'it does not end in {OURS_LIMIT} seconds, and perl does'
    code, mine, said = ours
    if code == 1 and said.startswith(b'fault: '):
        if out.startswith(mine):
            return 'LOUD', re.sub(rb' at \S+ line (\d+)\.\n$', rb' at line \1', said[7:]).decode('utf-8', 'replace')
        return 'WRONG', f'it faults after printing what perl does not: {clip(mine)!r}, where perl prints {clip(out)!r}'
    # The same in all three, whatever the status: an `exit`, or an uncaught
    # `die` that exits with perl's errno (step 21b, D272).
    if (code, mine, said) == (status, out, err) and not said.startswith((b'internal: ', b'fault: ')):
        return 'SAME', ''
    # An uncaught `die`, or a `warn` (step 15; D148): perl's status and
    # stdout, and perl's stderr too, which may hold more, a warning of
    # perl's own: WARNS.
    # (An uncaught `die` exits with perl's errno when that is not 0: step
    # 21b, D272. A fault's status is 1, and its message says so.)
    if (code == 255 or (said and (code == 0 or code == status))) and not said.startswith((b'internal: ', b'fault: ')):
        if status != code:
            return 'WRONG', f'it exits {code}, and perl {status}: {clip(said)!r}'
        if mine != out:
            return 'WRONG', f'it prints {clip(mine)!r}, and perl {clip(out)!r}'
        if said == err:
            return 'SAME', ''
        if len(err) > len(said):
            return 'WARNS', clip(re.sub(rb' at \S+ line (\d+)\.', rb' at line \1.', err.split(b'\n')[0]))
        return 'WRONG', f'it writes {clip(said)!r} on stderr, and perl {clip(err)!r}'
    if code != 0 or said:
        return 'WRONG', f'it breaks: exit {code}, {clip(said)!r}'
    if status != 0:
        return 'WRONG', f'it runs, and perl dies: {clip(err)!r}'
    if mine != out:
        return 'WRONG', f'it prints {clip(mine)!r}, and perl {clip(out)!r}'
    if err:
        return 'WARNS', clip(re.sub(rb' at \S+ line (\d+)\.', rb' at line \1.', err.split(b'\n')[0]))
    return 'SAME', ''

def triple(run):
    return None if run is None else (run.returncode, run.stdout, run.stderr)

def probe(name, knobs):
    """One probe that passes the compiler's front: compiled by the driver,
    run, and judged."""
    path = f'{RUN}/{name}'
    exe = f'{BUILD}/{name[:-3]}'
    os.makedirs(os.path.dirname(exe), exist_ok=True)
    built = subprocess.run(['node', 'bin/curlyc.ts', '-o', exe, path], capture_output=True, text=True)
    try:
        if built.returncode == 1:
            where, _, message = built.stderr.strip().partition(': ')
            return refusal(where.split(':', 1)[1], message, path)
        if built.returncode != 0:
            return {'verdict': 'WRONG', 'why': f'the compiler breaks: {clip(built.stderr)!r}'}
        try:
            perl = [triple(checks.run_perl([], path, {}, seed, checks.PERL_LIMIT)) for seed in checks.SEEDS]
            env = dict(knobs, PATH=os.environ.get('PATH', ''))
            # (In a directory of the run's own, as perl is: step 21b, D282.)
            with checks.run_dir(path, {}) as d:
                ours = triple(checks.run_capped([os.path.abspath(exe)], env, b'', OURS_LIMIT, cwd=d))
        except checks.Runaway as e:
            return {'verdict': 'UNJUDGED', 'why': str(e)}
        verdict, why = judge(perl, ours)
        return {'verdict': verdict, 'why': why} if why else {'verdict': verdict}
    finally:
        for f in (exe, exe + '.c', exe + '.rt.o'):
            if os.path.exists(f):
                os.unlink(f)

def refusal(at, message, path=None):
    before, after = place(path, at) if path else ('', '')
    return {'verdict': 'REFUSED', 'reason': reason(message, before, after), 'at': at, 'why': message}

def names(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, files in os.walk(root) for f in files if f.endswith('.pl'))

def census(only=None):
    """Every probe of run/, or those named, to its verdict."""
    wanted = only or names(RUN)
    front = subprocess.run(['node', 't/census/front.ts'], input=''.join(f'{RUN}/{n}\n' for n in wanted), capture_output=True, text=True)
    assert front.returncode == 0, front.stderr[-2000:]
    found, compile_ = {}, []
    for line in front.stdout.splitlines():
        j = json.loads(line)
        name = os.path.relpath(j['path'], RUN)
        if 'refused' in j:
            found[name] = refusal(j['at'], j['refused'], j['path'])
        else:
            compile_.append(name)
    assert len(found) + len(compile_) == len(wanted), 'the front lost a probe'
    knobs = checks.knobs()
    # One runtime for every probe, built by the first (bin/curlyc.ts,
    # CURLY_RT_OBJ), and removed at the end.
    os.makedirs(BUILD, exist_ok=True)
    shared = os.path.abspath(f'{BUILD}/rt-{os.getpid()}.o')
    os.environ['CURLY_RT_OBJ'] = shared
    try:
        with ThreadPoolExecutor(int(os.environ.get('JOBS', os.cpu_count() or 4))) as pool:
            for name, result in zip(compile_, pool.map(lambda n: probe(n, knobs), compile_)):
                found[name] = result
    finally:
        del os.environ['CURLY_RT_OBJ']
        if os.path.exists(shared):
            os.remove(shared)
    return dict(sorted(found.items()))

def count(root):
    return len(names(root)) if os.path.isdir(root) else 0

def dumps(probes):
    """The file: its counts, and one probe a line."""
    counts = collections.Counter(p['verdict'] for p in probes.values())
    reasons = collections.Counter(p['reason'].split()[0] for p in probes.values() if p['verdict'] == 'REFUSED')
    head = {
        # (5.42, and not which 5.42: the file is written on more than one machine.)
        'perl': 'v5.42',
        'counts': {v: counts.get(v, 0) for v in VERDICTS},
        'refused': {k: reasons.get(k, 0) for k in ('later', 'open', 'design')},
        'by_design': count(BY_DESIGN),
        'not_perl': count(NOT_PERL),
    }
    lines = [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in head.items()]
    body = ',\n'.join(f'    {json.dumps(name)}: {json.dumps(p, ensure_ascii=False)}' for name, p in probes.items())
    return '{\n' + ',\n'.join(lines) + ',\n  "probes": {\n' + body + '\n  }\n}\n'

def sort(probes):
    """A probe refused by design leaves run/ for by-design/, with the
    decision that refuses it written down; returns the rest."""
    kept, moved = {}, []
    for name, p in probes.items():
        if p['verdict'] == 'REFUSED' and p['reason'].startswith('design '):
            os.makedirs(os.path.dirname(f'{BY_DESIGN}/{name}'), exist_ok=True)
            shutil.move(f'{RUN}/{name}', f'{BY_DESIGN}/{name}')
            moved.append((name, p['reason'].split()[1], p['why']))
        else:
            kept[name] = p
    rows = {}
    if os.path.exists(SORTED):
        for line in open(SORTED, encoding='utf-8'):
            if not line.startswith('#'):
                rows[line.split('\t')[0]] = line
    for name, decision, why in moved:
        rows[name] = f'{name}\t{decision}\t{why}\n'
    with open(SORTED, 'w', encoding='utf-8') as f:
        f.write('# The probes the language refuses by design, and are not run (t/census.py --sort writes this file):\n')
        f.write('# the decision, and what the compiler said when the probe was moved. If the language takes back\n')
        f.write('# what refuses one, move it to t/census/run/ and take its line out.\n# probe\tdecision\trefusal\n')
        f.writelines(rows[k] for k in sorted(rows))
    return kept, len(moved)

# ---- what t/checks.py holds the file to

def left_same():
    if not os.path.exists(LEFT):
        return set()
    return {line.split('\t')[0] for line in open(LEFT, encoding='utf-8') if line.strip() and not line.startswith('#')}

def problems(now, before, files, allowed):
    """What is wrong with the census's file: `now` and `before` are the
    file as it is and as the last commit has it (None for none), `files`
    the probes of run/."""
    bad = []
    probes = now['probes']
    if sorted(probes) != sorted(files):
        missing = sorted(set(files) - set(probes))[:3]
        extra = sorted(set(probes) - set(files))[:3]
        bad.append(f'{JSON}: not the probes of {RUN}/ (not in the file: {missing}; not in run/: {extra}); `make census`')
    counts = collections.Counter(p['verdict'] for p in probes.values())
    if {v: counts.get(v, 0) for v in VERDICTS} != now.get('counts'):
        bad.append(f'{JSON}: its counts are not its probes\'; `make census` writes the file, and nothing else does')
    for name, p in probes.items():
        if p['verdict'] not in VERDICTS:
            bad.append(f'{JSON}: {name} has the verdict {p["verdict"]}, which is none')
        if p['verdict'] == 'WRONG':
            bad.append(f'census: {name} is WRONG: {p.get("why", "")}')
    if before is not None:
        for name, p in before['probes'].items():
            if p['verdict'] == 'SAME' and name not in allowed and probes.get(name, {}).get('verdict') != 'SAME':
                what = probes[name]['verdict'] if name in probes else 'gone'
                bad.append(f'census: {name} was SAME in the last commit and is {what}: a probe leaves SAME by a decision, named in {LEFT}')
    return bad

def check():
    if not os.path.exists(JSON):
        return [f'{JSON}: not there; `make census`']
    now = json.load(open(JSON, encoding='utf-8'))
    old = subprocess.run(['git', 'show', f'HEAD:{JSON}'], capture_output=True, text=True)
    before = json.loads(old.stdout) if old.returncode == 0 else None
    bad = problems(now, before, names(RUN), left_same())
    listed = set()
    if os.path.exists(SORTED):
        listed = {line.split('\t')[0] for line in open(SORTED, encoding='utf-8') if not line.startswith('#')}
    for name in names(BY_DESIGN) if os.path.isdir(BY_DESIGN) else []:
        if name not in listed:
            bad.append(f'{BY_DESIGN}/{name}: no decision in {SORTED}; a probe is moved there by `t/census.py --sort`, never by hand')
    return bad

# ---- the census's own tests

def self_test():
    """The judge on each kind of run, the reasons, and the check broken
    each way it guards against: every line an assertion."""
    ok, clean = (0, b'1\n2\n', b''), [(0, b'1\n2\n', b'')] * 8
    cases = [
        ('SAME', clean, ok),
        ('WARNS', [(0, b'1\n2\n', b'Use of uninitialized value at t/x.pl line 3.\n')] * 8, ok),
        ('LOUD', clean, (1, b'1\n', b'fault: division by zero at t/x.pl line 2.\n')),
        ('LOUD', clean, (1, b'', b'fault: division by zero at t/x.pl line 1.\n')),
        ('WRONG', clean, (1, b'1\n3\n', b'fault: division by zero at t/x.pl line 2.\n')),
        ('WRONG', clean, (0, b'1\n3\n', b'')),
        ('WRONG', clean, (0, b'1\n', b'')),
        ('WRONG', clean, (0, b'1\n2\n3\n', b'')),
        ('WRONG', clean, None),
        ('WRONG', clean, (2, b'1\n2\n', b'internal: a string that was collected\n')),
        ('WRONG', clean, (-11, b'1\n2\n', b'')),
        ('WRONG', clean, (0, b'1\n2\n', b'something on stderr\n')),
        ('WRONG', [(255, b'1\n2\n', b'Died at t/x.pl line 3.\n')] * 8, ok),
        # Step 15: a die and a warn, with perl's stderr.
        ('SAME', [(255, b'1\n', b'x at t/x.pl line 3.\n')] * 8, (255, b'1\n', b'x at t/x.pl line 3.\n')),
        ('SAME', [(0, b'1\n', b'w\n')] * 8, (0, b'1\n', b'w\n')),
        ('WRONG', [(255, b'1\n', b'x at t/x.pl line 3.\n')] * 8, (255, b'1\n', b'x at t/x.pl line 4.\n')),
        ('WRONG', [(34, b'1\n', b'x\n')] * 8, (255, b'1\n', b'x\n')),
        ('WRONG', [(255, b'1\n2\n', b'x\n')] * 8, (255, b'1\n', b'x\n')),
        ('WARNS', [(255, b'', b'Use of uninitialized value in die at t/x.pl line 3.\nx\n')] * 8, (255, b'', b'x\n')),
        # Step 21b: an uncaught die exits with perl's errno (D272), and an
        # exit with what it is given.
        ('SAME', [(2, b'1\n', b'no: x\n')] * 8, (2, b'1\n', b'no: x\n')),
        ('SAME', [(3, b'1\n', b'')] * 8, (3, b'1\n', b'')),
        ('WRONG', [(2, b'1\n', b'no: x\n')] * 8, (25, b'1\n', b'no: x\n')),
        ('WRONG', [(25, b'1\n', b'x\n')] * 8, (255, b'1\n', b'x\n')),
        ('UNJUDGED', clean[:7] + [(0, b'2\n1\n', b'')], ok),
        ('UNJUDGED', clean[:7] + [None], ok),
        ('UNJUDGED', clean[:7] + [(0, b'2\n1\n', b'')], (0, b'9\n', b'')),
    ]
    failed = []
    for n, (want, perl, ours) in enumerate(cases):
        got = judge(perl, ours)[0]
        if got != want:
            failed.append(f'judge, case {n}: {got}, not {want}')
    for message, want in (
        ('@_ is not in the language: a sub has a signature (D17)', 'design D17'),
        ('in a string a key is a word or a scalar variable, hard against its braces (D99): take the key into a my first', 'design D99'),
        ("a comma in the block of a map, a grep or a sort: put the list in brackets, map { ($_ => 1) } ...", 'design D102'),
        ("s/// is not in the language yet (step 20c)", 'later 20'),
        ("what stands left of '=~' is no place, and this s/// changes what it is given: perl does not compile it, \"Can't modify\" (D354); /r gives the new string, s/.../.../r", 'design D354'),
        ("$2 in a replacement, and the pattern has one group: perl gives undef, and warns (T898, D352)", 'design D352'),
        ("a ';' in an /e replacement: it is one expression here (D353), and perl keeps the last statement's value; work the rest out before, into a my", 'design D353'),
        ("s|...: an s///'s delimiters are '/' and, around each part, a bracket (D227's rule, T901): s/.../.../ or s{...}{...}", 'design D227'),
        ("this statement only has a value, and nothing is done with it: perl is silent of the constants 0 and 1 there (D361); for 1 while COND; write while (COND) { }", 'design D15'),
        ("'$' in the search list of a tr: tr interpolates nothing, so perl takes it for the character (T902); write \\$ for it", 'design D358'),
        ("this tr counts and changes nothing, and nothing is done with its count", 'design D355'),
        ("a string as split's pattern with '.' in it: perl reads the string as a pattern, where '.' means something (D356, E24-split-dot); write the pattern, /.../", 'design D356'),
        ("split where one value is wanted, with a pattern that captures: perl's count is not its list's (T912, D359); take the list into an array and count that", 'design D359'),
        ("lookaround is not in the language yet (D226)", 'later 19'),
        ("$1, a variable a match sets, is not in the language: a match where a list is wanted gives what it captured, my ($x) = $s =~ /(...)/; (D228, T554)", 'design D228'),
        ("a '$' in a pattern that is not at its end, or before ')' or '|': perl may take it for a variable (D229, T550); write \\$ for the character", 'design D229'),
        ("@$ before a name is cut (D108): an array through a reference is written $r->@* or @{ $r }", 'design D108'),
        ("this can change a scalar that a reference reaches, which the list of the loop it is in names: perl's loop walks the variable itself; take the value into a my before the loop", 'design D109'),
        ("a word alone in @{ ... } is the name of a variable, to perl (@{true} is @true): D114 refuses it; name a variable, @{ $r }", 'design D114'),
        ("an arrow after the braces of a dereference: to perl it is an array used as a reference, which dies (D108); write the arrow after the reference itself", 'design D108'),
        ("'[' hard after $r->@* in a string: a subscript after the whole array through a reference is refused (D114; perl reads on after braces, and after a postfix form it is text); write $r->@*\\[", 'design D114'),
        ("@{[ in a string puts code in it, which is cut (D111): work the value out before the string, into a my, and put that in it", 'design D111'),
        ("'[' hard after $#a in a string: another index, to perl; write $#a\\[", 'design D92'),
        ("a later part of say's list can change what references reach, which an earlier part names: perl reads it after the change; take the value into a my first", 'design D109'),
        ("expected ';', found '{'", 'open'),
        ('a message no table has', 'open'),
    ):
        if reason(message) != want:
            failed.append(f'reason of {message!r}: {reason(message)}, not {want}')
    # A row that asks the text at the place (the open refusals, read).
    placed = (
        ("after '$' comes a name: a letter or '_', then letters, digits and '_'", 'my $e = ', '$@;', 'design D20'),
        ("after '$' comes a name: a letter or '_', then letters, digits and '_'", '', '$, = "-";', 'design D22'),
        ("after '$' comes a name: a letter or '_', then letters, digits and '_'", 'print ', '$1 ', 'later 19'),
        ("after '$' comes a name: a letter or '_', then letters, digits and '_'", 'print ', '$% ', 'open'),
        ("the left side of '=' is a variable, an element, an array, a hash, or a list of them in brackets", '($x = 1) ', '= 2;', 'design D56'),
    )
    for message, before, after, want in placed:
        if reason(message, before, after) != want:
            failed.append(f'reason of {message!r} at {after!r}: {reason(message, before, after)}, not {want}')
    same, refused = {'verdict': 'SAME'}, {'verdict': 'REFUSED', 'reason': 'open', 'at': '1:1', 'why': 'x'}
    def file(probes):
        counts = collections.Counter(p['verdict'] for p in probes.values())
        return {'counts': {v: counts.get(v, 0) for v in VERDICTS}, 'probes': probes}
    good = file({'a.pl': same, 'b.pl': refused})
    checks_ = [
        ('a file as it should be', problems(good, good, ['a.pl', 'b.pl'], set()), 0),
        ('no last commit', problems(good, None, ['a.pl', 'b.pl'], set()), 0),
        ('a probe of run/ not in the file', problems(good, good, ['a.pl', 'b.pl', 'c.pl'], set()), 1),
        ('a probe in the file and not in run/', problems(good, good, ['a.pl'], set()), 1),
        ('a WRONG', problems(file({'a.pl': same, 'b.pl': {'verdict': 'WRONG', 'why': 'x'}}), good, ['a.pl', 'b.pl'], set()), 1),
        ('a SAME that is refused now', problems(file({'a.pl': refused, 'b.pl': refused}), good, ['a.pl', 'b.pl'], set()), 1),
        ('a SAME that is refused now, by a decision', problems(file({'a.pl': refused, 'b.pl': refused}), good, ['a.pl', 'b.pl'], {'a.pl'}), 0),
        ('a SAME that is gone', problems(file({'b.pl': refused}), good, ['b.pl'], set()), 1),
        ('a refusal that is SAME now', problems(file({'a.pl': same, 'b.pl': same}), good, ['a.pl', 'b.pl'], set()), 0),
        ('counts that are not the probes\'', problems(dict(good, counts=dict(good['counts'], SAME=5)), good, ['a.pl', 'b.pl'], set()), 1),
        ('a verdict there is none of', problems(file({'a.pl': same, 'b.pl': {'verdict': 'FINE'}}), None, ['a.pl', 'b.pl'], set()), 1),
    ]
    for what, bad, want in checks_:
        if len(bad) != want:
            failed.append(f'check, {what}: {len(bad)} problems, not {want}: {bad}')
    total = len(cases) + 6 + len(placed) + len(checks_)
    return failed, total

def main(argv):
    os.chdir(ROOT)
    if argv == ['--self']:
        failed, total = self_test()
        for f in failed:
            print(f'FAIL {f}')
        print(f'census: {total} tests of the census itself, {len(failed)} failed')
        sys.exit(1 if failed else 0)
    if checks.perl_problem():
        sys.exit(f'census: {checks.perl_problem()}')
    only = [a for a in argv if not a.startswith('--')]
    probes = census(only or None)
    if only:
        for name, p in probes.items():
            print(name, json.dumps(p, ensure_ascii=False))
        return
    moved = 0
    if '--sort' in argv:
        probes, moved = sort(probes)
    open(JSON, 'w', encoding='utf-8').write(dumps(probes))
    counts = collections.Counter(p['verdict'] for p in probes.values())
    print(f'census: {len(probes)} probes: ' + ', '.join(f'{counts.get(v, 0)} {v}' for v in VERDICTS)
          + (f'; {moved} moved to by-design/' if moved else '') + f'; {count(BY_DESIGN)} refused by design and {count(NOT_PERL)} that perl stops at are not run')
    for name, p in probes.items():
        if p['verdict'] == 'WRONG':
            print(f'WRONG {name}: {p.get("why", "")}')
    sys.exit(1 if counts.get('WRONG') else 0)

if __name__ == '__main__':
    main(sys.argv[1:])

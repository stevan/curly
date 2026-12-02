# The independent review of step 18a's build (2026-12-02)

A reader who wrote none of the build, given the account of it
(`PLAN-ARCHIVE.md`, "18a, as built"), D344 to D346, the language's page
and perl, asked for a program that compiles, runs and differs, a crash,
or an untrue statement. About 330 programs, each held to perl on stdout,
stderr and the exit status, with the collector's knobs. Each directory
here is a finding's files and its `run.sh`; `cmp.sh DIR` is the reader's
differ. The builder reran each before recording it.

| Finding | Kind | Directory | Answer |
|---|---|---|---|
| 1. A package's sub named as a class or a role: perl calls it for the bare name | WRONG | `w1/`, `w2/`, `w4/`, `w5/`, `w6/` | T876: refused |
| 2. A chain of `use` a thousand files deep | WRONG | `deep1000/` (its `run.sh` writes the files) | T878: refused |
| 3. Files under `-I` that perl's preamble looks for and `%INC` never showed; the `.pmc` of a preamble file | WRONG | `pre_Encode_ConfigLocal_pm/`, `pre_Log_Agent_pm/`, `pre_strict_pmc/` | T877: refused |
| 4. `return` at a module's top level refused with a message untrue of a module; a module's last `0;` or `"true";` | false refusal | | The message mended; the refusals stand (D346(g), (h)) |
| 5. `-I` of no directory refused, where perl passes over it | false refusal | | Stands, and said (D346(a)) |
| 6. The counts of tests in the account and the log | the documents | | Mended |
| 7. The rule for a sub beside a class read narrower than the danger | the documents | | Finding 1 |
| 8. "a file handle it held is closed" | the documents | `hd/` | `LANGUAGE.md` says what happens to a read handle (D279) |

Held: the order of running (60 random graphs of 3 to 9 modules, a
7-file diamond in 13 variants, 120 modules with a chain of 120); the
`die`'s tail in 45 shapes; lines and files in a `warn`, a `die` and a
fault in 70; file variables and those let go; packages, 57 odd names
and 66 names of subs; classes and roles across files, a `:repr` sketch
split into five modules; the rule for what a file names; the loader
and 28 spellings of `-I`; `use open`, stdin, `@ARGV`, `%ENV`; 11 of the
larger programs under clang with the sanitizers. No crash of the
compiler and no segmentation fault.

# The runtime illustrated

`make guts` builds `build/guts.html`: the runtime's memory and execution
drawn, in the manner of PerlGuts Illustrated. Part one is memory at rest
(values, strings, arrays, references, hashes), part two the runtime
running (a call, a collection, a `die`, a sort), part three objects
(instances, classes, roles, representations), part four modules (one
program from many files, a file and a line in one word, the `use` lines
a `die` names). Open the file in a browser;
it needs nothing but itself and Google's fonts.

## What the build checks

A picture of a runtime goes wrong silently when the runtime moves. So the
page states as little as it can, and the build learns the rest:

| What the page shows | Where it comes from | The build fails when |
|---|---|---|
| A struct's size, a field's offset, a tag's number, a constant | `layout.c`, which includes `runtime/rt.c` and prints them as JSON | `layout.c` does not compile (a field it names is gone) |
| A program | `examples/NAME.pl`, and its modules in `examples/NAME.lib/`, given as `-I NAME.lib` to the compiler and to perl; put into the page without its pragmas, or whole and numbered when the page shows it file by file | it does not compile, or its stdout, stderr or exit status is not its oracle's: perl 5.42, the roles perl (D334) for a role in any of its files, the referee of imports (D350) for an `:export`, the referee of representations (D338) for `:repr` |
| A program's output, a `die`'s message | the run above | as above |
| A function's frame size, which `deep` is worked out from | the example's generated C | the page's `guts-assumes` says otherwise |
| Quoted C | `listings/NAME.txt` | a line is not in the C it says it quotes, once `RT_UNUSED` is dropped and blanks squeezed; a `//` line is the page's own |
| Anything else the drawings take as given (class item numbers, the core's order, a slot count a stepper is written for) | `guts-assumes` in `page.html` | the build has another value |

A listing's first line says what it quotes: `# source: example NAME` (that
example's generated C) or `# source: runtime/FILE`. Each line after it is
`ID<tab>text`; the steppers highlight lines by ID.

## What it does not check

The steppers' states (what each slot and block holds at each step), the
order of blocks on the heap list, and the prose are written by hand from
the listings. A line found in its source proves the line exists, not that
the lines around it are in that order. A trace mode in the runtime could
write the states; it is machinery, and not built.

## Changing it

Edit `docs/guts/page.html`, then `make guts`. To draw from a new program,
add it to `examples/`; to quote C, add a listing. When the build says an
assumption no longer holds, redraw what depends on it before changing the
number. `--fragment PATH` also writes the page without its document
wrapper, as the Artifact tool publishes it.

// For t/checks.py's `erasure` check (step 25a, D371): every file named on
// stdin, one a line (a module's as `PATH<tab>Its::Name`), and how many
// tokens of an annotation the parser found in it; `refused` for a file it
// does not read. One process for the whole tree.
import { readFileSync } from 'node:fs';
import { lex } from '../../compiler/src/lexer.ts';
import { parse } from '../../compiler/src/parser.ts';

for (const line of readFileSync(0, 'utf8').split('\n')) {
    if (line === '') continue;
    const [path, module] = line.split('\t');
    let found: string;
    try {
        found = String(parse(lex(readFileSync(path!, 'utf8')), path, module).erased?.length ?? 0);
    } catch {
        found = 'refused';
    }
    console.log(`${path}\t${found}`);
}

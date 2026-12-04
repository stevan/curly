// The erasure (step 25a; D365, D371): a file with every token of an
// annotation made blanks, each character one blank, so that every line and
// column of what is left is where it was and perl's messages name the
// lines the source has. What is left is the Perl the file was written
// over; perl referees an annotated program through it.
//
//   my Int $n = f(2);  sub f(Int $x) returns Int { $x }
//   my     $n = f(2);  sub f(    $x)             { $x }
//
// Nothing is read here: the parser says which tokens are annotations
// (`Program.erased`), and a type is written on one line, so no newline
// and no comment is ever inside what is blanked (T944). Columns count
// code points, as the lexer's do.
import type { Program } from './ast.ts';

export const erase = (text: string, erased: NonNullable<Program['erased']>): string => {
    if (erased.length === 0) return text;
    const lines = text.split('\n');
    const byLine = new Map<number, { col: number; length: number }[]>();
    for (const e of erased) byLine.set(e.pos.line, [...(byLine.get(e.pos.line) ?? []), { col: e.pos.col, length: e.length }]);
    for (const [line, spans] of byLine) {
        const points = [...lines[line - 1]!];
        for (const s of spans) for (let k = s.col - 1; k < s.col - 1 + s.length; k++) points[k] = ' ';
        lines[line - 1] = points.join('');
    }
    return lines.join('\n');
};

// The TypeScript side: each case from stdin, one a line, through
// compiler/src/trans.ts's compileTrans, and its table or its refusal.
// A case is ten fields, tab-separated; the two lists are code points in
// decimal joined by '.', so that a newline or a tab in one is no trouble.
import { readFileSync } from 'node:fs';
import { compileTrans } from '../../../compiler/src/trans.ts';
import { CompileError } from '../../../compiler/src/errors.ts';

const dec = (s: string): string => (s === '' ? '' : s.split('.').map(n => String.fromCodePoint(Number(n))).join(''));
const out: string[] = [];
for (const line of readFileSync(0, 'utf8').split('\n')) {
    if (line === '') continue;
    const [word, s, sl, sc, r, rl, rc, flags, fl, fc] = line.split('\t');
    try {
        const t = compileTrans(word!, dec(s!), { line: +sl!, col: +sc! }, dec(r!), { line: +rl!, col: +rc! }, flags!, { line: +fl!, col: +fc! });
        out.push(`ok ${t.mode} c=${t.complement ? 1 : 0} ck=${t.ckind} cto=${t.cto} s=${t.squeeze ? 1 : 0} ranges=${t.ranges.join(',')}`);
    } catch (e) {
        if (!(e instanceof CompileError)) throw e;
        out.push(`refused ${e.line}:${e.col} ${e.message}`);
    }
}
process.stdout.write(out.join('\n') + '\n');

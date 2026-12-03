// Every tr and y the lexer finds in the golden tests, the examples and the
// census's probes, as cases for dump.ts and the port; then generated ones.
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { lex } from '../../../compiler/src/lexer.ts';

const ROOT = fileURLToPath(new URL('../../../', import.meta.url));

const enc = (s: string): string => [...s].map(c => c.codePointAt(0)).join('.');
const seen = new Set<string>();
const cases: string[] = [];
const add = (word: string, s: string, sp: { line: number; col: number }, r: string, rp: { line: number; col: number }, flags: string, fp: { line: number; col: number }): void => {
    const c = [word, enc(s), sp.line, sp.col, enc(r), rp.line, rp.col, flags, fp.line, fp.col].join('\t');
    if (!seen.has(c)) { seen.add(c); cases.push(c); }
};
const walk = (dir: string): string[] => readdirSync(dir).flatMap(n => {
    const p = join(dir, n);
    return statSync(p).isDirectory() ? walk(p) : p.endsWith('.pl') || p.endsWith('.pm') ? [p] : [];
});
let files = 0;
for (const root of [join(ROOT, 't'), join(ROOT, 'examples'), join(ROOT, 't/census/run')]) {
    for (const f of walk(root)) {
        let tokens;
        try { tokens = lex(readFileSync(f, 'utf8')); } catch { continue; }
        files += 1;
        for (const t of tokens) if (t.kind === 'trans') add(t.word, t.search, t.searchPos, t.replacement, t.replacementPos, t.flags, t.flagsPos);
    }
}
const found = cases.length;
// Generated: lists drawn from the characters and escapes that matter, and
// every set of flags, a few repeated or unknown.
let seed = 7;
const rnd = (n: number): number => { seed ^= seed << 13; seed >>>= 0; seed ^= seed >>> 17; seed ^= seed << 5; seed >>>= 0; return seed % n; };
const PIECES = ['a', 'b', 'c', 'z', 'A', 'Z', '0', '9', '-', '-', 'a-z', 'A-Z', '0-9', 'z-a', '\\-', '\\\\', '\\n', '\\t', '\\x41', '\\x{e9}', '\\x{100}', '\\x{2022}', '\\101', '\\o{101}', '\\N{U+263A}', '\\d', '\\U', '$', '@', ' ', 'é', 'Ā', '•', '\\x4', '\\x{}', '\\18', '.', '/', 'a-c-e', '\\x{d800}', '\\', '\n'];
const FLAGS = ['', '', '', 'c', 'd', 's', 'r', 'cd', 'cs', 'ds', 'cds', 'r', 'cr', 'dd', 'q', 'sr'];
// With CLEAN set, only what the language takes: characters, ranges upward,
// the escapes it reads, and flags given once.
if (process.env.CLEAN) {
    PIECES.splice(0, PIECES.length, 'a', 'b', 'c', 'z', 'A', 'Z', '0', '9', '-', 'a-z', 'A-Z', '0-9', 'b-y', '\\-', '\\\\', '\\n', '\\t', '\\x41', '\\x{e9}', '\\x{2022}', '\\101', ' ', '\u00e9', '\u2022', '.', '_');
    FLAGS.splice(0, FLAGS.length, '', '', 'c', 'd', 's', 'r', 'cs', 'ds', 'cds', 'sr');
}
for (let n = 0; n < Number(process.argv[2] ?? 6000); n++) {
    const list = (max: number): string => { let s = ''; const k = rnd(max + 1); for (let j = 0; j < k; j++) s += PIECES[rnd(PIECES.length)]; return s; };
    add(rnd(4) === 0 ? 'y' : 'tr', list(4), { line: 3, col: 10 }, list(3), { line: 3, col: 20 }, FLAGS[rnd(FLAGS.length)]!, { line: 3, col: 30 });
}
process.stderr.write(`${files} files lexed, ${found} distinct tr found, ${cases.length - found} generated\n`);
process.stdout.write(cases.join('\n') + '\n');

// front.ts ROOT OUT FILES...: each file's generated C (sha) or refusal, one JSON line each; run with cwd = the repo so paths match
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const [root, outp, ...files] = process.argv.slice(2);
const { lex } = await import(root + '/compiler/src/lexer.ts');
const { parse } = await import(root + '/compiler/src/parser.ts');
const { check } = await import(root + '/compiler/src/checker.ts');
const { load, locate } = await import(root + '/compiler/src/load.ts');
const { compose } = await import(root + '/compiler/src/compose.ts');
const { resolve } = await import(root + '/compiler/src/resolver.ts');
const { generate } = await import(root + '/compiler/src/codegen.ts');
const { typecheck } = await import(root + '/compiler/src/types.ts');
const fs = {
    kind: (path: string) => { try { const s = statSync(path); return s.isFile() ? 'file' : s.isDirectory() ? 'dir' : undefined; } catch { return undefined; } },
    list: (dir: string) => { try { return readdirSync(dir); } catch { return []; } },
    read: (path: string) => ({ text: readFileSync(path).toString('utf8') }),
};
const out: string[] = [];
for (const src of files) {
    let r: string;
    try {
        const text = readFileSync(src).toString('utf8');
        const incs = [...text.matchAll(/^# inc: (.*)$/mg)].flatMap(m => m[1]!.split(/\s+/));
        const program = compose(load(parse(lex(text), src, undefined, locate(incs, fs)), src, incs, fs));
        const names = resolve(program);
        check(program, names);
        const c = generate(program, typecheck(program, names), src);
        r = 'C ' + createHash('sha1').update(c).digest('hex');
    } catch (e: any) {
        r = e?.constructor?.name === 'CompileError' ? `R ${e.line}:${e.col}: ${e.message}` : `X ${String(e?.stack ?? e).slice(0, 300)}`;
    }
    out.push(JSON.stringify([src, r]));
}
writeFileSync(outp, out.join('\n') + '\n');

#!/usr/bin/env node
// The driver: lex, parse, check, generate C next to the output, compile
// it and the runtime, link them. `node bin/curlyc.ts -o out file.pl`.
// Exit codes: 0 ok; 1 a refusal (`FILE:LINE:COL: message`, and no binary);
// 2 usage, the toolchain, or a file it can't read or write.
import { existsSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { lex } from '../compiler/src/lexer.ts';
import { parse } from '../compiler/src/parser.ts';
import { check } from '../compiler/src/checker.ts';
import { incFault, load, locate } from '../compiler/src/load.ts';
import type { Files } from '../compiler/src/load.ts';
import { compose } from '../compiler/src/compose.ts';
import { resolve } from '../compiler/src/resolver.ts';
import { generate } from '../compiler/src/codegen.ts';
import { CompileError } from '../compiler/src/errors.ts';
import { erase } from '../compiler/src/erase.ts';
import { typecheck } from '../compiler/src/types.ts';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const usage = () => { console.error('usage: curlyc [-I dir]... -o out file.pl\n       curlyc --erase [--module Name] file'); process.exit(2); };

// `-I DIR` or `-IDIR`, any number of times (step 18a, D344): where the
// program's own modules are, as perl's -I says it.
const incs: string[] = [];
const args: string[] = [];
{
    const given = process.argv.slice(2);
    for (let k = 0; k < given.length; k++) {
        const a = given[k]!;
        if (a === '-I') { if (k + 1 >= given.length) usage(); incs.push(given[++k]!); }
        else if (a.startsWith('-I')) incs.push(a.slice(2));
        else args.push(a);
    }
}
// `--erase FILE` (step 25a, D365): the file with its annotations made
// blanks, on stdout, and nothing compiled. A module's file is read as the
// module it is: `--module Geo::Point`.
if (args[0] === '--erase') {
    const named = args[1] === '--module' ? args[2] : undefined;
    const file = named === undefined ? args[1] : args[3];
    if (file === undefined || args.length !== (named === undefined ? 2 : 4)) usage();
    let source: Buffer;
    try { source = readFileSync(file!); }
    catch (e) { console.error(`curlyc: can't read ${file}: ${(e as Error).message}`); process.exit(2); }
    const whole = source.toString('utf8');
    try {
        process.stdout.write(erase(whole, parse(lex(whole), file, named).erased ?? []));
    } catch (e) {
        if (e instanceof CompileError) { console.error(`${file}:${e.line}:${e.col}: ${e.message}`); process.exit(1); }
        throw e;
    }
    process.exit(0);
}
const at = args.indexOf('-o');
if (at < 0 || args.length !== 3) usage();
const out = args[at + 1]!;
const src = args.find((a, i) => i !== at && i !== at + 1)!;
if (out.startsWith('-')) usage();

let bytes: Buffer;
try { bytes = readFileSync(src); }
catch (e) { console.error(`curlyc: can't read ${src}: ${(e as Error).message}`); process.exit(2); }

// The source is UTF-8 (D24), and a file that isn't is refused here, at
// the first byte that isn't: decoded leniently it would be U+FFFD, which
// is a character a string may hold. (Bytes that don't come back the same
// from a decoding and an encoding weren't UTF-8.)
const decode = (bytes: Buffer): { text: string } | { bad: { line: number; col: number } } => {
    const text = bytes.toString('utf8');
    const back = Buffer.from(text, 'utf8');
    if (back.equals(bytes)) return { text };
    let at = 0;
    while (at < bytes.length && bytes[at] === back[at]) at += 1;
    const before = bytes.subarray(0, at).toString('utf8').split('\n');
    return { bad: { line: before.length, col: [...before.at(-1)!].length + 1 } };
};
const decoded = decode(bytes);
if ('bad' in decoded) {
    rmSync(out, { force: true });
    console.error(`${src}:${decoded.bad.line}:${decoded.bad.col}: a byte that is not UTF-8`);
    process.exit(1);
}
const text = decoded.text;

// The file system as the loader asks of it (load.ts). A link is what it
// points at, as it is to perl, and one that points at nothing is nothing.
const fs: Files = {
    kind: path => { try { const s = statSync(path); return s.isFile() ? 'file' : s.isDirectory() ? 'dir' : undefined; } catch { return undefined; } },
    list: dir => { try { return readdirSync(dir); } catch { return []; } },
    read: path => decode(readFileSync(path)),
};
for (const dir of incs) {
    const fault = incFault(dir, fs);
    // A refusal of the program as it is set up, which has no line: the
    // main file's first.
    if (fault !== undefined) { rmSync(out, { force: true }); console.error(`${src}:1:1: ${fault}`); process.exit(1); }
}

// A refusal leaves no binary (D13), an old one included: a test that ran
// the last build's would pass for a program that no longer compiles.
let c: string;
// Each file's path, by its number, for a refusal in a module.
let paths: string[] = [];
try {
    // Roles composed into the classes that do them first (step 17b, D332).
    // And before that the program's own modules, found and read (step 18a).
    const program = compose(load(parse(lex(text), src, undefined, locate(incs, fs)), src, incs, fs));
    paths = (program.files ?? []).map(f => f.path);
    // The passes in D29's order: names, then the rules, then the C.
    const names = resolve(program);
    check(program, names);
    // The types (step 25a): what is refused, and what the C tests.
    c = generate(program, typecheck(program, names), src);
} catch (e) {
    try { rmSync(out, { force: true }); } catch { /* not a file of ours to remove */ }
    if (e instanceof CompileError) {
        console.error(`${e.file === 0 ? src : e.path ?? paths[e.file] ?? src}:${e.line}:${e.col}: ${e.message}`);
        process.exit(1);
    }
    // The passes walk the tree by recursion, and Node's stack holds a few
    // thousand levels: brackets that deep, or an expression of that many
    // terms. Not a refusal (the program may be fine), but not a mystery.
    if (e instanceof RangeError && /call stack/i.test(e.message)) { console.error(`curlyc: ${src} nests too deeply for the compiler: an expression of thousands of terms, or of brackets`); process.exit(2); }
    console.error(`curlyc: internal error: ${(e as Error).stack}`); process.exit(2);
}

try { writeFileSync(`${out}.c`, c); }
catch (e) { console.error(`curlyc: can't write ${out}.c: ${(e as Error).message}`); process.exit(2); }

// The runtime is compiled for speed and the program is not: its C is a
// long run of calls with nothing in it to optimize, and gcc at -O1 takes
// more than proportionally longer over a long function (36 seconds for
// ten thousand statements, against 6 at -O0).
const cc = (process.env.CURLY_CC ?? 'cc').split(' ');
const run = (args: string[]): void => {
    const r = spawnSync(cc[0]!, [...cc.slice(1), '-Wall', `-I${join(root, 'runtime')}`, ...args], { stdio: 'inherit' });
    if (r.error) { console.error(`curlyc: can't run ${cc[0]}: ${r.error.message}`); process.exit(2); }
    if (r.status !== 0) process.exit(2);
};
// CURLY_RT_OBJ names a runtime already compiled, for a caller that
// compiles many programs with one compiler and one runtime (the oracle
// check): built there the first time, by way of a file of this process's
// own so that two drivers at once never link half a file, and linked as
// it is after that. The caller removes it when the runtime may have
// changed. Unset, every build compiles the runtime afresh.
const shared = process.env.CURLY_RT_OBJ;
let rt = `${out}.rt.o`;
if (shared) {
    rt = shared;
    if (!existsSync(shared)) {
        const mine = `${shared}.${process.pid}`;
        run(['-O1', '-c', '-o', mine, join(root, 'runtime', 'rt.c')]);
        renameSync(mine, shared);
    }
} else {
    run(['-O1', '-c', '-o', rt, join(root, 'runtime', 'rt.c')]);
}
// -lm: `**` is the C library's pow (D35).
run(['-O0', '-o', out, `${out}.c`, rt, '-lm']);

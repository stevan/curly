import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lex } from '../src/lexer.ts';
import { parse } from '../src/parser.ts';
import { incFault, load } from '../src/load.ts';
import type { Files } from '../src/load.ts';
import { CompileError } from '../src/errors.ts';

// The loader (step 18a, D344) over a file system that is a table: a path
// to a file's text; a directory is there when a path goes through it.
const fake = (files: Record<string, string>): Files => ({
    kind: path => (path in files ? 'file' : Object.keys(files).some(f => f.startsWith(path + '/')) ? 'dir' : undefined),
    list: dir => [...new Set(Object.keys(files).filter(f => f.startsWith(dir + '/')).map(f => f.slice(dir.length + 1).split('/')[0]!))],
    read: path => ({ text: files[path]! }),
});
const V = 'use v5.42;\n';
const run = (main: string, files: Record<string, string>, incs = ['lib']) => load(parse(lex(main), 'main.pl'), 'main.pl', incs, fake(files));
const said = (f: () => unknown): string => {
    try { f(); } catch (e) { if (e instanceof CompileError) return `${e.path ?? 'main.pl'}:${e.line}:${e.col}: ${e.message}`; throw e; }
    return 'compiled';
};

test('a program of one file is as it was', () => {
    const main = parse(lex(V + 'say 1;\n'), 'main.pl');
    assert.equal(load(main, 'main.pl', [], fake({})), main);
});

test('each file once, a module before the file that uses it, the main file last', () => {
    const p = run(V + 'use A;\nuse B;\nsay "main";\n', {
        'lib/A.pm': V + 'package A;\nuse C;\nsay "A";\n',
        'lib/B.pm': V + 'package B;\nuse C;\nsay "B";\n',
        'lib/C.pm': V + 'package C;\nsay "C";\n',
    });
    const files = p.files!;
    assert.deepEqual(files.map(f => f.path), ['main.pl', 'lib/A.pm', 'lib/C.pm', 'lib/B.pm']);
    // The order of running is the order of `from`.
    assert.deepEqual([...files].sort((x, y) => x.from - y.from).map(f => f.path), ['lib/C.pm', 'lib/A.pm', 'lib/B.pm', 'main.pl']);
    assert.deepEqual(files.map(f => f.package), ['main', 'A', 'C', 'B']);
    assert.deepEqual(files.map(f => [...f.uses]), [[1, 3], [2], [], [2]]);
    // C is reached first through A: the `;` of main's `use A` and of A's `use C`.
    assert.deepEqual(files[2]!.chain.map(c => [c.file ?? 0, c.line]), [[0, 2], [1, 3]]);
    assert.equal(files[0]!.to, p.body.length);
    // Every position of a module carries its file's number.
    assert.ok(p.body.slice(files[2]!.from, files[2]!.to).every(s => s.pos.file === 2));
});

test('the first -I directory that has the file, and its path as perl spells it', () => {
    const p = run(V + 'use M;\n', { 'a/N.pm': V, 'b/M.pm': V + 'package M;\n', 'c/M.pm': V + 'package M;\n' }, ['a', 'b', 'c']);
    assert.equal(p.files![1]!.path, 'b/M.pm');
});

test('what the loader refuses', () => {
    const M = { 'lib/M.pm': V + 'package M;\n' };
    assert.match(said(() => run(V + 'use Nope;\n', M)), /^main\.pl:2:5: 'use Nope' is not in the language: no Nope\.pm under -I lib;/);
    assert.match(said(() => run(V + 'use A;\n', { 'lib/A.pm': V + 'use B;\n', 'lib/B.pm': V + 'use A;\n' })), /^lib\/B\.pm:2:5: use A: a cycle, A uses B uses A;/);
    assert.match(said(() => run(V + 'use M;\n', { ...M, 'lib/M.pmc': '' })), /^main\.pl:2:5: use M: lib\/M\.pmc is there/);
    assert.match(said(() => run(V + 'use M;\n', { 'lib/M.pm': V + 'package N;\n' })), /^lib\/M\.pm:2:9: package N in lib\/M\.pm: the file is loaded as M/);
    assert.match(said(() => run(V + 'use M;\n', { 'lib/M.pm': V + 'sub f() { 1 }\n' })), /^lib\/M\.pm:2:5: sub f in a module with no package line/);
    assert.match(said(() => run(V + 'use M;\npackage M { }\n', M)), /^main\.pl:3:9: package M again/);
    assert.match(said(() => run(V + "use open ':std', ':encoding(UTF-8)';\nuse M;\n", M)), /^lib\/M\.pm:1:1: lib\/M\.pm has no use open/);
    // A refusal the parser makes in a module names the module's file.
    assert.match(said(() => run(V + 'use M;\n', { 'lib/M.pm': V + 'package main;\n' })), /^lib\/M\.pm:2:9: package main:/);
});

test('an -I directory as it is written and as it stands', () => {
    const fs = fake({ 'lib/M.pm': V, 'v/5.42.0/M.pm': V, 'arch/x86_64-linux/M.pm': V, 'pre/Strict.pm': V, 'nested/Encode/alias.pm': V, 'fine/Open/M.pm': V });
    assert.equal(incFault('lib', fs), undefined);
    assert.equal(incFault('fine', fs), undefined);
    for (const dir of ['.', './lib', 'lib/', '']) assert.match(incFault(dir, fs)!, /another spelling/);
    assert.match(incFault('nope', fs)!, /not a directory/);
    assert.match(incFault('v', fs)!, /it holds a directory 5\.42\.0/);
    assert.match(incFault('arch', fs)!, /it holds a directory x86_64-linux/);
    assert.match(incFault('pre', fs)!, /it holds pre\/Strict\.pm, and perl's own preamble loads strict\.pm/);
    assert.match(incFault('nested', fs)!, /it holds nested\/Encode\/alias\.pm/);
});

test('a thousand uses deep is refused, and 999 is not (T878)', () => {
    const chain = (n: number): Record<string, string> => Object.fromEntries(Array.from({ length: n }, (_, i) =>
        [`lib/M${i}.pm`, V + `package M${i};\n` + (i + 1 < n ? `use M${i + 1};\n` : '')]));
    assert.equal(run(V + 'use M0;\n', chain(999)).files!.length, 1000);
    assert.match(said(() => run(V + 'use M0;\n', chain(1000))), /^lib\/M998\.pm:3:5: use M999: the thousandth use inside a use; perl dies "Too many nested BEGIN blocks/);
});

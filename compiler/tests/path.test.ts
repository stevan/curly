import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

// A source path with a byte past ASCII (D322): the message of a `die`, a
// `warn` or a fault writes it as it is, as perl does, and D39's check of
// what a program prints stays on the program's own strings. A golden test
// cannot have such a path, so this compiles and runs real files in a
// temporary directory, with the path as a relative one, the same string
// for the compiler and the run's messages.
const driver = join(import.meta.dirname, '..', '..', 'bin', 'curlyc.ts');

const build = (dir: string, path: string, source: string) => {
    mkdirSync(join(dir, path, '..'), { recursive: true });
    writeFileSync(join(dir, path), source);
    const out = join(dir, 'prog');
    const c = spawnSync('node', [driver, '-o', out, path], { cwd: dir, encoding: 'utf8' });
    assert.equal(c.status, 0, c.stderr);
    return spawnSync(out, [], { cwd: dir, encoding: 'utf8' });
};

test('a path past ASCII in a die, a warn and a fault', () => {
    const dir = mkdtempSync(join(tmpdir(), 'curly-path-'));
    try {
        const path = 'ü/dié.pl';
        const die = build(dir, path, 'use v5.42;\nsay "before";\ndie "x";\n');
        assert.equal(die.stdout, 'before\n');
        assert.equal(die.stderr, `x at ${path} line 3.\n`);
        assert.equal(die.status, 255);

        const warn = build(dir, path, 'use v5.42;\nwarn "w";\nsay "after";\n');
        assert.equal(warn.stderr, `w at ${path} line 2.\n`);
        assert.equal(warn.stdout, 'after\n');
        assert.equal(warn.status, 0);

        const fault = build(dir, path, 'use v5.42;\nmy $z = 0;\nsay 1 % $z;\n');
        assert.equal(fault.stderr, `fault: modulus by zero at ${path} line 3.\n`);
        assert.equal(fault.status, 1);
    } finally {
        rmSync(dir, { recursive: true, force: true });
    }
});

test('the program\'s own character past ASCII still faults, whatever the path', () => {
    const dir = mkdtempSync(join(tmpdir(), 'curly-path-'));
    try {
        for (const path of ['ü/dié.pl', 'plain/die.pl']) {
            const r = build(dir, path, 'use v5.42;\nuse utf8;\ndie "é";\n');
            assert.match(r.stderr, /^fault: a character past ASCII printed without 'use open' at /);
            assert.equal(r.status, 1);
        }
    } finally {
        rmSync(dir, { recursive: true, force: true });
    }
});

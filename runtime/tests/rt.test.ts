// The runtime's own tests: C programs that call it directly, for what no
// compiled program can reach yet. Each is built with the C compiler the
// driver uses and run with stdout and stderr down one pipe, as t/run.sh
// reads a test's.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const runtime = join(here, '..');
const build = join(runtime, '..', 'build', 'unit');

// Each program is built once in a run, the first time it is asked for:
// most are run many times over, with one argument and then another.
const built = new Set<string>();
const run = (name: string, arg = '', env: Record<string, string> = {}): { status: number | null; output: string } => {
    mkdirSync(build, { recursive: true });
    const bin = join(build, name);
    if (!built.has(name)) {
        const cc = (process.env.CURLY_CC ?? 'cc').split(' ');
        const made = spawnSync(cc[0]!, [...cc.slice(1), '-O1', '-Wall', `-I${runtime}`, '-o', bin, join(here, `${name}.c`), join(runtime, 'rt.c'), '-lm'], { encoding: 'utf8' });
        assert.equal(made.status, 0, made.stderr);
        built.add(name);
    }
    // The knobs are the test's own to set: none comes in from outside.
    const clean = Object.fromEntries(Object.entries(process.env).filter(([name]) => !name.startsWith('CURLY_GC_') && name !== 'CURLY_HEAP_CAP' && name !== 'CURLY_RE_PLAIN'));
    const r = spawnSync('sh', ['-c', 'exec "$0" "$1" 2>&1', bin, arg], { encoding: 'utf8', env: { ...clean, ...env } });
    return { status: r.status, output: r.stdout };
};

test('a fault: stdout first, then the line on stderr, then exit 1', () => {
    const r = run('fault');
    assert.equal(r.output, '1\n9223372036854775807\nfault: not a value at some dir/a "file".pl line 7.\n');
    assert.equal(r.status, 1);
});

test('every operator faults on an operand that is no number', () => {
    const cases = ['add-left', 'add-right', 'sub-left', 'sub-right', 'mul-left', 'mul-right', 'div-left', 'div-right',
        'mod-left', 'mod-right', 'pow-left', 'pow-right', 'neg'];
    for (const which of cases) {
        const r = run('tags', which);
        assert.equal(r.output, '2\nfault: not a numeric value at tags.pl line 3.\n', which);
        assert.equal(r.status, 1, which);
    }
    // And with nothing wrong, nothing faults.
    assert.deepEqual(run('tags'), { status: 0, output: '2\n2\n' });
});

test('and so does everything that wants a string, or a whole number', () => {
    const strings = ['say', 'print', 'concat-left', 'concat-right', 'repeat-left', 'length', 'uc', 'lc', 'ord',
        'substr2-1', 'substr3-1', 'index2-1', 'index2-2', 'index3-1', 'index3-2'];
    const numbers = ['repeat-right', 'chr', 'substr2-2', 'substr3-2', 'substr3-3', 'index3-3'];
    for (const [cases, what] of [[strings, 'not a value'], [numbers, 'not a numeric value']] as const) {
        for (const which of cases) {
            const r = run('tags', which);
            assert.equal(r.output, `2\nfault: ${what} at tags.pl line 3.\n`, which);
            assert.equal(r.status, 1, which);
        }
    }
});

// The second and third characters of the four are three bytes and four.
test('strings are counted in characters, whatever their bytes', () => {
    assert.deepEqual(run('strings'), { status: 0, output: [
        'chr 233: 2 bytes, 1 character', 'chr 9786: 3 bytes, 1 character', 'chr 128512: 4 bytes, 1 character',
        'joined: 10 bytes, 4 characters', 'repeated: 30 bytes, 12 characters', 'substr 1, 2: 7 bytes, 2 characters',
        'index of the last: 3', 'a NUL in the middle: 3 bytes, 3 characters', '12 as a string: 2 bytes, 2 characters',
        'a literal ends with a NUL that is not its own: 0', '',
    ].join('\n') });
});

// ---- the character cursor (D322, review R6). What perl makes of
// "ab☺♥é" and "ééééab" was run: substr($a,$k,1), substr($b,5-$k,1),
// index($b,"é",$k), rindex($a,"♥é",$k) for $k in 0..4, and index($a,"♥é").
test('a cursor left by a string that is gone is not used: the generation is in its key', () => {
    const ways: Record<string, string>[] = [{}, { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }, { CURLY_GC_STRESS: '1' }];
    for (const env of ways) {
        assert.deepEqual(run('cursor', 'stale', env), { status: 0, output: 'character 2: ☺\n' });
        // The same cursor in the current generation is believed: the key
        // is what keeps a stale one out, and this is what it would give.
        assert.deepEqual(run('cursor', 'current', env), { status: 0, output: 'character 2: ♥\n' });
        // Freed by a collection and the memory handed out again (where
        // the C library does: glibc's does without the knobs, and under
        // stress or a sanitizer it may not, so either is right here).
        const r = run('cursor', 'reused', env);
        assert.equal(r.status, 0);
        assert.match(r.output, /^first, character 2: é\nat the same place: (yes|no)\nsecond, character 2: ☺\nindex of the heart: 3\n$/);
        assert.deepEqual(run('cursor', 'alternate', env), { status: 0, output: [
            '0: a b 0 -1', '1: b a 1 -1', '2: ☺ é 2 -1', '3: ♥ é 3 3', '4: é é -1 3', '',
        ].join('\n') });
    }
});

// What perl makes of each is in docs/briefs/claims.py (T79), by sprintf.
test('the sign of a zero', () => {
    assert.deepEqual(run('zero'), { status: 0, output: [
        '-(0.0): negative Num', '-(-(0.0)): Num', '0 * -1.5: negative Num', '0.0 * -1: Int', '0 / -5: negative Num',
        '-(0.0) + 0: Int', '-(0): Int', '0', '',
    ].join('\n') });
});

test('and so do the comparisons and the tests of truth (step 4)', () => {
    const numbers = ['num_eq-left', 'num_eq-right', 'num_ne-left', 'num_ne-right', 'num_lt-left', 'num_lt-right', 'num_gt-left', 'num_gt-right', 'num_le-left', 'num_le-right', 'num_ge-left', 'num_ge-right', 'num_cmp-left', 'num_cmp-right'];
    const values = ['str_eq-left', 'str_eq-right', 'str_ne-left', 'str_ne-right', 'str_lt-left', 'str_lt-right', 'str_gt-left', 'str_gt-right', 'str_le-left', 'str_le-right', 'str_ge-left', 'str_ge-right', 'str_cmp-left', 'str_cmp-right'].concat(['xor-left', 'xor-right', 'not', 'defined', 'is-true', 'is-false', 'is-undef']);
    for (const [cases, what] of [[numbers, 'not a numeric value'], [values, 'not a value']] as const) {
        for (const which of cases) {
            const r = run('tags', which);
            assert.equal(r.output, `2\nfault: ${what} at tags.pl line 3.\n`, which);
            assert.equal(r.status, 1, which);
        }
    }
});

test('and so do the steps and the assigning operators (step 5)', () => {
    const numbers = ['inc', 'dec', 'add_to-left', 'add_to-right', 'sub_from-left', 'sub_from-right'];
    const values = ['before-inc', 'concat_to-left', 'concat_to-right'];
    for (const [cases, what] of [[numbers, 'not a numeric value'], [values, 'not a value'],
        [['add_to-undef', 'sub_from-undef'], 'undef where a number is wanted'], [['concat_to-undef'], 'undef where a string is wanted']] as const) {
        for (const which of cases) {
            const r = run('tags', which);
            assert.equal(r.output, `2\nfault: ${what} at tags.pl line 3.\n`, which);
            assert.equal(r.status, 1, which);
        }
    }
});

test('a repeated string of 2^31 characters is too long', () => {
    assert.deepEqual(run('limit'), { status: 1, output: '2000\nfault: repeated string too long at limit.pl line 5.\n' });
});

test('a formatted string of 2^31 characters is too long, and is counted before it is made (step 16b)', () => {
    assert.deepEqual(run('format'), { status: 1, output: '11\nfault: formatted string too long at format.pl line 6.\n' });
});

// ---- the collector (step 7; D26, D63 to D66). Each count below is worked
// out from the case in collect.c, which says how.

test('a string in a slot is kept, and one in no slot is freed', () => {
    assert.deepEqual(run('collect', 'kept-and-freed'), { status: 0, output: [
        'made: 2 on the heap, 2 made, 0 collections', 'collected: 1 on the heap, 2 made, 1 collections', 'ab1',
        'and again: 0 on the heap, 2 made, 2 collections', '',
    ].join('\n') });
    assert.deepEqual(run('collect', 'every-slot'), { status: 0, output: 'four held: 4 on the heap, 4 made, 1 collections\nab0\nab1\nab2\nab3\n' });
});

test('a constant is not on the heap, and a number as a string is on no heap either', () => {
    assert.deepEqual(run('collect', 'constant'), { status: 0, output: 'ab\ncollected: 0 on the heap, 0 made, 2 collections\n' });
    // Under stress the one allocation of the join is a collection too.
    const ways: Record<string, string>[] = [{}, { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }];
    for (const env of ways) {
        assert.deepEqual(run('collect', 'numbers', env), { status: 0, output: [
            `joined: 1 on the heap, 1 made, ${'CURLY_GC_STRESS' in env ? 1 : 0} collections`,
            `read: 1 on the heap, 1 made, ${'CURLY_GC_STRESS' in env ? 1 : 0} collections`, '121.5', '20', '1', '2', '',
        ].join('\n') });
    }
});

test('every frame is walked, the older as the newest', () => {
    assert.deepEqual(run('collect', 'two-frames'), { status: 0, output: [
        'both open: 2 on the heap, 2 made, 1 collections', 'ab1', 'ab2', 'the newer closed: 1 on the heap, 2 made, 2 collections', 'ab1', '',
    ].join('\n') });
});

// ---- the slots a frame in a call says are dead (step 21b, T700): four
// strings made, two in slots it uses, so two freed; then all four kept.
test('a collection empties the slots a frame in a call does not use, and no others', () => {
    assert.deepEqual(run('collect', 'dead-slots'), { status: 0, output: [
        'in a call: 2 on the heap, 4 made, 1 collections', 'ab0', 'ab2', 'emptied: 0 0',
        'back: 4 on the heap, 6 made, 2 collections', '',
    ].join('\n') });
    assert.deepEqual(run('collect', 'dead-slots-wrong'), { status: 2, output: 'internal: a frame says it uses slots it does not have at collect.pl line 1.\n' });
});

test('a string used after it was collected is an internal error, every way one is read', () => {
    const dead = 'ab1\ninternal: a string was used after it was collected at collect.pl line 1.\n';
    for (const which of ['used-after', 'number-after', 'truth-after']) {
        assert.deepEqual(run('collect', which, { CURLY_GC_POISON: '1' }), { status: 2, output: dead }, which);
    }
    // In the operation that reads it, when the collection is that operation's own.
    for (const which of ['operand-after', 'repeat-after', 'case-after', 'substr-after']) {
        assert.deepEqual(run('collect', which, { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }), { status: 2, output: dead }, which);
    }
    // (And with no collection in the way each is the operation it is.)
    assert.deepEqual(run('collect', 'repeat-after'), { status: 0, output: 'ab1\nab1ab1\n' });
    assert.deepEqual(run('collect', 'case-after'), { status: 0, output: 'ab1\nAB1\n' });
    assert.deepEqual(run('collect', 'substr-after'), { status: 0, output: 'ab1\nb1\n' });
    assert.deepEqual(run('collect', 'slot-after', { CURLY_GC_POISON: '1' }),
        { status: 2, output: 'ab1\ninternal: a slot holds a string that was collected at collect.pl line 1.\n' });
});

test('a frame opens with no value in any slot, whatever the C stack held', () => {
    assert.deepEqual(run('collect', 'opens-empty'), { status: 0, output: 'collected: 0 on the heap, 0 made, 1 collections\n' });
});

test('a frame left open, or closed out of turn, is an internal error', () => {
    assert.deepEqual(run('collect', 'left-open'), { status: 2, output: 'internal: a frame was left open at collect.pl line 1.\n' });
    assert.deepEqual(run('collect', 'closed-out-of-turn'), { status: 2, output: 'internal: a frame was closed that is not the newest at collect.pl line 1.\n' });
});

// A block is 24 bytes of header, 32 of rt_str, the string and its NUL:
// 1057 for a kilobyte. 993 of them are the megabyte that brings a
// collection, so the 994th allocation collects, and every 993rd after:
// 100 times in 100,000. The last was before allocation 99,301, and left
// the one string a slot held: 701 are on the heap at the end.
test('with no knob, a collection comes when a megabyte has been allocated since the last (D66)', () => {
    assert.deepEqual(run('collect', 'policy'), { status: 0, output: '100000 made, 100 collections, 701 on the heap, 740957 bytes held\n' });
    // And waits for as much again as was live: 6 MB held, and 4 MB more is no collection.
    assert.deepEqual(run('collect', 'policy-grows'), { status: 0, output: '0 collections for two more\n' });
});

test('the cap is on what is held: garbage passes under it, and what is kept does not (D65)', () => {
    assert.deepEqual(run('collect', 'cap', { CURLY_HEAP_CAP: '4096' }), { status: 1, output: [
        'garbage: 2 on the heap, 1000 made, 499 collections', 'held 1', 'held 2', 'held 3', 'fault: out of memory at collect.pl line 1.', '',
    ].join('\n') });
    // Under poison the dead are held too: the same garbage is too much.
    assert.deepEqual(run('collect', 'cap', { CURLY_HEAP_CAP: '4096', CURLY_GC_POISON: '1' }),
        { status: 1, output: 'fault: out of memory at collect.pl line 1.\n' });
    assert.equal(run('collect', 'cap').status, 0);
});

test('a knob is a whole number in digits, and anything else stops the program before it starts (D63)', () => {
    const bad = (name: string, value: string, most: string) =>
        assert.deepEqual(run('collect', 'constant', { [name]: value }),
            { status: 2, output: `curly: ${name} is '${value}': it is a whole number from 0 to ${most}, in digits\n` }, `${name}=${value}`);
    for (const value of ['abc', '-1', '1.5', ' 1', '0x10', '4294967296']) bad('CURLY_GC_STRESS', value, '4294967295');
    for (const value of ['2', 'yes', 'true']) bad('CURLY_GC_POISON', value, '1');
    for (const value of ['16M', '4611686018427387905', '99999999999999999999999']) bad('CURLY_HEAP_CAP', value, '4611686018427387904');
    // Unset, empty and 0 are off, and the largest of each is taken.
    const fine = 'ab\ncollected: 0 on the heap, 0 made, 2 collections\n';
    const off: Record<string, string>[] = [{ CURLY_GC_STRESS: '' }, { CURLY_GC_STRESS: '0', CURLY_GC_POISON: '0', CURLY_HEAP_CAP: '0' }, { CURLY_GC_STRESS: '00012' },
        { CURLY_GC_STRESS: '4294967295', CURLY_GC_POISON: '1', CURLY_HEAP_CAP: '4611686018427387904' }];
    for (const env of off) {
        assert.deepEqual(run('collect', 'constant', env), { status: 0, output: fine }, JSON.stringify(env));
    }
});

// The limit on recursion (D68): the numbers by hand. A frame counts 1,024
// bytes and 16 a slot; 4 MB is 4,096 frames of no slots.
test('an open frame counts against the limit on recursion, and a closed one no longer does (D68)', () => {
    const head = 'one frame of no slots: 1024\nand one of forty: 2688\nboth closed: 0\n';
    assert.deepEqual(run('deep', '4096'), { status: 0, output: head + '4096 open: 4194304\nclosed: 0\n' });
    assert.deepEqual(run('deep', '4097'), { status: 1, output: head + 'fault: recursion too deep at deep.pl line 7.\n' });
});

// The count must run out before the C stack does, so a program that was
// given less stack than the count assumes is stopped before it starts.
test('a program given a stack of less than 8 MB does not start (D68)', () => {
    run('deep', '1');
    const r = spawnSync('sh', ['-c', 'ulimit -s 4096 && exec "$0" 1 2>&1', join(build, 'deep')], { encoding: 'utf8' });
    assert.deepEqual({ status: r.status, output: r.stdout },
        { status: 2, output: 'curly: the stack is limited to 4194304 bytes, and a program needs 8372224 (ulimit -s)\n' });
});

// Arrays under the collector (step 9; D80). The numbers by hand: a block's
// header is 24 bytes and an array 72 after it (40 until step 12, when it
// gained the three words a hash's index needs, and 64 until D327, when it
// gained a count of the room before its values), so an empty array holds 96;
// its first storage is for 8 values, 128 bytes; the string `ab1` is 24 of
// header, 32 of rt_str, 3 bytes and a NUL, 60.
// (Step 25b, D374: an array's and a hash's block is 16 bytes longer, its
// stamp, and each count of bytes held below is that much more than it was.)
test('an array in a slot keeps what it holds, and one a slot lets go is freed with its storage', () => {
    assert.deepEqual(run('arrays', 'kept-through'), { status: 0, output: [
        'made: 3 on the heap, 3 made, 0 collections, 368 bytes held',
        'collected: 2 on the heap, 3 made, 1 collections, 308 bytes held',
        'ab1',
        'and again: 0 on the heap, 3 made, 2 collections, 0 bytes held', ''].join('\n') });
});

test('an array in no slot is collected, and one used after that is an internal error', () => {
    assert.deepEqual(run('arrays', 'dropped', { CURLY_GC_POISON: '1' }), { status: 2, output:
        'collected: 0 on the heap, 1 made, 1 collections, 120 bytes held\ninternal: an array was used after it was collected at arrays.pl line 1.\n' });
});

test("an array's values count against the cap, and an array holds no array", () => {
    // 4,096 values are 65,536 bytes; the next needs as much again.
    assert.deepEqual(run('arrays', 'storage', { CURLY_HEAP_CAP: '100000' }), { status: 1, output: 'pushing\nfault: out of memory at arrays.pl line 1.\n' });
    assert.deepEqual(run('arrays', 'storage', { CURLY_HEAP_CAP: '200000' }), { status: 1, output: 'pushing\nfault: out of memory at arrays.pl line 1.\n' });
    assert.deepEqual(run('arrays', 'storage', { CURLY_HEAP_CAP: '300000' }), { status: 0, output: 'pushing\nnot reached\n' });
    assert.deepEqual(run('arrays', 'no-array-in-an-array'), { status: 1, output: 'fault: not a value at arrays.pl line 1.\n' });
});

test('every way an array is changed, and read at the edges of the integers', () => {
    // (1,2,3) pushed onto itself is 6; unshifted, 9; the last off, 3; the
    // first off, 1; seven are left. A store at 9 makes it ten long. The
    // last two out, and three in.
    assert.deepEqual(run('arrays', 'every-way'), { status: 0, output: '6\n9\n3\n1\n2312312\n5\n9\n\n5\n\n\n2\n11\n' });
});

// The freeze (step 9b; D17, D80): a count, and while it is not 0 every way
// of changing the array faults, and every way of reading it works.
test('a frozen array is read and not changed, until it is given back as often as it was frozen', () => {
    const frozen = 'fault: an array was changed while a foreach is over it at arrays.pl line 1.\n';
    // Read while frozen twice: 3, 2, 3, 1, 2, and a list of it, 123. Given
    // back once, it is frozen still.
    for (const way of ['push', 'unshift', 'pop', 'shift', 'splice', 'store', 'make', 'assign', 'rest']) {
        assert.deepEqual(run('arrays', `frozen-${way}`), { status: 1, output: '3\n2\n3\n1\n2\n123\n' + frozen }, way);
    }
    // Given back twice, everything works again: four values after a push.
    assert.deepEqual(run('arrays', 'frozen-none'), { status: 0, output: '3\n2\n3\n1\n2\n123\n4\n' });
    assert.deepEqual(run('arrays', 'thaw-unfrozen'), { status: 2, output: 'internal: an array that no foreach is over was given back at arrays.pl line 1.\n' });
});

test("a foreach's own: an element that must be there, and the ends of a range", () => {
    // The last element by either index; 1 to 3 has values, 3 to 1 none, and
    // the ends are cut toward zero; the smallest end perl takes.
    assert.deepEqual(run('arrays', 'strict'), { status: 0, output: '3\n3\n1 1 3\n0 3 1\n1 -1 1\n1 -9223372036854775295 0\n' });
    const past = 'fault: an element past the end of the array in a foreach, where perl would make it at arrays.pl line 1.\n';
    assert.deepEqual(run('arrays', 'strict-past'), { status: 1, output: past });
    assert.deepEqual(run('arrays', 'strict-before'), { status: 1, output: past });
    const low = 'fault: a foreach over a range that begins or ends this near the smallest integer: perl refuses it at arrays.pl line 1.\n';
    assert.deepEqual(run('arrays', 'range-low'), { status: 1, output: low });
    assert.deepEqual(run('arrays', 'range-low-end'), { status: 1, output: low });
    assert.deepEqual(run('arrays', 'range-string'), { status: 1, output: 'fault: a string as the end of a range at arrays.pl line 1.\n' });
    assert.deepEqual(run('arrays', 'range-string-from'), { status: 1, output: 'fault: a string as the end of a range at arrays.pl line 1.\n' });
});

// Step 10a. By hand: true and (1, ab, 2.5) are four values; reversed after
// them, 2.5 ab 1; joined by `ab` (1, ab, ab, ab, 2.5), and by 0; a join of nothing is the empty
// string; a list of none has no one value, and a list of one has it; the
// slurpy array is 7, then 5 and 6, then ab and 2.5, and nothing for a
// start past the last argument.
test('a list added to a list, reversed, joined, and taken by a slurpy parameter', () => {
    const out = '4\n11ab2.52.5ab1\n1ababab2.5\n1010ab02.502.50ab01\n0\n1\n7\n7\n756ab2.5\n';
    assert.deepEqual(run('arrays', 'handed-'), { status: 0, output: out });
    assert.deepEqual(run('arrays', 'handed-join-undef'), { status: 1, output: out + 'fault: undef where a string is wanted at arrays.pl line 1.\n' });
    assert.deepEqual(run('arrays', 'handed-separator-undef'), { status: 1, output: out + 'fault: undef where a string is wanted at arrays.pl line 1.\n' });
    assert.deepEqual(run('arrays', 'handed-only-two'), { status: 2, output: out + 'internal: a sub that gives no list gave one at arrays.pl line 1.\n' });
});

// The sort machine (step 10c; D82, D83), held to perl: for the 4,200 lists
// of t/models/merge.py, under four ways of comparing (one of them no order
// at all), the pairs it asks for are the pairs perl's sort hands a block,
// in perl's order, and the values come out as perl has them. With a sort
// begun and ended in the middle of every fifth comparison of a fourth of
// them, which leaves the outer one where it was.
test("the sort machine asks for perl's pairs, in perl's order", () => {
    // (The model is found from wherever this file is: a copy of the tree
    // made to be broken has the runtime and not the models.)
    let root = here;
    while (!existsSync(join(root, 't', 'models', 'merge.py')) && dirname(root) !== root) root = dirname(root);
    const cases = spawnSync('python3', [join(root, 't', 'models', 'merge.py'), '--cases'], { encoding: 'utf8', maxBuffer: 1 << 28 }).stdout;
    assert.equal(cases.split('\n').length, 4201);
    const perl = `use v5.42;
        while (my $line = <STDIN>) {
            chomp $line;
            my ($how, @v) = split / /, $line;
            my (@log, @s);
            if ($how eq 'n') { @s = sort { push @log, "$a,$b"; $a <=> $b } @v; }
            elsif ($how eq 'r') { @s = sort { push @log, "$a,$b"; $b <=> $a } @v; }
            elsif ($how eq 'm') { @s = sort { push @log, "$a,$b"; ($a * 7 + $b * 13) % 3 - 1 } @v; }
            else { @s = sort { push @log, "$a,$b"; ($a % 10) <=> ($b % 10) } @v; }
            say "|", join(" ", @log);
            say join(" ", @s);
        }`;
    const said = spawnSync(process.env.CURLY_PERL ?? 'perl', ['-e', perl], { input: cases, encoding: 'utf8', maxBuffer: 1 << 28 });
    assert.equal(said.status, 0, said.stderr);
    run('sortm', '');
    const ours = spawnSync(join(build, 'sortm'), [], { input: cases, encoding: 'utf8', maxBuffer: 1 << 28 });
    assert.equal(ours.status, 0, ours.stderr);
    const [theirs, mine] = [said.stdout.split('\n'), ours.stdout.split('\n')];
    assert.equal(mine.length, theirs.length);
    const differ = mine.findIndex((line, n) => line !== theirs[n]);
    assert.equal(differ, -1, `line ${differ + 1}: ${mine[differ]?.slice(0, 200)} where perl has ${theirs[differ]?.slice(0, 200)}`);
    // A fault in the middle of a sort stops the program as any does.
    const stopped = spawnSync(join(build, 'sortm'), ['stop'], { input: 'n 3 1 2 5 4 9 8 7\n', encoding: 'utf8' });
    assert.deepEqual([stopped.status, stopped.stderr], [1, 'fault: undef where a number is wanted at sortm.pl line 1.\n']);
});

// Hashes (step 12a; D27). The numbers by hand: an empty hash is the 96
// bytes an empty array is; its first storage is for 8 values, 128 bytes,
// and its first index 8 slots of 4 bytes, 32; `ab1` is 60, as above.
test('a hash in a slot keeps its keys and values, and one a slot lets go is freed with its storage and its index', () => {
    assert.deepEqual(run('hash', 'kept-through'), { status: 0, output: [
        'made: 4 on the heap, 4 made, 0 collections, 460 bytes held',
        'collected: 3 on the heap, 4 made, 1 collections, 400 bytes held',
        'ab2',
        'and again: 0 on the heap, 4 made, 2 collections, 0 bytes held', ''].join('\n') });
    assert.deepEqual(run('hash', 'dropped', { CURLY_GC_POISON: '1' }), { status: 2, output:
        'collected: 0 on the heap, 1 made, 1 collections, 120 bytes held\ninternal: a hash was used after it was collected at hash.pl line 1.\n' });
});

test('a key is a string, however it was given, and is made one once, as it is stored', () => {
    assert.deepEqual(run('hash', 'number-key'), { status: 0, output: '2 made\nab\nab\n5 made\n3\n4\n\n1\n7,1,,1.5|2,3,4,5|4\n' });
});

test("a hash keeps the order its keys were first stored in (D27)", () => {
    assert.deepEqual(run('hash', 'order'), { status: 0, output: [
        'a,b,c,d|1,2,3,4|4',
        '', 'a,b,c,d|1,22,3,4|4',
        '22', '', 'a,c,d|1,3,4|3',
        'a,c,d,b|1,3,4,5|4',
        '', 'a,c,d,b,k|1,3,4,5,6|5',
        '12', 'a,c,d,b,k|9,3,4,5,6|5',
        'c,d,b,k,a|3,4,5,6,9|5',
        '||0', ''].join('\n') });
});

test('ten thousand keys are each found, the deleted ones alone are gone, and the order holds', () => {
    const output = '10000\n50005000\n5000\n5000 found, 5000 missing\nk9991,k9995,k9997,k9999,a,k9993|9991,9995,9997,9999,0,1|6\n';
    assert.deepEqual(run('hash', 'grow'), { status: 0, output });
    // And with a collection at every allocation, nothing it needs is lost.
    assert.deepEqual(run('hash', 'grow', { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }), { status: 0, output });
});

// 5,000 keys: storage for 16,384 values, 262,144 bytes; an index of 16,384
// slots, 65,536; the hash, 104 (8 of them since step 17c's class word);
// and the keys, 56 bytes and their digits and a NUL each, 303,890: 631,674
// in all.
test("a hash's pairs and its index count against the cap", () => {
    assert.deepEqual(run('hash', 'storage', { CURLY_HEAP_CAP: '631689' }), { status: 1, output: 'storing\nfault: out of memory at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'storage', { CURLY_HEAP_CAP: '631690' }), { status: 0, output: 'storing\nstored\n' });
    // Without the index it would fit in 566,130.
    assert.deepEqual(run('hash', 'storage', { CURLY_HEAP_CAP: '600000' }), { status: 1, output: 'storing\nfault: out of memory at hash.pl line 1.\n' });
});

test("a hash's faults", () => {
    assert.deepEqual(run('hash', 'odd'), { status: 1, output: '1|2|1\nfault: an odd number of values for a hash at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'undef-key'), { status: 1, output: 'fault: undef where a string is wanted at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'whole-num-key'), { status: 1, output: 'fault: a whole float this size prints two ways in perl (add 0 to print the integer) at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'no-array-in-a-hash'), { status: 1, output: 'fault: not a value at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'no-hash-in-an-array'), { status: 1, output: 'fault: not a value at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'not-a-hash'), { status: 1, output: 'fault: not a hash at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'not-an-array'), { status: 1, output: 'fault: not an array at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'put-nowhere'), { status: 2, output: 'internal: a key that was made is not there at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'put-in-a-hole'), { status: 2, output: 'internal: a key that was made is not there at hash.pl line 1.\n' });
});

test('a frozen hash is read, and every change to it is a fault', () => {
    const read = '1\n\n\na,b,c,d|1,2,3,4|4\n';
    for (const way of ['store', 'new', 'make', 'delete', 'assign']) {
        assert.deepEqual(run('hash', `frozen-${way}`), { status: 1, output: read + 'fault: a hash was changed while a foreach is over it at hash.pl line 1.\n' }, way);
    }
    assert.deepEqual(run('hash', 'frozen-none'), { status: 0, output: read + '5\n' });
});

// Step 12b: what stands on a hash. The hash is a, b, c, d with 1 to 4; the
// keys asked for are a, k and d, and k is not there.
test('an element and a slice of a hash where perl would make a key (T216)', () => {
    assert.deepEqual(run('hash', 'on-strict'), { status: 1, output: '4\nfault: a key that is not there in a foreach, where perl would make it at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'on-slice'), { status: 0, output: '3\n1\n\n4\n4\n' });
    assert.deepEqual(run('hash', 'on-slice-strict'), { status: 1, output: '3\n1\n\n4\n4\nfault: a slice with a key that is not there, where perl would make it at hash.pl line 1.\n' });
});

test('a slice of a hash stored to and deleted, and of an array stored to (T228)', () => {
    assert.deepEqual(run('hash', 'on-store'), { status: 0, output: '5\n10\n20\n\n1\na,b,c,d,k\n' });
    assert.deepEqual(run('hash', 'on-store-frozen'), { status: 1, output: 'fault: a hash was changed while a foreach is over it at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'on-delete'), { status: 0, output: '3\n1\n\n4\nb,c|2,3|2\n' });
    assert.deepEqual(run('hash', 'on-delete-frozen'), { status: 1, output: 'fault: a hash was changed while a foreach is over it at hash.pl line 1.\n' });
    assert.deepEqual(run('hash', 'on-array'), { status: 0, output: '5\n9\n\n' });
    assert.deepEqual(run('hash', 'on-array-before'), { status: 1, output: 'fault: an element before the start of the array at hash.pl line 1.\n' });
});

test('a hash as a last parameter is filled from the arguments left, and an odd number is a fault (T226)', () => {
    assert.deepEqual(run('hash', 'on-parameter'), { status: 1, output: "k,a|1,2|2\na|2|1\nfault: an odd number of arguments for f's hash at hash.pl line 1.\n" });
});

// Step 13a: references (D107, D112, D114).
test('the collector walks a chain a million deep by a stack of its own, and frees a cycle', () => {
    assert.deepEqual(run('ref', 'deep'), { status: 0, output: 'a million kept: 1000000 on the heap\n1000000 deep\ndropped: 0 on the heap\n' });
    assert.deepEqual(run('ref', 'cycle'), { status: 0, output: 'one held: 2 on the heap\nnone held: 0 on the heap\n' });
    assert.deepEqual(run('ref', 'strings-inside'), { status: 0, output: 'ab7\nkept: 2 on the heap\n' });
    assert.deepEqual(run('ref', 'hop-key-made-under-stress', { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }), { status: 0, output: '5\n' });
});

test('what an arrow reads through, and its faults (D107)', () => {
    assert.deepEqual(run('ref', 'deref'), { status: 0, output: '5\nARRAY\nHASH\n\n\n1\n1\n1\n1\n\n' });
    const faults: [string, string][] = [['deref-undef', 'undef where a reference is wanted'], ['deref-number', 'not a reference to a hash'],
        ['deref-string', 'not a reference to an array'], ['deref-other-kind', 'not a reference to an array'],
        ['deref-other-kind-hash', 'not a reference to a hash'], ['deref-container', 'not a value']];
    for (const [which, what] of faults) assert.deepEqual(run('ref', which), { status: 1, output: `fault: ${what} at ref.pl line 1.\n` }, which);
});

test('a store makes what it goes through, and a hop that makes is a store (T248, D114)', () => {
    assert.deepEqual(run('ref', 'vivify'), { status: 1, output: 'HASH\n3\nfault: not a reference to an array at ref.pl line 1.\n' });
    assert.deepEqual(run('ref', 'hop'), { status: 1, output: '3\n7\n2\nfault: not a reference to an array at ref.pl line 1.\n' });
    assert.deepEqual(run('ref', 'hop-frozen'), { status: 1, output: 'fault: an array was changed while a foreach is over it at ref.pl line 1.\n' });
    assert.deepEqual(run('ref', 'hop-frozen-hash'), { status: 1, output: 'fault: a hash was changed while a foreach is over it at ref.pl line 1.\n' });
    assert.deepEqual(run('ref', 'hop-frozen-there'), { status: 0, output: 'read\n' });
    assert.deepEqual(run('ref', 'frozen-through'), { status: 1, output: 'read\nfault: an array was changed while a foreach is over it at ref.pl line 1.\n' });
    assert.deepEqual(run('ref', 'thawed'), { status: 2, output: '1\ninternal: an array that no foreach is over was given back at ref.pl line 1.\n' });
});

test('a reference where a number or a string is wanted is a fault, at every operator (D112)', () => {
    const numbers = ['add', 'add-right', 'sub', 'mul', 'div', 'mod', 'pow', 'neg', 'inc', 'dec', 'add-to', 'lt', 'cmp-num',
        'eq-num', 'eq-num-right', 'ne-num', 'chr', 'repeat-count', 'substr-offset', 'index', 'range'];
    const strings = ['concat', 'concat-right', 'concat-to', 'repeat', 'length', 'uc', 'lc', 'ord', 'eq-str', 'cmp-str',
        'substr', 'index-str', 'say', 'print', 'key', 'key-stored', 'join', 'join-separator', 'say-list', 'sort'];
    for (const [cases, what] of [[numbers, 'number'], [strings, 'string']] as const) {
        for (const which of cases) {
            assert.deepEqual(run('ref', `op-${which}`), { status: 1, output: `2\nfault: a reference where a ${what} is wanted at ref.pl line 1.\n` }, which);
        }
    }
});
// Step 13c: references to scalars (D107, D110, D112).
test('a scalar whose reference is taken lives in a cell, which the collector keeps while it is reached', () => {
    assert.deepEqual(run('ref', 'cell', { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }),
        { status: 0, output: 'ab7\nSCALAR\nREF\nARRAY\n1\n1\n1\na reference held: 2 on the heap\nnone held: 0 on the heap\n' });
    assert.deepEqual(run('ref', 'cell-deep'), { status: 0, output: 'a million kept: 1000000 on the heap\n1000000 deep\ndropped: 0 on the heap\n' });
    const faults: [string, string][] = [['deref-scalar-undef', 'undef where a reference is wanted'], ['deref-scalar-array', 'not a reference to a scalar'],
        ['deref-scalar-number', 'not a reference to a scalar'], ['deref-array-scalar', 'not a reference to an array']];
    for (const [which, what] of faults) assert.deepEqual(run('ref', which), { status: 1, output: `fault: ${what} at ref.pl line 1.\n` }, which);
    assert.deepEqual(run('ref', 'vivify-scalar'), { status: 1, output: 'SCALAR\n4\n1\nSCALAR\n1\nfault: not a reference to a hash at ref.pl line 1.\n' });
    for (const which of ['add', 'neg', 'inc', 'lt', 'eq-num-right', 'concat', 'length', 'say', 'key', 'join', 'sort']) {
        const what = ['add', 'neg', 'inc', 'lt', 'eq-num-right'].includes(which) ? 'number' : 'string';
        assert.deepEqual(run('ref', `sop-${which}`), { status: 1, output: `2\nfault: a reference where a ${what} is wanted at ref.pl line 1.\n` }, which);
    }
});
// Step 14: subs' references and closures (D161, D162, D164).
test("a sub's reference holds its function and what it captured, which the collector keeps while it is reached", () => {
    assert.deepEqual(run('code', 'code', { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }),
        { status: 0, output: '16\n22\n22\nCODE\n1\n1\n1\n1\nthe reference held: 4 on the heap\nnone held: 0 on the heap\n' });
    assert.deepEqual(run('code', 'code-deep'), { status: 0, output: 'a million kept: 2000000 on the heap\n1000000 deep\ndropped: 0 on the heap\n' });
    assert.deepEqual(run('code', 'code-cycle'), { status: 0, output: 'the cell held: 2 on the heap\nnone held: 0 on the heap\n' });
    const faults: [string, string][] = [['call-undef', 'undef where a reference is wanted'], ['call-number', 'not a reference to a sub'],
        ['call-string', 'not a reference to a sub'], ['call-array-reference', 'not a reference to a sub'], ['call-container', 'not a value'],
        ['deref-code', 'not a reference to an array']];
    for (const [which, what] of faults) assert.deepEqual(run('code', which), { status: 1, output: `fault: ${what} at code.pl line 1.\n` }, which);
    assert.deepEqual(run('code', 'capture-not-a-variable'), { status: 2, output: 'internal: a sub captured what is no variable at code.pl line 1.\n' });
    assert.deepEqual(run('code', 'capture-past-the-end'), { status: 2, output: 'internal: a capture stored where a sub has none at code.pl line 1.\n' });
    assert.deepEqual(run('code', 'forever'), { status: 1, output: 'thawed\nfault: an array was changed while a foreach is over it at code.pl line 1.\n' });
    assert.deepEqual(run('code', 'forever-hash'), { status: 1, output: 'thawed\nfault: a hash was changed while a foreach is over it at code.pl line 1.\n' });
    assert.deepEqual(run('code', 'forever-all'), { status: 1, output: 'frozen\nfault: an array was changed while a foreach is over it at code.pl line 1.\n' });
    for (const which of ['add', 'neg', 'inc', 'lt', 'eq-num-right', 'concat', 'length', 'say', 'key', 'join', 'sort']) {
        const what = ['add', 'neg', 'inc', 'lt', 'eq-num-right'].includes(which) ? 'number' : 'string';
        assert.deepEqual(run('code', `op-${which}`), { status: 1, output: `2\nfault: a reference where a ${what} is wanted at code.pl line 1.\n` }, which);
    }
});
// Step 15 (D141): a die unwinds frames, freezes and a sort by hand, under
// a collection at every allocation and poison.
test('a die puts back the frames, the freezes and the sorts a try had open', () => {
    const knobs = { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' };
    const before = 'before: 1 frames, deep 1088, sorts none, 1 freezes, @a 1, %h 0, tries none\n';
    assert.deepEqual(run('unwind', 'unwind', knobs), { status: 0, output: before
        + 'at the die: 5 frames, deep 5312, sorts some, 6 freezes, @a 5, %h 1, tries open\n'
        + 'caught: 1 frames, deep 1088, sorts none, 1 freezes, @a 1, %h 0, tries none\n'
        + 'msg at unwind.pl line 9.\n'
        + 'after: 1 frames, deep 1088, sorts none, 0 freezes, @a 0, %h 0, tries none\n' });
    assert.deepEqual(run('unwind', 'nested', knobs), { status: 0, output: before
        + 'at the die: 3 frames, deep 3200, sorts some, 4 freezes, @a 3, %h 1, tries open\n'
        + 'inner caught: 1 frames, deep 1088, sorts none, 1 freezes, @a 1, %h 0, tries open\n'
        + 'outer caught: 1 frames, deep 1088, sorts none, 1 freezes, @a 1, %h 0, tries none\n'
        + 'msg\n' });
    assert.deepEqual(run('unwind', 'uncaught', knobs), { status: 255, output: before
        + 'at the die: 4 frames, deep 4256, sorts some, 4 freezes, @a 3, %h 1, tries none\n'
        + 'msg at unwind.pl line 9.\n' });
});

// Step 17a: classes and objects (D172, D176, D182, D187). The core is four
// blocks of the collector's (Class, Object, Role, and the list of the
// roles Class does), and each class one more.
test('a class dispatches by its table, its parent\'s where it has none, and an instance is kept while it is reached', () => {
    const knobs = { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' };
    assert.deepEqual(run('obj', 'dispatch', knobs),
        { status: 0, output: 'ab7\n2\n3\n1\n\n\nQ\nP\nOBJECT\n1\n1\n1\nQ\n99\nSCALAR\n1\ntwo instances held: 11 on the heap\nnone held: 6 on the heap\n' });
    assert.deepEqual(run('obj', 'deep'), { status: 0, output: 'a million kept: 1000006 on the heap\n1000000 deep\ndropped: 6 on the heap\n' });
    assert.deepEqual(run('obj', 'cycle', knobs), { status: 0, output: 'one held: 8 on the heap\nnone held: 6 on the heap\n' });
    // Object and Role are instances of Class, and Class of itself; Role is
    // below Object; the core is kept with no frame holding it.
    assert.deepEqual(run('obj', 'core', knobs), { status: 0, output: 'Class\nClass\n1\n1\n\nClass\nthe core alone: 4 on the heap\n' });
});
test("a constructor's pairs are looked at before anything is made, and a call's faults (D178, D187)", () => {
    assert.deepEqual(run('obj', 'new-ok'), { status: 0, output: '3\n1\n' });
    const faults: [string, string][] = [['new-odd', 'an odd number of arguments for P->new: they are names and values by turns'],
        ['new-twice', 'P->new was given x twice'], ['new-missing', 'P->new was not given x, which it needs'],
        ['new-unknown', 'P->new was given ab, which is no parameter of P'], ['new-undef', 'undef where a string is wanted'],
        ['call-undef', 'undef where an object is wanted'], ['call-string', 'not an object'], ['call-reference', 'not an object'],
        ['call-missing', 'an object of Q has no method z'], ['call-container', 'not a value'], ['deref', 'not a reference to an array']];
    for (const [which, what] of faults) assert.deepEqual(run('obj', which), { status: 1, output: `fault: ${what} at obj.pl line 1.\n` }, which);
    for (const which of ['add', 'neg', 'lt', 'eq-num-right', 'concat', 'length', 'say', 'key', 'eq-str']) {
        const what = ['add', 'neg', 'lt', 'eq-num-right'].includes(which) ? 'number' : 'string';
        assert.deepEqual(run('obj', `op-${which}`), { status: 1, output: `2\nfault: a reference where a ${what} is wanted at obj.pl line 1.\n` }, which);
    }
});

// Step 21b (D276, D277, D279): what a collection does with a file whose
// handle nothing holds, a write the system refuses, and a message after
// the handle read last was collected.
test('a collection closes the file of a handle nothing holds, and what it held back is written', () => {
    const each: Record<string, string>[] = [{}, { CURLY_GC_STRESS: '1', CURLY_GC_POISON: '1' }];
    for (const knobs of each) {
        // (Step 21d, D413: and the program may not open it again; one unlinked is forgotten.)
        assert.deepEqual(run('file', 'reap', knobs), { status: 1, output: 'open: 1\nafter a collection: 0\nin the file: kept\n'
            + 'fault: open of a file whose handle was dropped without close: perl may not have written it yet at file.pl line 1.\n' });
        assert.deepEqual(run('file', 'reap-unlinked', knobs), { status: 0, output: 'unlinked: 1\nopens to write: 1\nopens to read: 1\n' });
        assert.deepEqual(run('file', 'twice', knobs), { status: 1, output: 'opens to read: 1\nkept\n'
            + 'fault: open of a file the program has open, one of the two for writing at file.pl line 1.\n' });
        assert.deepEqual(run('file', 'write-failed', knobs), { status: 1, output: 'written\nfault: write to a file failed at file.pl line 1.\n' });
        assert.deepEqual(run('file', 'last-read-lines', knobs), { status: 1, output: 'open after the collection: 0\n'
            + 'fault: a die or a warn with no newline at its end while a file a line was read from is open at file.pl line 1.\n' });
        assert.deepEqual(run('file', 'last-read-none', knobs), { status: 0, output: 'open after the collection: 0\nmsg at file.pl line 1.\nwarned\n' });
    }
});

test('the matcher: its limit at its edge, and as it grows with the string (D232, D244); a run is one frame, and the machine\'s memory is counted (D241, D243)', () => {
    const ways: Record<string, string>[] = [{}, { CURLY_RE_PLAIN: '1' }];
    for (const env of ways) {
        assert.deepEqual(run('regex', 'under', env), { status: 0, output: '1\n' });
        assert.deepEqual(run('regex', 'over', env), { status: 1, output: 'fault: pattern match too long at regex.pl line 3.\n' });
        assert.deepEqual(run('regex', 'grown-under', env), { status: 0, output: '1\n' });
        assert.deepEqual(run('regex', 'grown-over', env), { status: 1, output: 'fault: pattern match too long at regex.pl line 3.\n' });
        assert.deepEqual(run('regex', 'long', env), { status: 0, output: '1\n\nheld the same\n' });
        assert.deepEqual(run('regex', 'run', env), { status: 0, output: '1\n\nheld the same\n' });
        // A frame is 16 bytes, and a million of them are past 4 MB.
        assert.deepEqual(run('regex', 'cap-long', { ...env, CURLY_HEAP_CAP: '4194304' }), { status: 1, output: 'fault: out of memory at regex.pl line 3.\n' });
    }
    // A run is one frame, and what is remembered a bit a byte; plain, a
    // RUN is a frame a character as a SPLIT is.
    assert.deepEqual(run('regex', 'cap-run', { CURLY_HEAP_CAP: '4194304' }), { status: 0, output: '1\n\nheld the same\n' });
    assert.deepEqual(run('regex', 'cap-run', { CURLY_HEAP_CAP: '4194304', CURLY_RE_PLAIN: '1' }), { status: 1, output: 'fault: out of memory at regex.pl line 3.\n' });
});

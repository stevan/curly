import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lex } from '../src/lexer.ts';
import { CompileError } from '../src/errors.ts';

const refused = (src: string, message: string, line: number, col: number) =>
    assert.throws(() => lex(src), (e: unknown) => {
        assert.ok(e instanceof CompileError, String(e));
        assert.deepEqual([e.message, e.line, e.col], [message, line, col]);
        return true;
    });

test('tokens, each with its line and column', () => {
    const tokens = lex('# first\nuse v5.42;\n\tsay 42;  # after\n say\n9223372036854775807 ;');
    assert.deepEqual(tokens.map(t => [t.kind, t.text, t.pos.line, t.pos.col]), [
        ['word', 'use', 2, 1], ['version', 'v5.42', 2, 5], [';', ';', 2, 10],
        ['word', 'say', 3, 2], ['int', '42', 3, 6], [';', ';', 3, 8],
        ['word', 'say', 4, 2], ['int', '9223372036854775807', 5, 1], [';', ';', 5, 21],
        ['eof', '', 5, 22],
    ]);
});

test('an empty file is its end, and a comment needs no newline after it', () => {
    assert.deepEqual(lex(''), [{ kind: 'eof', text: '', pos: { line: 1, col: 1 } }]);
    assert.deepEqual(lex('\n  # only this').at(-1), { kind: 'eof', text: '', pos: { line: 2, col: 14 } });
});

test('a version literal is v, digits, and groups of .digits', () => {
    const kinds = (src: string) => lex(src).map(t => `${t.kind} ${t.text}`.trim());
    assert.deepEqual(kinds('v5.42'), ['version v5.42', 'eof']);
    assert.deepEqual(kinds('v5.42.0'), ['version v5.42.0', 'eof']);
    assert.deepEqual(kinds('v5'), ['version v5', 'eof']);
    assert.deepEqual(kinds('v v5x value'), ['word v', 'word v5x', 'word value', 'eof']);
});

test('a version ends at a blank or a semicolon, as perl has it (T75)', () => {
    const message = (c: string) => `v5.42 runs into '${c}': perl reads a version only before a blank or ';'`;
    refused('use v5.42#c\n;', message('#'), 1, 5);
    refused('use v5.42# c\n;', message('#'), 1, 5);
    refused('v5.42.;', message('.'), 1, 1);
    refused('v5.42x;', message('x'), 1, 1);
    assert.equal(lex('use v5.42 #c\n;').length, 4);
    assert.equal(lex('use v5.42\t;').length, 4);
    assert.equal(lex('use v5.42\n;').length, 4);
    assert.equal(lex('use v5.42').length, 3);
    refused('use v5.42\r\n;', 'a control character (U+000D) is not in the language', 1, 10);
});

const literals = (src: string) => lex(src).slice(0, -1).map(t => `${t.kind} ${t.text}`);
// Each word of `src` on its own: after a value a dot is an operator.
const each = (src: string) => src.split(' ').flatMap(literals);

test('numeric literals (D38)', () => {
    assert.deepEqual(each('0 42 1_000 0x1F 0XfF 0b101 0B1 0o17 0O7 0xff_ff'),
        ['int 0', 'int 42', 'int 1_000', 'int 0x1F', 'int 0XfF', 'int 0b101', 'int 0B1', 'int 0o17', 'int 0O7', 'int 0xff_ff']);
    assert.deepEqual(each('1.5 .5 0.25 1e3 1E3 1.5e-3 .5E+2 1e007 1_0.2_5 1e1_0 0e0'),
        ['num 1.5', 'num .5', 'num 0.25', 'num 1e3', 'num 1E3', 'num 1.5e-3', 'num .5E+2', 'num 1e007', 'num 1_0.2_5', 'num 1e1_0', 'num 0e0']);
    // Leading zeros are the checker's to refuse: they lex.
    assert.deepEqual(each('010 00.5'), ['int 010', 'num 00.5']);
});

test('after a value a dot joins and x repeats; before one a dot begins a number (T90)', () => {
    assert.deepEqual(literals('1 .5'), ['int 1', 'op .', 'int 5']);
    assert.deepEqual(literals('1 . .5'), ['int 1', 'op .', 'num .5']);
    assert.deepEqual(literals('"a".5'), ['str "a"', 'op .', 'int 5']);
    assert.deepEqual(literals('(1).5'), ['( (', 'int 1', ') )', 'op .', 'int 5']);
    assert.deepEqual(literals('length .5'), ['word length', 'num .5']);
    assert.deepEqual(literals('say .5 x .5'), ['word say', 'num .5', 'op x', 'num .5']);
    assert.deepEqual(literals('"a" x 3'), ['str "a"', 'op x', 'int 3']);
    assert.deepEqual(literals('"a"x 3'), ['str "a"', 'op x', 'int 3']);
    assert.deepEqual(literals('2 x(3)'), ['int 2', 'op x', '( (', 'int 3', ') )']);
    assert.deepEqual(literals('1 x"2"'), ['int 1', 'op x', 'str "2"']);
    // Where a value is wanted, x is a word, and so is a longer word after one.
    assert.deepEqual(literals('say x'), ['word say', 'word x']);
    assert.deepEqual(literals('1 xy'), ['int 1', 'word xy']);
    refused('say "a" x3;', 'x3: the repetition operator is a word of its own: write x 3', 1, 9);
    refused('say "a"x3;', 'x3: the repetition operator is a word of its own: write x 3', 1, 8);
    // `x=` is one operator, the assignment, as it is to perl.
    assert.deepEqual(literals('$s x= 3'), ['var $s', 'op x=', 'int 3']);
    assert.deepEqual(literals('$s x =3'), ['var $s', 'op x', 'op =', 'int 3']);
});

const value = (src: string) => {
    const t = lex(src)[0]!;
    assert.equal(t.kind, 'str');
    return t.kind === 'str' ? t.value : '';
};

test('a string in single quotes: a backslash is itself, but before a backslash or the quote', () => {
    assert.equal(value("'abc'"), 'abc');
    assert.equal(value("''"), '');
    assert.equal(value("'a\\b'"), 'a\\b');
    assert.equal(value("'it\\'s'"), "it's");
    assert.equal(value("'a\\nb\\q\\x41'"), 'a\\nb\\q\\x41');
    assert.equal(value("'$x @y \"'"), '$x @y "');
    assert.equal(value("'two\nlines\t'"), 'two\nlines\t');
    assert.equal(value("'a\\\\'"), 'a\\');
    refused("say 'abc", "a string that never ends: it begins with ' here", 1, 5);
    refused("say 'abc\\'", "a string that never ends: it begins with ' here", 1, 5);
});

test('a string in double quotes: the escapes (D43)', () => {
    assert.equal(value('"a\\n\\t\\r\\f\\b\\a\\e\\0"'), 'a\n\t\r\f\b\x07\x1b\0');
    assert.equal(value('"\\\\ \\" \\$ \\@"'), '\\ " $ @');
    assert.equal(value('"\\x41\\x7e\\xFF"'), 'A~\xff');
    assert.equal(value('"\\x{41}\\x{263A}\\x{1F600}\\x{10FFFF}"'), 'A\u263a\u{1F600}\u{10FFFF}');
    assert.equal(value('"\\101\\7\\12\\777\\0000"'), 'A\x07\n\u01ff\x000');
    assert.equal(value('"\\o{101}\\N{U+263a}"'), 'A\u263a');
    assert.equal(value('"\\-\\ \\_\\{\\\'"'), "- _{'");
    assert.equal(value('"it\'s\ntwo # lines"'), "it's\ntwo # lines");
    const at = (src: string, message: string, col: number) => refused(src, message, 1, col);
    at('"\\q"', '\\q is not an escape in the language', 2);
    at('"ab\\8"', '\\8 is not an escape in the language', 4);
    at('"\\c["', '\\c is not an escape in the language', 2);
    at('"\\Fx"', '\\F, the fold case, is not in the language: lc says it for most strings, and perl folds some characters to more than one (D256)', 2);
    at('"x\\E"', '\\E with no \\U, \\L or \\Q before it to end: perl warns that it is useless', 3);
    at('"\\N{LATIN SMALL LETTER A}"', '\\N{...} is not an escape in the language', 2);
    at('"\\x"', '\\x: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}', 2);
    at('"\\x4"', '\\x4: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}', 2);
    at('"\\x4g"', '\\x4: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}', 2);
    at('"\\x{}"', '\\x{...}: hex digits between the braces, and nothing else', 2);
    at('"\\x{4 1}"', '\\x{...}: hex digits between the braces, and nothing else', 2);
    at('"\\x{41"', '\\x{...}: hex digits between the braces, and nothing else', 2);
    at('"\\o{8}"', '\\o{...}: octal digits between the braces, and nothing else', 2);
    at('"\\N{U+}"', '\\N{U+...}: hex digits between the braces, and nothing else', 2);
    at('"\\x{D800}"', '\\x{D800} is not a character: a surrogate, or past U+10FFFF', 2);
    at('"\\x{110000}"', '\\x{110000} is not a character: a surrogate, or past U+10FFFF', 2);
    at('"\\x{FFFFFFFFFFFFFFFFFFFF}"', '\\x{FFFFFFFFFFFFFFFFFFFF} is not a character: a surrogate, or past U+10FFFF', 2);
    at('"\\N{U+DFFF}"', '\\N{U+DFFF} is not a character: a surrogate, or past U+10FFFF', 2);
    at('"\\18"', '\\18: an octal escape that 8 cuts short, and perl warns: write \\001', 2);
    at('"\\129"', '\\129: an octal escape that 9 cuts short, and perl warns: write \\012', 2);
    at('"a\\\tb"', 'a backslash before a tab is not in the language', 3);
    at('"a\\\nb"', 'a backslash before the end of a line is not in the language', 3);
    at('"cost: $"', "'$' in a double-quoted string begins a variable, and no name is hard against it: write \\$ for the character", 8);
    at('"a@ b"', "'@' in a double-quoted string begins an array, and no name is hard against it: write \\@ for the character", 3);
    at('"abc', 'a string that never ends: it begins with " here', 1);
    at('"abc\\', 'a string that never ends: it begins with " here', 1);
    at('"abc\\"', 'a string that never ends: it begins with " here', 1);
});

test('a string with a variable in it is its pieces, each shape with where it stands (step 11a)', () => {
    const pieces = (src: string) => {
        const t = lex(src)[0]!;
        assert.equal(t.kind, 'str');
        return t.kind === 'str' ? t.pieces : undefined;
    };
    assert.equal(pieces('"no variable \\$x \\@a"'), undefined);
    assert.deepEqual(pieces('"a $x b"'), [{ kind: 'text', value: 'a ' }, { kind: 'var', name: 'x', pos: { line: 1, col: 4 } }, { kind: 'text', value: ' b' }]);
    // The longest name; braces end it; and what follows braces is text.
    assert.deepEqual(pieces('"$x_y${x}_y@{a}[0]$#{a}::"'), [
        { kind: 'var', name: 'x_y', pos: { line: 1, col: 2 } }, { kind: 'var', name: 'x', pos: { line: 1, col: 6 } }, { kind: 'text', value: '_y' },
        { kind: 'array', name: 'a', pos: { line: 1, col: 12 } }, { kind: 'text', value: '[0]' }, { kind: 'lastindex', name: 'a', pos: { line: 1, col: 19 } },
        { kind: 'text', value: '::' },
    ]);
    assert.deepEqual(pieces('"@a$#a"'), [{ kind: 'array', name: 'a', pos: { line: 1, col: 2 } }, { kind: 'lastindex', name: 'a', pos: { line: 1, col: 4 } }]);
    // An index: a whole number, with a minus or without, or a scalar.
    assert.deepEqual(pieces('"$a[0]$a[ -12 ]$a[$i]"'), [
        { kind: 'elem', name: 'a', index: { kind: 'int', text: '0', negative: false, pos: { line: 1, col: 5 } }, pos: { line: 1, col: 2 } },
        { kind: 'elem', name: 'a', index: { kind: 'int', text: '12', negative: true, pos: { line: 1, col: 11 } }, pos: { line: 1, col: 7 } },
        { kind: 'elem', name: 'a', index: { kind: 'var', name: 'i', pos: { line: 1, col: 19 } }, pos: { line: 1, col: 16 } },
    ]);
    // A slice: indexes and ranges with commas between, and one after.
    assert.deepEqual(pieces('"@a[0, $i .. 2,]s"'), [
        { kind: 'slice', name: 'a', pos: { line: 1, col: 2 }, indexes: [
            { kind: 'int', text: '0', negative: false, pos: { line: 1, col: 5 } },
            { kind: 'range', pos: { line: 1, col: 11 }, from: { kind: 'var', name: 'i', pos: { line: 1, col: 8 } }, to: { kind: 'int', text: '2', negative: false, pos: { line: 1, col: 14 } } },
        ] },
        { kind: 'text', value: 's' },
    ]);
    // What follows a shape and is text; and a backslash ends a name.
    for (const after of ["'s", ':', ': ', '->', '->y', '->(1)', '-1', '.', ' [0]', ' {a}', '\\[0]', '\\{a}', '\\::y', '\\->[0]', '-\\>[0]', ')', ']', '}', '%', '#']) {
        const found = pieces(`"$x${after}"`)!;
        assert.deepEqual(found[0], { kind: 'var', name: 'x', pos: { line: 1, col: 2 } }, after);
        assert.equal(found.length, 2, after);
    }
    // After a string an operator comes next, as after any value.
    assert.deepEqual(lex('"$x" x 3 . "@a" .5').map(t => t.kind), ['str', 'op', 'int', 'op', 'str', 'op', 'int', 'eof']);
});

test('what a string may not hold of a variable, each at its character (D91, D92)', () => {
    const at = (src: string, message: string, col: number) => refused(src, message, 1, col);
    const index = 'in a string an index is a whole number or a scalar variable (D91): take the index into a my first';
    at('"$a[$i+1]"', index, 7);
    at('"$a[1.5]"', index, 6);
    at('"$a[\'1\']"', index, 5);
    at('"@a[0 ... 1]"', index, 9);
    at('"$a[010]"', '010 in an index in a string: a leading zero makes it octal, to perl; write the number without it', 5);
    at('"$a[9223372036854775808]"', 'an index of 9223372036854775808 or more in a string: perl wraps it round to the other end of the array', 5);
    assert.doesNotThrow(() => lex('"$a[9223372036854775807]$a[-9223372036854775807]$a[0]$a[-0]"'));
    at('"$a[0"', 'an index in a string that does not close: write \\[ for the character', 4);
    at('"$x::y"', "'::' hard after $x in a string: perl reads a variable of another package; write ${x}:: or $x\\::", 4);
    at('"$a[0]::y"', "'::' hard after $a[0] in a string: perl reads a variable of another package; write $a[0]\\::", 7);
    // An element of a hash (step 12b; D99): the key a word or a scalar,
    // hard against its braces; and what may not follow it (T227).
    const key = 'in a string a key is a word or a scalar variable, hard against its braces (D99): take the key into a my first';
    const pieces = (src: string) => { const t = lex(src)[0]!; return t.kind === 'str' ? t.pieces : undefined; };
    assert.deepEqual(pieces('"$h{a} $h{$k}::x->y(1)"'), [
        { kind: 'helem', name: 'h', key: { kind: 'word', text: 'a' }, pos: { line: 1, col: 2 } }, { kind: 'text', value: ' ' },
        { kind: 'helem', name: 'h', key: { kind: 'var', name: 'k', pos: { line: 1, col: 11 } }, pos: { line: 1, col: 8 } }, { kind: 'text', value: '::x->y(1)' }]);
    assert.deepEqual(pieces('"${h}{a}"'), [{ kind: 'var', name: 'h', pos: { line: 1, col: 2 } }, { kind: 'text', value: '{a}' }]);
    at('"$h{ a }"', key, 5);
    at('"$h{a b}"', key, 6);
    at('"$h{\'a\'}"', key, 5);
    at('"$h{1}"', key, 5);
    at('"$h{$k }"', key, 7);
    at('"$h{$k[0]}"', key, 7);
    at('"$h{}"', key, 5);
    at('"$h{a"', key, 5);
    at('"$h{-a}"', key, 5);
    // (Since step 13d a subscript after an element is a chain.)
    assert.doesNotThrow(() => lex('"$h{a}{b}$h{a}[0]$h{a}->[0]$a[0]{k}$a[0][1]$x->[0]"'));
    at('"@h{a}"', "'{' hard after @h in a string: a slice of a hash, to perl, which is not in a string (D99): join it first; or write @{h}{ or @h\\{", 4);
    at('"$#a[1]"', "'[' hard after $#a in a string: another index, to perl; write $#a\\[", 5);
    at('"@a->[0]"', "'->[' hard after @a in a string: a dereference of what that gives, to perl, which is no reference; write @a\\->[", 4);
    at('"${ x }"', 'in a string a name in braces is hard against both of them: ${name}', 2);
    at('"@{a[0, 1]}"', '@{a[...]} in a string: perl warns that it is ambiguous; write @a[...]', 2);
    at('"${\\ $x}"', '${\\ in a string puts code in it, which is cut (D111): work the value out before the string, into a my, and put that in it', 2);
    at('"@{[ $x ]}"', '@{[ in a string puts code in it, which is cut (D111): work the value out before the string, into a my, and put that in it', 2);
    at('"$${x}"', '$${ in a string: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first', 2);
    at('"$$"', "'$' in a double-quoted string begins a variable, and no name is hard against it: write \\$ for the character", 2);
    at('"$#"', "after '$#' in a string comes an array's name, or one in braces: write \\$ for the character", 2);
    at('"@_"', '@_ is not in the language: a sub has a signature (D17)', 2);
    at('"$_[0]"', "$_[ is an element of perl's own @_ or %_, which are not in the language", 2);
    // A character past ASCII hard after a bare name; not after braces or
    // an index, where perl has no name to go on with (T205).
    refused('use utf8;\n"$x\u00e9"', 'a character past ASCII (U+00E9) hard after $x in a string: perl takes a letter, a digit or a mark there into the name; write ${x}', 2, 4);
    assert.doesNotThrow(() => lex('use utf8;\n"${x}\u00e9$a[0]\u00e9@a[0, 1]\u00e9 \u00e9$x"'));
});

test('a string token is the literal as written, and where it starts', () => {
    const tokens = lex('say "a\nb" . \'c\';');
    assert.deepEqual(tokens.map(t => [t.kind, t.text, t.pos.line, t.pos.col]), [
        ['word', 'say', 1, 1], ['str', '"a\nb"', 1, 5], ['op', '.', 2, 4], ['str', "'c'", 2, 6], [';', ';', 2, 9], ['eof', '', 2, 10],
    ]);
});

test('the operators of step 4: the longest wins, and a word is one only where an operator may stand', () => {
    assert.deepEqual(literals('1 <=> 2 <= 3 < 4 == 5 != 6 >= 7 > 8'),
        ['int 1', 'op <=>', 'int 2', 'op <=', 'int 3', 'op <', 'int 4', 'op ==', 'int 5', 'op !=', 'int 6', 'op >=', 'int 7', 'op >', 'int 8']);
    assert.deepEqual(literals('1&&2||3//4'), ['int 1', 'op &&', 'int 2', 'op ||', 'int 3', 'op //', 'int 4']);
    assert.deepEqual(literals('!1 ? !!2 : 3'), ['op !', 'int 1', '? ?', 'op !', 'op !', 'int 2', ': :', 'int 3']);
    assert.deepEqual(literals('1?2:3'), ['int 1', '? ?', 'int 2', ': :', 'int 3']);
    assert.deepEqual(literals('"a"lt"b" cmp 1 eq 2'), ['str "a"', 'op lt', 'str "b"', 'op cmp', 'int 1', 'op eq', 'int 2']);
    assert.deepEqual(literals('1 and 2 or not 3 xor 4'), ['int 1', 'op and', 'int 2', 'op or', 'op not', 'int 3', 'op xor', 'int 4']);
    // Where a value is wanted `lt` and `and` are words, and where an
    // operator is, `not` is; and a longer word is never an operator.
    assert.deepEqual(literals('say lt'), ['word say', 'word lt']);
    assert.deepEqual(literals('1 not 2'), ['int 1', 'word not', 'int 2']);
    assert.deepEqual(literals('1 lt2'), ['int 1', 'word lt2']);
    assert.deepEqual(literals('1 andy 2'), ['int 1', 'word andy', 'int 2']);
    // `true`, `false` and `undef` are values: an operator comes next.
    assert.deepEqual(literals('true .5'), ['word true', 'op .', 'int 5']);
    assert.deepEqual(literals('false x 3'), ['word false', 'op x', 'int 3']);
    assert.deepEqual(literals('undef lt 1'), ['word undef', 'op lt', 'int 1']);
    assert.deepEqual(literals('defined .5'), ['word defined', 'num .5']);
    // Only a sign is ambiguous after a named unary operator.
    assert.deepEqual(literals('defined !1'), ['word defined', 'op !', 'int 1']);
    assert.deepEqual(literals('length ! 1'), ['word length', 'op !', 'int 1']);
    assert.deepEqual(literals('length not 1'), ['word length', 'op not', 'int 1']);
    refused('say defined - 1;', 'defined -: perl warns that this is ambiguous: write defined(-...)', 1, 13);
});

test('a sign after a named unary operator: a blank before it and none after', () => {
    assert.deepEqual(literals('length -5'), ['word length', 'op -', 'int 5']);
    assert.deepEqual(literals('ord +"a"'), ['word ord', 'op +', 'str "a"']);
    assert.deepEqual(literals('length\t-5'), ['word length', 'op -', 'int 5']);
    refused('length\n-5', 'length -: perl warns that this is ambiguous: write length(-...)', 2, 1);
    refused('length\n  -5', 'length -: perl warns that this is ambiguous: write length(-...)', 2, 3);
    refused('length # c\n -5', 'length -: perl warns that this is ambiguous: write length(-...)', 2, 2);
    assert.deepEqual(literals('length(- 5)'), ['word length', '( (', 'op -', 'int 5', ') )']);
    assert.deepEqual(literals('say - 5'), ['word say', 'op -', 'int 5']);
    refused('say length - 5;', 'length -: perl warns that this is ambiguous: write length(-...)', 1, 12);
    refused('say length-5;', 'length -: perl warns that this is ambiguous: write length(-...)', 1, 11);
    refused('say chr +\n65;', 'chr +: perl warns that this is ambiguous: write chr(+...)', 1, 9);
    refused('say uc#c\n-5;', 'uc -: perl warns that this is ambiguous: write uc(-...)', 2, 1);
});

test('use utf8: a character past ASCII, in a string or a comment, on a later line (T73)', () => {
    const tokens = lex('use utf8;\n# caf\u00e9\nsay "\u{1F600}\u00e9" . "a"; # \u263a');
    assert.deepEqual(tokens.slice(3).map(t => [t.kind, t.text, t.pos.line, t.pos.col]), [
        ['word', 'say', 3, 1], ['str', '"\u{1F600}\u00e9"', 3, 5], ['op', '.', 3, 10], ['str', '"a"', 3, 12], [';', ';', 3, 15], ['eof', '', 3, 20],
    ]);
    const needs = (c: string) => `a character past ASCII (${c}) needs 'use utf8;' on a line before it`;
    refused('use utf8; say "\u00e9";', needs('U+00E9'), 1, 16);
    refused('use utf8; # \u00e9', needs('U+00E9'), 1, 13);
    refused('use utf8\n; say "\u00e9";', needs('U+00E9'), 2, 8);
    assert.equal(lex('use utf8\n;\nsay "\u00e9";').length, 7);
    refused('say "\u00e9";\nuse utf8;', needs('U+00E9'), 1, 6);
    refused('use utf8;\nsay \u00e9;', 'a character past ASCII (U+00E9) outside a string or a comment is not in the language', 2, 5);
    refused('use utf8;\nsay "\\\u00e9";', 'a backslash before U+00E9 is not in the language', 2, 6);
    refused('use utf8;\n"\x85', 'a string that never ends: it begins with " here', 2, 1);
    refused('use utf8;\n"a\x00"', 'a control character (U+0000) is not in the language', 2, 3);
});

test('a number hard against an operator is still one number', () => {
    assert.deepEqual(literals('2*.5'), ['int 2', 'op *', 'num .5']);
    assert.deepEqual(literals('2**-.5'), ['int 2', 'op **', 'op -', 'num .5']);
    assert.deepEqual(literals('1e3-1'), ['num 1e3', 'op -', 'int 1']);
    assert.deepEqual(literals('1e-3-1'), ['num 1e-3', 'op -', 'int 1']);
    assert.deepEqual(literals('1e+3+1'), ['num 1e+3', 'op +', 'int 1']);
    assert.deepEqual(literals('7%.5'), ['int 7', 'op %', 'num .5']);
    assert.deepEqual(literals('(.5)'), ['( (', 'num .5', ') )']);
});

test('a number that runs into a letter, a digit or a dot is not one (T62, T78)', () => {
    const not = (text: string) => `${text} is not a number in the language`;
    refused('say 42x3;', not('42x3'), 1, 5);
    refused('say 1.5.5;', not('1.5.5'), 1, 5);
    refused('say .5.5;', not('.5.5'), 1, 5);
    // (`1..3` is a range, from step 9: two dots are an operator.)
    assert.deepEqual(lex('1..3').map(t => t.text), ['1', '..', '3', '']);
    refused('say 0x1.8;', not('0x1.8'), 1, 5);
    refused('say 0x1p3;', not('0x1p3'), 1, 5);
    refused('say 0xG;', not('0xG'), 1, 5);
    refused('say 0b12;', not('0b12'), 1, 5);
    refused('say 0o8;', not('0o8'), 1, 5);
    refused('say 1e;', not('1e'), 1, 5);
    refused('say 1e+;', not('1e'), 1, 5);
    refused('say 1e3e3;', not('1e3e3'), 1, 5);
    refused('say 1.5e3.2;', not('1.5e3.2'), 1, 5);
    refused('say 0x;', not('0x'), 1, 5);
    refused('say 1.e3;', not('1.e3'), 1, 5);
});

test('a point needs a digit after it', () => {
    refused('say 1.;', '1. ends with a point: write 1.0', 1, 5);
    refused('say (1.);', '1. ends with a point: write 1.0', 1, 6);
    refused('say 1. + 2;', '1. ends with a point: write 1.0', 1, 5);
});

test('an underscore goes between two digits (T82)', () => {
    const message = (text: string) => `${text}: an underscore goes between two digits`;
    refused('say 1__0;', message('1__0'), 1, 5);
    refused('say 1_;', message('1_'), 1, 5);
    refused('say 0x_ff;', message('0x_ff'), 1, 5);
    refused('say 0xff_;', message('0xff_'), 1, 5);
    refused('say 1_.5;', message('1_.5'), 1, 5);
    refused('say 1.5_;', message('1.5_'), 1, 5);
    refused('say 1e3_;', message('1e3_'), 1, 5);
    refused('say 0b_1;', message('0b_1'), 1, 5);
});

test('brackets and operators', () => {
    const tokens = lex('say(1+-2 %3)\n* 4;');
    assert.deepEqual(tokens.map(t => [t.kind, t.text, t.pos.line, t.pos.col]), [
        ['word', 'say', 1, 1], ['(', '(', 1, 4], ['int', '1', 1, 5], ['op', '+', 1, 6], ['op', '-', 1, 7],
        ['int', '2', 1, 8], ['op', '%', 1, 10], ['int', '3', 1, 11], [')', ')', 1, 12],
        ['op', '*', 2, 1], ['int', '4', 2, 3], [';', ';', 2, 4], ['eof', '', 2, 5],
    ]);
});

test("the longest of perl's operators is the token, in the language or not (T27)", () => {
    assert.deepEqual(lex('--5 1--2 ++5 2**=3').map(t => t.text), ['--', '5', '1', '--', '2', '++', '5', '2', '**=', '3', '']);
    assert.deepEqual(lex('$x+++$y').map(t => t.text), ['$x', '++', '+', '$y', '']);
    assert.deepEqual(lex('$x---$y').map(t => t.text), ['$x', '--', '-', '$y', '']);
    assert.deepEqual(lex('$x||=1 $x//=1 $x&&=1 $x.=1 $x%=1').map(t => t.text),
        ['$x', '||=', '1', '$x', '//=', '1', '$x', '&&=', '1', '$x', '.=', '1', '$x', '%=', '1', '']);
    // The bit operators (step 22b) are tokens of their own, the longest.
    assert.deepEqual(lex('1<<2 7<<=2 7|=2 1&2 1&&2 ~1 3>>=1').map(t => t.text), ['1', '<<', '2', '7', '<<=', '2', '7', '|=', '2', '1', '&', '2', '1', '&&', '2', '~', '1', '3', '>>=', '1', '']);
    refused('say 6 &.5;', "'&.' is perl's string bitwise operator, which is cut (D204): the bit operators here are numeric", 1, 7);
    refused('say 1 ^^ 2;', "'^^' is not in the language yet", 1, 7);
    refused('say 1 ~~ 2;', "'~~' is not in the language yet", 1, 7);
    // `=~` and `!~` are in since step 19, and a slash where a value may
    // begin is a pattern, after a value a division.
    assert.deepEqual(lex('$s =~ /a\\/b/i; 1 / 2; $s !~ m{x}').map(t => [t.kind, t.text]),
        [['var', '$s'], ['op', '=~'], ['match', '/a\\/b/i'], [';', ';'], ['int', '1'], ['op', '/'], ['int', '2'], [';', ';'], ['var', '$s'], ['op', '!~'], ['match', 'm{x}'], ['eof', '']]);
    refused('say 1 =~ m!x!;', "m!...: a pattern's delimiters are '/' and, after m, a bracket hard against it (D227, T541): m{...}", 1, 10);
    // `s` is a token of its own since step 20c: its pattern as written,
    // its replacement a string's pieces, `$1` among them, its flags; under
    // /e its code is the tokens that follow, to a `substEnd` (D352, D353).
    assert.deepEqual(lex('$s =~ s/a(b)/<$1>/g;').map(t => t.kind === 'subst' ? [t.kind, t.body, t.replacement.pieces?.map(p => p.kind), t.flags, t.code] : [t.kind, t.text]),
        [['var', '$s'], ['op', '=~'], ['subst', 'a(b)', ['text', 'group', 'text'], 'g', false], [';', ';'], ['eof', '']]);
    assert.deepEqual(lex('$s =~ s{(a)}\n {$1 x 2}e / 2;').map(t => [t.kind, t.text]),
        [['var', '$s'], ['op', '=~'], ['subst', 's{(a)}\n {$1 x 2}e'], ['group', '$1'], ['op', 'x'], ['int', '2'], ['substEnd', ''], ['op', '/'], ['int', '2'], [';', ';'], ['eof', '']]);
    refused('$s =~ s|a|b|;', "s|...: an s///'s delimiters are '/' and, around each part, a bracket (D227's rule, T901): s/.../.../ or s{...}{...}", 1, 7);
    // `tr` and `y` are a token of their own since step 20a: their two lists
    // as written, for trans.ts to read (D358).
    assert.deepEqual(lex('$s =~ tr/a-c/A-C/d; $t =~ y{x}\n {y};').map(t => t.kind === 'trans' ? [t.kind, t.word, t.search, t.replacement, t.flags] : [t.kind, t.text]),
        [['var', '$s'], ['op', '=~'], ['trans', 'tr', 'a-c', 'A-C', 'd'], [';', ';'], ['var', '$t'], ['op', '=~'], ['trans', 'y', 'x', 'y', ''], [';', ';'], ['eof', '']]);
    refused('$s =~ tr#a#b#;', "tr#...: a tr's delimiters are '/' and, around each part, a bracket (D227's rule, T901): tr/.../.../ or tr{...}{...}", 1, 7);
    refused('$s =~ tr{a}#b#;', "a '#' between the two parts of a tr: perl takes it for the second part's delimiter when it is hard against the first, and for a comment after a blank (T937); write the second part in brackets", 1, 12);
    refused('say 1 -> 2;', "after '->' comes '[', '{', '(' or a method's name, hard against it: $r->[0], $r->{k}, $f->(...), $o->m", 1, 7);
    refused('say 1 ... 5;', "'...' is not in the language yet", 1, 7);
    refused('say 1 |.= 2;', "'|.=' is perl's string bitwise operator, which is cut (D204): the bit operators here are numeric", 1, 7);
    // With a blank between them they are two, as they are to perl.
    assert.deepEqual(lex('- - + +').map(t => t.text), ['-', '-', '+', '+', '']);
});

test('a character the language has no use for yet', () => {
    refused('say `x`;', "'`' is not in the language yet", 1, 5);
    // An array, its last index, and an element, from step 9.
    assert.deepEqual(lex('@x $#x $x[1] @x[0, 1]').map(t => t.kind), ['array', 'lastindex', 'var', '[', 'int', ']', 'array', '[', 'int', ',', 'int', ']', 'eof']);
    refused('say @ x;', "after '@' comes a name: a letter or '_', then letters, digits and '_'", 1, 5);
    refused('say $# x;', "after '$#' comes an array's name: $#a is the last index of @a", 1, 5);
    refused('say @_;', '@_ is not in the language: a sub has a signature (D17)', 1, 5);
});

test('a variable is a dollar and a name, hard against it (D55)', () => {
    const tokens = lex('my $x = $y_2;\n{ $_z }');
    assert.deepEqual(tokens.map(t => [t.kind, t.text, t.pos.line, t.pos.col]), [
        ['word', 'my', 1, 1], ['var', '$x', 1, 4], ['op', '=', 1, 7], ['var', '$y_2', 1, 9], [';', ';', 1, 13],
        ['{', '{', 2, 1], ['var', '$_z', 2, 3], ['}', '}', 2, 7], ['eof', '', 2, 8],
    ]);
    assert.deepEqual(tokens[1], { kind: 'var', text: '$x', name: 'x', pos: { line: 1, col: 4 } });
    const message = "after '$' comes a name: a letter or '_', then letters, digits and '_'";
    refused('say $ x;', message, 1, 5);
    refused('say ${x};', 'a word alone in ${ ... } is the name of a variable, to perl (${x} is $x): D114 refuses it; name a variable, ${ $r }', 1, 6);
    refused('say $1;', '$1, a variable a match sets, is not in the language: a match where a list is wanted gives what it captured, my ($x) = $s =~ /(...)/; (D228, T554)', 1, 5);
    refused('say $$;', message, 1, 5);
    refused('say $', message, 1, 5);
    // perl's own. `$_` is a token since step 10b, and an element of
    // perl's `@_` is not.
    // `$a` and `$b` are tokens since step 10c: a `sort` block's. That
    // they are nowhere else is the parser's and the resolver's to say.
    assert.deepEqual(lex('my $a = $b;').map(t => t.text), ['my', '$a', '=', '$b', ';', '']);
    assert.deepEqual(lex('say $_;').map(t => t.text), ['say', '$_', ';', '']);
    refused('say $_[0];', "$_[ is an element of perl's own @_ or %_, which are not in the language", 1, 5);
    assert.deepEqual(lex('$ab $_1 $A').map(t => t.text), ['$ab', '$_1', '$A', '']);
    // perl's longest name is 251 characters (T126).
    assert.equal(lex('$' + 'n'.repeat(251)).length, 2);
    refused('my $' + 'n'.repeat(252) + ';', 'a name of more than 251 characters: perl refuses it as too long', 1, 4);
});

test("a sign hard after '=' with a blank after it, which perl warns is an operator reversed (T127)", () => {
    const message = (sign: string) => `'=${sign}' with a blank after it: perl warns that it reads as '${sign}=' reversed; put a blank after the '='`;
    refused('$x =- $y;', message('-'), 1, 4);
    refused('$x =+ $y;', message('+'), 1, 4);
    refused('my $x =-\n$y;', message('-'), 1, 7);
    refused('$x =-\t1;', message('-'), 1, 4);
    for (const src of ['$x =-$y;', '$x = -$y;', '$x = - $y;', '$x=-$y;', '$x ==- 1;', '$x +=- 1;', '$x .=- 1;', '$x -=+ 1;', '$x =--$y;', '$x <=- 1;']) {
        assert.ok(lex(src).length > 3, src);
    }
});

test('after a variable an operator comes, as after any value', () => {
    const kinds = (src: string) => lex(src).map(t => `${t.kind} ${t.text}`).slice(0, -1);
    assert.deepEqual(kinds('$n x 3'), ['var $n', 'op x', 'int 3']);
    assert.deepEqual(kinds('$n .5'), ['var $n', 'op .', 'int 5']);
    assert.deepEqual(kinds('$n.$m'), ['var $n', 'op .', 'var $m']);
    // And after a `++` or `--` that came after one, but not before one.
    assert.deepEqual(kinds('$n++ x 3'), ['var $n', 'op ++', 'op x', 'int 3']);
    assert.deepEqual(kinds('$n-- .5'), ['var $n', 'op --', 'op .', 'int 5']);
    assert.deepEqual(kinds('$n++ or 1'), ['var $n', 'op ++', 'op or', 'int 1']);
    assert.deepEqual(kinds('1 + ++ .5'), ['int 1', 'op +', 'op ++', 'num .5']);
});

// What perl makes of each is in t/561-handle-shapes.pl, which perl checks,
// and in the refused tests after it.
test('a variable first after say or print, a blank, and what could begin a value (T111)', () => {
    const message = (lop: string, tail: string, c: string) =>
        `${lop} $x ${tail}: perl takes $x for a file handle here; put a blank after the '${c}', or none before it`;
    refused('say $x -1;', message('say', '-1', '-'), 1, 5);
    refused('print $x +1;', message('print', '+1', '+'), 1, 7);
    refused('say($x -$y);', message('say', '-$', '-'), 1, 5);
    refused('say (($x -1));', message('say', '-1', '-'), 1, 7);
    refused('say $x\n  # why\n -1;', message('say', '-1', '-'), 1, 5);
    refused('say $x .5;', message('say', '.5', '.'), 1, 5);
    refused('say $x *y;', message('say', '*y', '*'), 1, 5);
    refused('say $x %y;', message('say', '%y', '%'), 1, 5);
    refused('say $x <y;', message('say', '<y', '<'), 1, 5);
    refused('say $x /2;', message('say', '/2', '/'), 1, 5);
    refused('say $x ++;', message('say', '++', '+'), 1, 5);
    // substr and index are list operators to perl too (T125), in their
    // first argument; length and its kin are not.
    refused('say substr($x -1, 0);', message('substr', '-1', '-'), 1, 12);
    refused('say index($x .5, "c");', message('index', '.5', '.'), 1, 11);
    refused('say substr(($x -1), 0);', message('substr', '-1', '-'), 1, 13);
    for (const src of ['say substr($s, $x -1);', 'say substr($s, 0, $x -1);', 'say index($s, $x -1);', 'say length($x -1);',
        'say length $x -1;', 'say uc($x -1);', 'say substr($x - 1, 0);', 'say substr($x-1, 0);', 'say defined($x -1);']) {
        assert.ok(lex(src).length > 3, src);
    }
    // Not a handle: a blank after the operator, none before it, an
    // assignment, a slash that is `//`, and anywhere but first after say.
    for (const src of ['say $x - 1;', 'say $x-1;', 'say $x -= 1;', 'say $x += 1;', 'say $x //2;', 'say $x /= 2;',
        'say $x *2;', 'say $x %2;', 'say $x <2;', 'say $x ."a";', 'say $x . 5;', 'say 1 + $x -1;', 'say -$x -1;',
        'my $y = $x -1;', 'say $x ?1 : 2;', 'say $x x 2;', 'say $x;', 'say $x if $x -1;']) {
        assert.ok(lex(src).length > 3, src);
    }
});

test('a character past ASCII, wherever it stands', () => {
    const needs = (c: string) => `a character past ASCII (${c}) needs 'use utf8;' on a line before it`;
    refused('say 42; # café', needs('U+00E9'), 1, 14);
    refused('\nsay é;', needs('U+00E9'), 2, 5);
    refused('# \u{1F600}', needs('U+1F600'), 1, 3);
    refused('say "é";', needs('U+00E9'), 1, 6);
    // A byte order mark is skipped at offset 0 (D322), and refused anywhere else.
    refused('use v5.42;\n﻿say 1;', needs('U+FEFF'), 2, 1);
    // Half of a pair, which no file that is UTF-8 holds.
    refused('use utf8;\n"\ud800"', 'U+D800 is not a character', 2, 2);
});

test('a control character, wherever it stands', () => {
    refused('use v5.42;\r\nsay 42;', 'a control character (U+000D) is not in the language', 1, 11);
    refused('say 1; # \x04', 'a control character (U+0004) is not in the language', 1, 10);
    refused('say 1;\x1a', 'a control character (U+001A) is not in the language', 1, 7);
    refused('\x00', 'a control character (U+0000) is not in the language', 1, 1);
    refused('say\x0c1;', 'a control character (U+000C) is not in the language', 1, 4);
    refused('# \x7f', 'a control character (U+007F) is not in the language', 1, 3);
});

test("a line that starts '#!', the first or any other (T72)", () => {
    const message = "a line that starts '#!' is not in the language: perl can take switches from it";
    refused('#!/usr/bin/perl -n\nuse v5.42;', message, 1, 1);
    refused('#!', message, 1, 1);
    refused(' \t#!perl', message, 1, 3);
    refused('\n#!/usr/bin/perl -n\nuse v5.42;', message, 2, 1);
    refused('use v5.42;\n  # line 1\n  #!perl -n\nsay 2;', message, 3, 3);
    refused('use v5.42;\nsay\n#!perl\n1;', message, 3, 1);
    // After a token on its line, or after another `#`, it is a comment.
    assert.equal(lex('use v5.42; #!perl -n').length, 4);
    assert.equal(lex('# !perl -n\n# #!perl -n\n##!').length, 1);
});

// Step 15: a comment perl reads as a line directive (T74, T311, D147).
test('a line directive is refused, and comments like one are not', () => {
    const message = "a comment that begins its line '# line' and a number is a line directive, to perl, which changes the line and the file a die names: reword it";
    refused('use v5.42;\n# line 100 "other.pl"\nsay 1;', message, 2, 1);
    refused('use v5.42;\n#line 7\nsay 1;', message, 2, 1);
    refused('use v5.42;\n#\tline\t0\nsay 1;', message, 2, 1);
    refused('use v5.42;\n# line 100x\nsay 1;', message, 2, 1);
    assert.equal(lex('use v5.42;\n  # line 100\n# LINE 100\n# line up\nsay 1; # line 100\n').length, 7);
});

// `...` is a statement where a value may begin, and perl's other range
// after a value (D145).
test('... after a value is not in the language', () => {
    refused('use v5.42; my $x = 1 ... 2;', "'...' is not in the language yet", 1, 22);
});

// Step 12a: hashes.
test('a hash, the fat comma, and a word that is a string (T214, T215)', () => {
    const kinds = (src: string) => lex(src).map(t => `${t.kind} ${t.text}`.trim());
    // `%` is a hash where a value may begin, and the modulus after one.
    assert.deepEqual(kinds('%h = (%g, 5 % 2, $x %2, $h{a} % 3);').filter(k => k.startsWith('hash') || k.startsWith('op %')), ['hash %h', 'hash %g', 'op %', 'op %', 'op %']);
    assert.deepEqual(kinds('$h{a}++ % 2')[5], 'op %');
    assert.deepEqual(kinds('$a[0]++ % 2')[5], 'op %');
    // `=>` is a comma, and the word before it a string, whatever the word.
    assert.deepEqual(kinds('(if => 1, q => 2, v66 => 3, $x => 4, 5 => 6, "s" => 7)'),
        ['( (', 'str if', ', =>', 'int 1', ', ,', 'str q', ', =>', 'int 2', ', ,', 'str v66', ', =>', 'int 3', ', ,', 'var $x', ', =>', 'int 4', ', ,',
            'int 5', ', =>', 'int 6', ', ,', 'str "s"', ', =>', 'int 7', ') )', 'eof']);
    const word = lex('(print	=> 1)')[1]!;
    assert.deepEqual([word.kind, word.kind === 'str' && word.value, word.kind === 'str' && word.bare, word.pos], ['str', 'print', true, { line: 1, col: 2 }]);
    // One word alone in a key's braces is a string; anything else is not.
    assert.deepEqual(kinds('$h{if} $h{ x } $h{x + 1} $h{f()} $h{$k}'),
        ['var $h', '{ {', 'str if', '} }', 'var $h', '{ {', 'str x', '} }', 'var $h', '{ {', 'word x', 'op +', 'int 1', '} }',
            'var $h', '{ {', 'word f', '( (', ') )', '} }', 'var $h', '{ {', 'var $k', '} }', 'eof']);
    const braces = lex('if ($h{a}) { $h{b}{c} }').filter(t => t.kind === '{' || t.kind === '}').map(t => (t.kind === '{' || t.kind === '}') && t.subscript === true);
    // (A key's brace hard after another key's is a key's too: step 13a.)
    assert.deepEqual(braces, [true, true, false, true, true, true, true, false]);
    // A blank before the brace: the brace is a block's, and the parser's to refuse.
    assert.deepEqual(kinds('$h {a}'), ['var $h', '{ {', 'word a', '} }', 'eof']);
});

test('a word is a string on one line (T223, T224), and what a % may not begin', () => {
    const braces = "a word alone in a hash's braces is on one line with them: across the end of a line perl does not make a string of every word; write the word in quotes";
    refused('$h{\n true }', braces, 1, 3);
    refused('$h{true\n}', braces, 1, 3);
    refused('$h{ true # it\n}', braces, 1, 3);
    const fat = (w: string) => `${w} and its '=>' are on one line: across the end of a line perl does not make a string of every word; write the word in quotes`;
    refused('(v65\n=> 1)', fat('v65'), 1, 2);
    refused('(a,\n b # c\n => 1)', fat('b'), 2, 2);
    refused('$h{-bar}', "-bar alone in a hash's braces is the string -bar, to perl: write it in quotes", 1, 4);
    refused('$h{ -bar }', "-bar alone in a hash's braces is the string -bar, to perl: write it in quotes", 1, 5);
    // (A minus before anything else is a minus.)
    assert.equal(lex('$h{-1} $h{-$x} $h{-bar + 1}').length, 18);
    refused('say %_;', "%_ is perl's own, and not in the language", 1, 5);
    refused('say %$r{a};', '%$r{...}: a slice of keys and values is cut (D108)', 1, 5);
    refused('say %h{"a"};', '%h{...} is a slice of keys and values, and not in the language', 1, 5);
    refused('say %a[0];', '%a[...] is a slice of indexes and values, and not in the language', 1, 5);
    // A slice of a hash (step 12b): the array's token, and the braces a key's.
    assert.deepEqual(lex('@h{"a", $k}').map(t => [t.kind, (t.kind === '{' || t.kind === '}') && t.subscript === true]),
        [['array', false], ['{', true], ['str', false], [',', false], ['var', false], ['}', true], ['eof', false]]);
    assert.deepEqual(lex('sub f($x, %) { }').map(t => `${t.kind} ${t.text}`).slice(4, 6), [', ,', 'hash %']);
    refused('say %;', "after '%' comes a name: a letter or '_', then letters, digits and '_'", 1, 5);
    refused(`my %${'h'.repeat(252)};`, 'a name of more than 251 characters: perl refuses it as too long', 1, 4);
    refused(`(${'w'.repeat(252)} => 1)`, 'a word of more than 251 characters: perl refuses it as too long', 1, 2);
});

// Step 13a: which brace is a key's, a new hash's, or a block's (D113), and
// what an arrow may be followed by.
test('a brace where a value may begin is a new hash; where a statement may, a block (D113)', () => {
    const marks = (src: string) => lex(src).filter(t => t.kind === '{' || t.kind === '}')
        .map(t => ((t.kind === '{' || t.kind === '}') && t.subscript ? 'k' : (t.kind === '{' || t.kind === '}') && t.anon ? 'h' : 'b'));
    assert.deepEqual(marks('my $r = {a => {b => 1}};'), ['h', 'h', 'h', 'h']);
    assert.deepEqual(marks('{ my $x = {}; }'), ['b', 'h', 'h', 'b']);
    assert.deepEqual(marks('$r->{a}{b} = (1, {c => 2});'), ['k', 'k', 'k', 'k', 'h', 'h']);
    assert.deepEqual(marks('return {}; if ($x) { }'), ['h', 'h', 'b', 'b']);
    assert.deepEqual(marks('map { +{ n => $_ } } @l;'), ['b', 'h', 'h', 'b']);
    assert.deepEqual(marks('say ref {};'), ['h', 'h']);
    // After a new hash, as after any value, `x` repeats and `%` divides.
    assert.deepEqual(lex('my $x = [1] x 2; my $y = {} % 3;').filter(t => t.kind === 'op').map(t => t.text), ['=', 'x', '=', '%']);
    // A method call (step 17a): an arrow, and the name a plain word.
    assert.deepEqual(lex('$r->foo;').map(t => t.kind), ['var', 'op', 'word', ';', 'eof']);
    refused('$r->$m;', "'->' and a variable: a method chosen by what a variable holds is not in the language yet", 1, 3);
});

// D330: a dereference without braces is lexed as the arrow form perl reads
// it as, the name the reference's alone (T246).
test('a dereference without braces is the arrow form (D330)', () => {
    const shown = (src: string) => lex(src).map(t => `${t.kind} ${t.text}`).join(', ');
    assert.equal(shown('@$r; %$h; $#$r; $$s'), 'var $r, op ->@*, ; ;, var $h, op ->%*, ; ;, var $r, op ->$#*, ; ;, var $s, op ->$*, eof ');
    // After a value `%` is the modulus, to perl as here.
    assert.equal(shown('@$r %$h'), 'var $r, op ->@*, op %, var $h, eof ');
    assert.equal(shown('$$r[0] $$h{k} @$r[1] @$h{k}'), 'var $r, op ->, [ [, int 0, ] ], var $h, op ->, { {, str k, } }, var $r, op ->@, [ [, int 1, ] ], var $h, op ->@, { {, str k, } }, eof ');
    assert.equal(shown('@$_ $$_[0] $x %$h'), 'var $_, op ->@*, var $_, op ->, [ [, int 0, ] ], var $x, op %, var $h, eof ');
    // The arrow is hard against the variable, as `sort $r->@*` needs.
    assert.deepEqual(lex('@$r').slice(0, 2).map(t => t.pos.col), [2, 4]);
    refused('say %$r{a};', '%$r{...}: a slice of keys and values is cut (D108)', 1, 5);
    refused('say @$r [0];', 'a blank between @$r and its subscript: perl reads on into the subscript; write it hard against, @$r[...]', 1, 5);
    refused('say @$r->[0];', 'an arrow after @$r: perl does not compile it, or dies; take the element through the reference itself, $r->[...]', 1, 5);
    refused('say $$r->[0];', 'an arrow after $$r: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = $r->$*; $s->...', 1, 5);
    refused('say $#$r[0];', 'a subscript after $#$r: perl does not compile it', 1, 5);
    refused('say @$1;', "after '@$' comes the name of a scalar variable that holds a reference: @$r, which is $r->@*", 1, 5);
    refused('say @$r::x;', "'::' hard after @$r: perl reads a variable of another package; write $r->...", 1, 5);
    refused('print $$s "a";', 'print $$s ...: perl takes $$s for a file handle here (T26, D278); write print {$$s} ... for a handle, or print $s->$*, ... for its value', 1, 7);
    assert.equal(lex('print $$s . "a"; print $$s if 1;').length, 13);
});

// Step 13c: the scalar through a reference, its tokens, and what may not
// follow it (D108).
test('the scalar through a reference: a postfix form is one token, braces a cast and a brace', () => {
    const shown = (src: string) => lex(src).map(t => `${t.kind}${(t.kind === '{' || t.kind === '}') && t.deref ? '!' : ''} ${t.text}`);
    assert.deepEqual(shown('$r->$* ${ $r }'), ['var $r', 'op ->$*', 'cast $', '{! {', 'var $r', '}! }', 'eof ']);
    // After each a value has ended, and a step after it is one too.
    assert.deepEqual(lex('$r->$* x 2; ${$r} % 2; $r->$*++ - 1;').filter(t => t.kind === 'op').map(t => t.text), ['->$*', 'x', '%', '->$*', '++', '-']);
    refused('say $$$r;', '$$$: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = $r->$*; $s->$*', 1, 5);
    refused('say ${$r}[0];', 'a subscript after the braces of a dereference is cut (D108): write $r->[...], $r->{...}, or the slice $r->@[...], $r->@{...}', 1, 9);
    refused('say ${$r}->[0];', 'an arrow after ${ ... }: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = ${ $r }; $s->[0]', 1, 9);
    refused('say $r->$*[0];', 'a subscript after ->$*: perl does not compile it, or dies; take the element through the reference itself, $r->[...]', 1, 7);
    refused('say $r->$*\n->[0];', 'an arrow after ->$*: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = $r->$*; $s->[0]', 1, 7);
    refused('say ${};', '${} has nothing in its braces: perl does not compile it', 1, 6);
});

// Step 13b: the whole container through a reference, its tokens, and what
// may not follow it or stand in its braces (D108, D114).
test('the whole container through a reference: a postfix form is one token, braces a cast and a brace', () => {
    const shown = (src: string) => lex(src).map(t => `${t.kind}${(t.kind === '{' || t.kind === '}') && t.deref ? '!' : ''} ${t.text}`);
    assert.deepEqual(shown('$r->@* $r->%* $r->$#*'), ['var $r', 'op ->@*', 'var $r', 'op ->%*', 'var $r', 'op ->$#*', 'eof ']);
    assert.deepEqual(shown('@{$r}; %{ $h }; $#{$r}').filter(t => t !== '; ;'), ['cast @', '{! {', 'var $r', '}! }', 'cast %', '{! {', 'var $h', '}! }', 'cast $#', '{! {', 'var $r', '}! }', 'eof ']);
    assert.deepEqual(lex('$r->@[0] $h->@{a}').map(t => `${t.kind}${(t.kind === '{' || t.kind === '}') && t.subscript ? 'k' : ''} ${t.text}`),
        ['var $r', 'op ->@', '[ [', 'int 0', '] ]', 'var $h', 'op ->@', '{k {', 'str a', '}k }', 'eof ']);
    // After each a value has ended: `x` repeats and `%` divides.
    assert.deepEqual(lex('$r->@* x 2; @{$r} % 2; $r->$#* - 1;').filter(t => t.kind === 'op').map(t => t.text), ['->@*', 'x', '%', '->$#*', '-']);
    refused('say @{$r}[0];', 'a subscript after the braces of a dereference is cut (D108): write $r->[...], $r->{...}, or the slice $r->@[...], $r->@{...}', 1, 9);
    refused('say @{$r}\n {a};', 'a subscript after the braces of a dereference is cut (D108): write $r->[...], $r->{...}, or the slice $r->@[...], $r->@{...}', 1, 9);
    refused('say @{$r}->[0];', "an arrow after the braces of a dereference: to perl it is an array used as a reference, which dies (D108); write the arrow after the reference itself", 1, 9);
    refused('say $r->@* [0];', 'a subscript after ->@*: perl does not compile it, or dies; take the element through the reference itself, $r->[...]', 1, 7);
    refused('say $r->%*->{a};', 'a subscript after ->%*: perl does not compile it, or dies; take the element through the reference itself, $r->[...]', 1, 7);
    refused('say @{};', '@{} has nothing in its braces: perl does not compile it', 1, 6);
    refused('say %{ {} };', "'{' first in the braces of %{ ... }: perl takes it for a block, and does not compile it; write %{ +{ ... } }", 1, 6);
    refused('say $#{ a };', 'a word alone in $#{ ... } is the name of a variable, to perl ($#{a} is $#a): D114 refuses it; name a variable, $#{ $r }', 1, 7);
    refused('say @{true\n};', 'a word alone in @{ ... } is the name of a variable, to perl (@{true} is @true): D114 refuses it; name a variable, @{ $r }', 1, 6);
    // A word that is not alone is a call, or a word operator.
    assert.equal(lex('@{ f() } @{ not $x }').length, 12);
});

// Step 13d: references in a string, the pieces the lexer makes of them,
// where a chain ends, and what may not follow one (D108, D111, D114).
test('references in a string: a chain, the whole container, the scalar and a slice through one', () => {
    const pieces = (src: string) => {
        const t = lex(src)[0]!;
        assert.equal(t.kind, 'str');
        const show = (p: unknown): string => {
            const q = p as { kind: string; name?: string; value?: string; head?: unknown; index?: { kind: string; text?: string; name?: string }; key?: { kind: string; text?: string; name?: string }; last?: true; indexes?: unknown[] };
            if (q.kind === 'text') return JSON.stringify(q.value);
            if (q.kind === 'var') return `$${q.name}`;
            if (q.kind === 'elem') return `$${q.name}[${q.index!.text ?? '$' + q.index!.name}]`;
            if (q.kind === 'helem') return `$${q.name}{${q.key!.text ?? '$' + q.key!.name}}`;
            if (q.kind === 'chain') return `${show(q.head)}${q.key ? `{${q.key.text ?? '$' + q.key.name}}` : `[${q.index!.text ?? '$' + q.index!.name}]`}`;
            if (q.kind === 'deref') return `${q.last ? 'last' : 'whole'}(${show(q.head)})`;
            if (q.kind === 'sderef') return `scalar(${show(q.head)})`;
            if (q.kind === 'dslice') return `slice(${show(q.head)}, ${q.indexes!.length})`;
            return q.kind;
        };
        return ((t as { pieces?: unknown[] }).pieces ?? []).map(show);
    };
    assert.deepEqual(pieces('"$r->[0]$r->{k} $a[0][1]$h{a}{b}|$r->[$i]->{$k}[2]"'),
        ['$r[0]', '$r{k}', '" "', '$a[0][1]', '$h{a}{b}', '"|"', '$r[$i]{$k}[2]']);
    assert.deepEqual(pieces('"$r->@*,$r->$#*,$s->$*,$r->@[0, 1 .. 2],$a[0]->@*"'),
        ['whole($r)', '","', 'last($r)', '","', 'scalar($s)', '","', 'slice($r, 2)', '","', 'whole($a[0])']);
    assert.deepEqual(pieces('"@{$r}${ $s }$#{  $r->[0]{k} }"'), ['whole($r)', 'scalar($s)', 'last($r[0]{k})']);
    // What perl leaves as text after a chain.
    assert.deepEqual(pieces('"$r->[0] [1]$r->[0]->x$r->[0]::x$r->@*::x$r->[0]->"'),
        ['$r[0]', '" [1]"', '$r[0]', '"->x"', '$r[0]', '"::x"', 'whole($r)', '"::x"', '$r[0]', '"->"']);
    refused('"$r->@*[0]"', "'[' hard after $r->@* in a string: a subscript after the whole array through a reference is refused (D114; perl reads on after braces, and after a postfix form it is text); write $r->@*\\[", 1, 8);
    refused('"@{$r}->[0]"', "'->[' hard after @{$r} in a string: a subscript after the whole array through a reference is refused (D114; perl reads on after braces, and after a postfix form it is text); write @{$r}\\->[", 1, 7);
    refused('"$r->[0]->@x"', "'->@' hard after $r->[0] in a string: perl reads on, into a dereference or a variable after the arrow, and the language takes ->@*, ->$#*, ->$* and ->@[...] there (D111); write $r->[0]\\->@", 1, 9);
    refused('"$r->@{k}"', "'->@{' hard after $r in a string: a slice of a hash through a reference, which is not in a string (D99, D111): join it first; or write $r\\->@{", 1, 4);
    refused('"@{$r [0]}"', 'in a string what stands in @{ ... } is a scalar variable, with subscripts or without (D111): take the reference into a my first', 1, 7);
    refused('"@{[ 1 ]}"', '@{[ in a string puts code in it, which is cut (D111): work the value out before the string, into a my, and put that in it', 1, 2);
    refused('"@$$r"', '@$$ in a string: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first', 1, 2);
    refused('"@$r{a}"', "'{' hard after @$r in a string: a slice of a hash through a reference, which is not in a string (D99, D111): join it first; or write @$r\\{", 1, 5);
    // D330: the same pieces as the arrow forms.
    const same = (src: string) => JSON.stringify((lex(src)[0] as { pieces?: unknown }).pieces).replaceAll(/"pos":\{[^}]*\}/g, '');
    assert.ok(same('"$$r[0]{a}"').includes('chain'));
    assert.equal(same('"$$r[0]{a}"'), same('"$r->[0]{a}"'));
    assert.equal(same('"$$_[0]"'), same('"$_->[0]"'));
    assert.equal(same('"@$r $#$r @$r[0, 1] $$s"'), same('"$r->@* $r->$#* $r->@[0, 1] $s->$*"'));
    refused('"$a[0]::x"', "'::' hard after $a[0] in a string: perl reads a variable of another package; write $a[0]\\::", 1, 7);
});

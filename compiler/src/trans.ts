// A transliteration's two lists to the table the runtime walks (step 20a;
// D351, D358): `tr/SEARCH/REPLACEMENT/FLAGS` read, every list or flag
// outside what perl reads in silence refused where it stands, and the
// table made: ranges of characters, sorted and apart, each with what its
// characters become (runtime/trans.c, `rt_trans`). Nothing is
// interpolated; a list is characters, ranges and escapes.
import { refuse } from './errors.ts';
import type { Pos } from './ast.ts';

// What a range's characters become, as runtime/rt.h numbers it.
export const TR = { IDENTITY: 0, LINEAR: 1, CONSTANT: 2, DELETE: 3 } as const;

// The table: `ranges` four numbers each (first, last, kind, and the
// character the first becomes or each becomes); under /c the table takes
// every character no range holds and does `ckind` and `cto` with it.
// `mode`: a count changes nothing and reads any value; a copy is `/r`; a
// change needs a place, and stores (D354, D355).
export type TransTable = {
    ranges: number[];
    complement: boolean;
    ckind: number;
    cto: number;
    squeeze: boolean;
    mode: 'count' | 'copy' | 'change';
};

const ESCAPES: Readonly<Record<string, number>> = { n: 10, t: 9, r: 13, f: 12, b: 8, a: 7, e: 27 };
const CASE_ESCAPES = 'ULulQEF';
const isOctal = (c: string): boolean => c >= '0' && c <= '7';
const isHex = (c: string): boolean => /^[0-9A-Fa-f]$/.test(c);
const isWordChar = (c: string): boolean => /^[A-Za-z0-9_]$/.test(c);
const hex = (n: number): string => n.toString(16).toUpperCase().padStart(4, '0');
const shown = (c: number): string => (c >= 0x21 && c <= 0x7e ? String.fromCodePoint(c) : `U+${hex(c)}`);

// One character of a list: what it is, where it stands, and whether it is
// a `-` written as itself, which alone makes a range (T917).
type Atom = { c: number; pos: Pos; hyphen: boolean };
type Seg = { lo: number; hi: number; pos: Pos };

// A list's text, between its delimiters, to its characters and ranges in
// order. `which` names it in a message.
const readList = (body: string, at: Pos, which: string): Seg[] => {
    const cs: string[] = [];
    const ps: Pos[] = [];
    {
        let line = at.line, col = at.col;
        for (const ch of body) {
            cs.push(ch);
            ps.push({ ...at, line, col });
            if (ch === '\n') { line += 1; col = 1; } else col += 1;
        }
    }
    let i = 0;
    const atoms: Atom[] = [];
    const braced = (where: Pos, lead: string, ok: (c: string) => boolean, base: number): number => {
        i += 1;
        let digits = '';
        while (i < cs.length && ok(cs[i]!)) digits += cs[i++];
        if (digits === '' || cs[i] !== '}') refuse(`${lead}...}: ${base === 16 ? 'hex' : 'octal'} digits between the braces, and nothing else`, where);
        i += 1;
        const n = parseInt(digits, base);
        if (n > 0x10ffff || (n >= 0xd800 && n <= 0xdfff)) refuse(`${lead}${digits}} is not a character: a surrogate, or past U+10FFFF`, where);
        return n;
    };
    while (i < cs.length) {
        const where = ps[i]!;
        const ch = cs[i]!;
        if (ch === '$' || ch === '@') {
            refuse(`'${ch}' in ${which} of a tr: tr interpolates nothing, so perl takes it for the character (T902); write \\${ch} for it`, where);
        }
        if (ch !== '\\') {
            atoms.push({ c: ch.codePointAt(0)!, pos: where, hyphen: ch === '-' });
            i += 1;
            continue;
        }
        i += 1;
        const e = cs[i] ?? '';
        if (e === '') refuse(`a backslash at the end of ${which} of a tr`, where);
        if (ESCAPES[e] !== undefined) {
            atoms.push({ c: ESCAPES[e]!, pos: where, hyphen: false });
            i += 1;
        } else if (isOctal(e)) {
            let digits = '';
            while (digits.length < 3 && i < cs.length && isOctal(cs[i]!)) digits += cs[i++];
            if (digits.length < 3 && /^[0-9]$/.test(cs[i] ?? '')) {
                refuse(`\\${digits}${cs[i]}: an octal escape that ${cs[i]} cuts short, and perl warns: write \\${digits.padStart(3, '0')}`, where);
            }
            atoms.push({ c: parseInt(digits, 8), pos: where, hyphen: false });
        } else if (e === 'x' && cs[i + 1] === '{') {
            i += 1;
            atoms.push({ c: braced(where, '\\x{', isHex, 16), pos: where, hyphen: false });
        } else if (e === 'x') {
            i += 1;
            let digits = '';
            while (digits.length < 2 && i < cs.length && isHex(cs[i]!)) digits += cs[i++];
            if (digits.length !== 2) refuse(`\\x${digits}: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}`, where);
            atoms.push({ c: parseInt(digits, 16), pos: where, hyphen: false });
        } else if (e === 'o' && cs[i + 1] === '{') {
            i += 1;
            atoms.push({ c: braced(where, '\\o{', isOctal, 8), pos: where, hyphen: false });
        } else if (e === 'N' && cs[i + 1] === '{' && cs[i + 2] === 'U' && cs[i + 3] === '+') {
            i += 3;
            atoms.push({ c: braced(where, '\\N{U+', isHex, 16), pos: where, hyphen: false });
        } else if (CASE_ESCAPES.includes(e)) {
            refuse(`\\${e} in ${which} of a tr: perl knows no case escape there, warns that it passes it through, and takes the letter (T920)`, where);
        } else if (isWordChar(e)) {
            refuse(`\\${e} in ${which} of a tr is no escape perl knows there: it warns, and takes the letter (T902)`, where);
        } else if (e === '\n' || e === '\t') {
            refuse(`a backslash before ${e === '\n' ? 'the end of a line' : 'a tab'} is not in the language`, where);
        } else {
            // A backslash before any other character is that character:
            // `\-`, `\\`, the delimiter, a blank, punctuation (T917).
            atoms.push({ c: e.codePointAt(0)!, pos: where, hyphen: false });
            i += e.length;
        }
    }
    // A `-` written as itself, between two characters, makes a range; first
    // or last it is itself (T907). One hard after a range, and not last, is
    // a death to perl (T920).
    const segs: Seg[] = [];
    let k = 0;
    let afterRange = false;
    while (k < atoms.length) {
        const a = atoms[k]!;
        const dash = atoms[k + 1];
        const to = atoms[k + 2];
        if (dash?.hyphen && to !== undefined) {
            if (a.c > to.c) refuse(`the range ${shown(a.c)}-${shown(to.c)} in ${which} of a tr runs downward: perl dies, 'Invalid range' (T907)`, a.pos);
            segs.push({ lo: a.c, hi: to.c, pos: a.pos });
            k += 3;
            afterRange = true;
            continue;
        }
        if (afterRange && a.hyphen && k + 1 < atoms.length) {
            refuse(`a '-' hard after a range in ${which} of a tr, and not last: perl dies, 'Ambiguous range in transliteration operator' (T920); write \\- for the character`, a.pos);
        }
        segs.push({ lo: a.c, hi: a.c, pos: a.pos });
        afterRange = false;
        k += 1;
    }
    return segs;
};

const size = (segs: readonly Seg[]): number => segs.reduce((n, s) => n + (s.hi - s.lo + 1), 0);

// The character at place `k` of a list, by its ranges.
const charAt = (segs: readonly Seg[], k: number): { c: number; left: number } => {
    let p = 0;
    for (const s of segs) {
        const n = s.hi - s.lo + 1;
        if (k < p + n) return { c: s.lo + (k - p), left: p + n - k };
        p += n;
    }
    throw new Error('a place past the end of a list');
};

type Piece = { lo: number; hi: number; kind: number; to: number };

// `pieces` with what earlier ones already hold taken out: a character
// given twice takes its first place (T907).
const firstWins = (pieces: readonly Piece[]): Piece[] => {
    const held: [number, number][] = [];
    const out: Piece[] = [];
    for (const p of pieces) {
        let parts: Piece[] = [p];
        for (const [lo, hi] of held) {
            const next: Piece[] = [];
            for (const q of parts) {
                if (hi < q.lo || lo > q.hi) { next.push(q); continue; }
                if (q.lo < lo) next.push({ ...q, hi: lo - 1 });
                if (q.hi > hi) next.push({ ...q, lo: hi + 1, to: q.kind === TR.LINEAR ? q.to + (hi + 1 - q.lo) : q.to });
            }
            parts = next;
        }
        out.push(...parts);
        held.push([p.lo, p.hi]);
    }
    return out.sort((a, b) => a.lo - b.lo);
};

export const compileTrans = (word: string, search: string, searchAt: Pos, replacement: string, replacementAt: Pos, flags: string, flagsAt: Pos): TransTable => {
    const seen = new Set<string>();
    for (const f of flags) {
        if (seen.has(f)) refuse(`/${f} given twice`, flagsAt);
        seen.add(f);
        if (!'cdsr'.includes(f)) refuse(`'${f}' after ${word}/// is no flag of perl's: perl does not compile it`, flagsAt);
    }
    const c = seen.has('c'), d = seen.has('d'), s = seen.has('s'), r = seen.has('r');
    const S = readList(search, searchAt, 'the search list');
    const R = readList(replacement, replacementAt, 'the replacement list');
    const slen = size(S), rlen = size(R);
    const mode = r ? 'copy' : rlen === 0 && !d && !s ? 'count' : 'change';
    if (c) {
        // Under /c the table takes what the search list does not hold, and
        // perl maps each such character by its place among them (T903): one
        // character, or none, says it plainly.
        if (rlen > 1) refuse('under /c a replacement of more than one character: perl maps each character by its place in the complement of the search list (T903); write one character', replacementAt);
        if (rlen === 1 && d) refuse('under /c and /d a replacement: perl makes the first character of the complement the replacement, and deletes the rest (T913); leave the replacement empty to delete them all', replacementAt);
        const held = firstWins(S.map(x => ({ lo: x.lo, hi: x.hi, kind: TR.IDENTITY, to: 0 })));
        // Neighbouring ranges joined: the runtime asks only whether a range
        // holds the character.
        const ranges: number[] = [];
        for (const p of held) {
            const n = ranges.length;
            if (n > 0 && ranges[n - 3]! + 1 >= p.lo) ranges[n - 3] = Math.max(ranges[n - 3]!, p.hi);
            else ranges.push(p.lo, p.hi, TR.IDENTITY, 0);
        }
        const one = rlen === 1 ? charAt(R, 0).c : 0;
        return { ranges, complement: true, ckind: rlen === 1 ? TR.CONSTANT : d ? TR.DELETE : TR.IDENTITY, cto: one, squeeze: s, mode };
    }
    if (rlen > slen) refuse('a replacement list longer than the search list: perl warns, and drops the rest (T907)', replacementAt);
    if (d && rlen > 0 && rlen === slen) refuse('/d with a replacement as long as the search list: there is nothing for it to delete, and perl warns (T922)', flagsAt);
    // Each character of the search list, by its place, to the character at
    // that place in the replacement; past its end, the last again, or
    // deleted under /d, or itself when the replacement is empty (T907,
    // T922).
    const pieces: Piece[] = [];
    let place = 0;
    for (const seg of S) {
        let ch = seg.lo;
        while (ch <= seg.hi) {
            let n: number, kind: number, to: number;
            if (place < rlen) {
                const at = charAt(R, place);
                n = Math.min(seg.hi - ch + 1, at.left);
                kind = TR.LINEAR;
                to = at.c;
            } else {
                n = seg.hi - ch + 1;
                kind = d ? TR.DELETE : rlen === 0 ? TR.IDENTITY : TR.CONSTANT;
                to = rlen === 0 ? 0 : charAt(R, rlen - 1).c;
            }
            pieces.push({ lo: ch, hi: ch + n - 1, kind, to });
            ch += n;
            place += n;
        }
    }
    const held = firstWins(pieces);
    // perl 5.42 answers by how it holds the string when a table makes a
    // character below U+0100 one past U+00FF (T910): refused, whichever way
    // the crossing comes.
    for (const p of held) {
        if (p.lo > 0xff) continue;
        const top = Math.min(p.hi, 0xff);
        const made = p.kind === TR.LINEAR ? p.to + (top - p.lo) : p.kind === TR.CONSTANT ? p.to : -1;
        if (made > 0xff) {
            refuse(`a tr that makes ${shown(p.kind === TR.LINEAR ? p.lo + Math.max(0, 0x100 - p.to) : p.lo)}, below U+0100, a character past U+00FF: perl 5.42's answer goes by how it holds the string (T910)`, searchAt);
        }
    }
    // A written replacement that makes every character itself: perl never
    // touches the place, where every other tr makes it a string (T911).
    if (rlen > 0 && !d && !s && held.every(p => p.kind === TR.LINEAR && p.to === p.lo)) {
        refuse(`a replacement that makes every character itself: perl leaves the value as it is, where any other tr makes it a string (T911); to count, leave the replacement empty, ${word}/.../.../ with nothing between the last two`, replacementAt);
    }
    const ranges: number[] = [];
    for (const p of held) ranges.push(p.lo, p.hi, p.kind, p.to);
    return { ranges, complement: false, ckind: 0, cto: 0, squeeze: s, mode };
};

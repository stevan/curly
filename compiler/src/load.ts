// The loader (step 18a; D344, D345): a program's own files, found as the
// program compiles and never as it runs (D20). From the main file's tree,
// each `use Name;` is found under the `-I` directories, read, lexed and
// parsed, depth first, and the result is one program: every file's
// statements together, in the order perl runs them (T848), a module's
// before the rest of the file that uses it and each file once.
//
//   main.pl: use A; use B;     A.pm: use C;      B.pm: use C;
//   body = [ C's statements | A's | B's | main.pl's ]
//
// perl loads a module at the `use`, as it compiles the line: so before any
// later line of the using file is compiled, which is why a cycle is refused
// (T858) and why a file may name only what it uses itself (the resolver's
// rule, D344.3): what a file can reach by name has then run in full before
// any of the file does.
//
// What a directory holds decides what perl would load, so the loader reads
// directories too (T866 to T868), through `Files`, which the driver gives.
import { CompileError, refuse } from './errors.ts';
import { lex } from './lexer.ts';
import { parse } from './parser.ts';
import { PREAMBLE_FILES } from './names.ts';
import type { Pos, Program, SourceFile, Stmt, UseMod } from './ast.ts';

// The file system, as the loader asks of it: what a path is; a
// directory's entries; a file's text, or where its first byte that is not
// UTF-8 stands (D24).
export type Files = {
    kind: (path: string) => 'file' | 'dir' | undefined;
    list: (dir: string) => readonly string[];
    read: (path: string) => { text: string } | { bad: { line: number; col: number } };
};

// No file system at all: for a front that reads one file and is given no
// `-I` (the census's, the fuzzer's), where every `use Name;` finds nothing.
export const NO_FILES: Files = { kind: () => undefined, list: () => [], read: () => ({ bad: { line: 1, col: 1 } }) };

// What is wrong with an `-I` directory as it is written or as it stands,
// if anything: a message for the driver, which stops with it.
export const incFault = (dir: string, fs: Files): string | undefined => {
    // perl drops one leading `./` and one trailing slash from the path it
    // names a module by, and `.` altogether (T869).
    if (dir === '' || dir === '.' || dir.startsWith('./') || dir.endsWith('/')) {
        return `-I ${dir}: perl names a module's file by another spelling of this directory (T869); name it with no leading ./ and no trailing slash, and not as .`;
    }
    if (fs.kind(dir) !== 'dir') return `-I ${dir}: not a directory`;
    const entries = fs.list(dir);
    // perl searches DIR/VERSION/ARCH, DIR/VERSION and DIR/ARCH before DIR,
    // where they are there (T867).
    const own = entries.find(e => fs.kind(`${dir}/${e}`) === 'dir' && (/^5\.\d+(\.\d+)?$/.test(e) || /^(x86_64|aarch64|arm64|amd64|i[3-6]86|darwin|MSWin32|cygwin)([-.].*)?$/.test(e)));
    if (own !== undefined) return `-I ${dir}: it holds a directory ${own}, named as perl names a version's or a machine's, which perl searches before ${dir} itself (T867)`;
    // A file perl's own preamble loads, whatever its case (T868), or the
    // .pmc perl would run in its place (T877).
    for (const path of PREAMBLE_FILES.flatMap(p => [p, p + 'c'])) {
        let [at, found]: [string, boolean] = [dir, true];
        for (const part of path.split('/')) {
            const entry = (found ? fs.list(at) : []).find(e => e.toLowerCase() === part.toLowerCase());
            if (entry === undefined) { found = false; break; }
            at = `${at}/${entry}`;
        }
        if (found) return `-I ${dir}: it holds ${at}, and perl's own preamble loads ${path.replace(/\.pmc$/, '.pm')}, looking under -I first (T868)`;
    }
    return undefined;
};

// Where a module's file is: `Name::Part` is `Name/Part.pm` under the first
// `-I` directory that has it (T857); a refusal when none has. The parser
// asks this at the `use` line too, so that a module that is not there is
// what is refused, and not something further down that follows from it.
export const locate = (incs: readonly string[], fs: Files) => (name: string, at: Pos): string => {
    const rel = name.split('::').join('/') + '.pm';
    // The oracle's own module, which its marked run loads (D15).
    if (name === 'Warned') refuse('use Warned: the name is the oracle\'s own, for the module that marks perl\'s warnings', at);
    for (const dir of incs) {
        // perl runs NAME.pmc in NAME.pm's place, from the first
        // directory that has either (T866).
        if (fs.kind(`${dir}/${rel}c`) !== undefined) refuse(`use ${name}: ${dir}/${rel}c is there, and perl loads a .pmc in the .pm's place (T866)`, at);
        if (fs.kind(`${dir}/${rel}`) === 'file') return `${dir}/${rel}`;
    }
    return refuse(`'use ${name}' is not in the language: no ${rel} under ${incs.length ? incs.map(d => `-I ${d}`).join(', ') : 'any -I directory, none being given'}; a module is a file of the program's own (D344), and perl's are not in the language`, at);
};

type Loaded = { id: number; name: string; path: string; body: readonly Stmt[]; end: Pos; uses: number[]; chain: readonly Pos[] };

const usesOf = (body: readonly Stmt[]): UseMod[] => body.filter((s): s is UseMod => s.kind === 'usemod');
const hasOpen = (body: readonly Stmt[]): Stmt | undefined => body.find(s => s.kind === 'pragma' && s.name === 'open');

// `main` is the main file's tree, parsed by the driver; `incs` the `-I`
// directories in the order given, each already passed by `incFault`.
export const load = (main: Program, mainPath: string, incs: readonly string[], fs: Files): Program => {
    // The path of each file by its number, for a refusal made in here.
    const paths: string[] = [mainPath];
    try {
        return loadAll(main, mainPath, incs, fs, paths);
    } catch (e) {
        if (e instanceof CompileError && e.file > 0) e.path = paths[e.file];
        throw e;
    }
};

const loadAll = (main: Program, mainPath: string, incs: readonly string[], fs: Files, paths: string[]): Program => {
    const byName = new Map<string, Loaded>();
    // The files in the order their statements run: a file after what it uses.
    const order: Loaded[] = [];
    // The `use`s on the way in from the main file, and the modules being
    // loaded there.
    const chain: Pos[] = [];
    const loading: string[] = [];
    let ids = 1;

    const find = (u: UseMod): string => locate(incs, fs)(u.name, u.named);

    const visit = (file: Loaded): void => {
        for (const u of usesOf(file.body)) {
            const seen = byName.get(u.name);
            if (seen !== undefined) {
                // Loaded once, by name (T857, T875).
                if (loading.includes(u.name)) refuse(`use ${u.name}: a cycle, ${[...loading.slice(loading.indexOf(u.name)), u.name].join(' uses ')}; perl runs one file's statements before the other's subs exist (D344, T858)`, u.named);
                if (!file.uses.includes(seen.id)) file.uses.push(seen.id);
                continue;
            }
            // perl counts the `use` lines it is inside of, and stops at a
            // thousand: `Too many nested BEGIN blocks` (T878).
            if (chain.length >= 999) refuse(`use ${u.name}: the thousandth use inside a use; perl dies "Too many nested BEGIN blocks, maximum of 1000 allowed" (T878)`, u.named);
            const path = find(u);
            if (/[^\x20-\x7e]/.test(path)) refuse(`use ${u.name}: ${path} is not printable ASCII, and perl names a file by its bytes`, u.named);
            const id = ids++;
            paths[id] = path;
            const got = fs.read(path);
            if ('bad' in got) refuse('a byte that is not UTF-8', { ...got.bad, file: id });
            const tree = parse(lex((got as { text: string }).text, id), path, u.name, locate(incs, fs));
            const mod: Loaded = { id, name: u.name, path, body: tree.body, end: tree.end, uses: [], chain: [...chain, u.semi] };
            byName.set(u.name, mod);
            file.uses.push(id);
            checkModule(mod);
            chain.push(u.semi);
            loading.push(u.name);
            visit(mod);
            loading.pop();
            chain.pop();
            order.push(mod);
        }
    };

    // What a module's file must be, beyond what a program's must (T852,
    // T853): its package the name it was loaded by, and its subs a
    // package's.
    const checkModule = (mod: Loaded): void => {
        for (const s of mod.body) {
            if (s.kind === 'package' && !s.block && s.name !== mod.name) refuse(`package ${s.name} in ${mod.path}: the file is loaded as ${mod.name}, and its package line says that name or is not there (D344, T852)`, s.named);
            if (s.kind === 'sub' && !s.name.includes('::')) refuse(`sub ${s.name} in a module with no package line: perl makes it a sub of main (T853); say package ${mod.name}; at the top (D344)`, s.named);
        }
    };

    const top: Loaded = { id: 0, name: 'main', path: mainPath, body: main.body, end: main.end, uses: [], chain: [] };
    visit(top);
    order.push(top);

    // `use open` (D345, T862, T863): in every file or in none, and above a
    // file's first `use Name;`. perl turns the layer on where it compiles
    // the line, for every file after, and gives an `open()` its own file's.
    const withOpen = order.filter(f => hasOpen(f.body) !== undefined);
    if (withOpen.length > 0) {
        for (const f of order) {
            const open = hasOpen(f.body);
            if (open === undefined) refuse(`${f.path} has no use open ':std', ':encoding(UTF-8)'; and ${withOpen[0]!.path} has: every file of a program says it, or none (D345): to perl the layer is on from where the line is compiled, and an open()'s is its own file's (T862, T863)`, f.body[0]?.pos ?? f.end);
            const first = usesOf(f.body)[0];
            if (first !== undefined && f.body.indexOf(first) < f.body.indexOf(open!)) refuse(`use open below use ${first.name}: perl runs the module's statements before the layer is on (T862); put it above the first use of a module (D345)`, open!.pos);
        }
    }

    // A package is declared once in the program (D344): perl would join
    // two of a name into one.
    const packages = new Map<string, Pos>();
    for (const f of order) {
        for (const s of f.body) {
            if (s.kind !== 'package') continue;
            if (packages.has(s.name)) refuse(`package ${s.name} again: a package is declared once in the program, by one package line or one block (D344)`, s.named);
            packages.set(s.name, s.named);
        }
    }

    // A program of one file is as it was.
    if (order.length === 1) return main;

    const body: Stmt[] = [];
    const files: SourceFile[] = [];
    for (const f of order) {
        const line = f.body.find(s => s.kind === 'package' && !s.block);
        files[f.id] = { path: f.path, from: body.length, to: body.length + f.body.length, package: line?.kind === 'package' ? line.name : 'main', uses: f.uses, chain: f.chain, end: f.end };
        body.push(...f.body);
    }
    return { kind: 'program', body, end: main.end, files };
};

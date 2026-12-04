// Which annotated programs of the tree Q3 (a) would refuse: an override whose
// `returns` or parameter types are not the overridden's.
import { readFileSync } from 'node:fs';
import { lex } from '/home/user/curly/compiler/src/lexer.ts';
import { parse } from '/home/user/curly/compiler/src/parser.ts';
import { compose } from '/home/user/curly/compiler/src/compose.ts';
const show = (t: any): string => t === undefined ? '-' : t.arg ? `${t.name}[${show(t.arg)}]` : t.name;
const sig = (s: any): string => {
    if (s.method.how === 'reader') return `reader returns ${show(s.method.field.var.type)}`;
    if (s.method.how === 'writer') return `writer(${show(s.method.field.var.type)})`;
    return `(${s.params.map((p: any) => show(p.my?.type ?? p.rest?.type) + (p.slurpy ? '@' : '')).join(', ')})${s.method.bare ? ' bare' : ''} returns ${show(s.returns)}`;
};
let files = 0, typedfiles = 0, overrides = 0;
for (const f of process.argv.slice(2)) {
    let prog: any;
    const text = readFileSync(f, 'utf8');
    try { prog = compose(parse(lex(text), f)); } catch { continue; }
    files++;
    const classes = new Map<string, any>();
    for (const s of prog.body) if (s.kind === 'class' && !s.role) classes.set(s.name, s);
    if (classes.size === 0) continue;
    typedfiles++;
    const pub = (c: any) => c.body.filter((s: any) => s.kind === 'sub' && ['method', 'reader', 'writer', 'classsub'].includes(s.method?.how));
    for (const c of classes.values()) {
        const seen = new Map<string, any[]>();
        for (const m of pub(c)) { if (!seen.has(m.name)) seen.set(m.name, []); seen.get(m.name)!.push(m); }
        for (const [name, ms] of seen) {
            // the class's own beats a role's
            const own = ms.find((m: any) => m.method.origin === undefined) ?? ms[0];
            const above: any[] = ms.filter((m: any) => m !== own);
            for (let p = c.isa && classes.get(c.isa.name); p; p = p.isa && classes.get(p.isa.name)) {
                const m = pub(p).filter((s: any) => s.name === name);
                if (m.length) { above.push(m.find((s: any) => s.method.origin === undefined) ?? m[0]); break; }
            }
            for (const a of above) {
                overrides++;
                const sa = sig(a), so = sig(own);
                if (sa !== so && /[A-Z]/.test(sa.replace(/reader|writer|returns|bare/g, ''))) console.log(`${f}: ${c.name}::${name} ${so}  OVER  ${a.method.cls}${a.method.origin ? '<' + a.method.origin + '>' : ''}::${name} ${sa}`);
            }
        }
    }
}
console.error(`${files} files parsed, ${typedfiles} with a class, ${overrides} overrides looked at`);

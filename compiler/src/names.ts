// The one table of names (D29): every word of the source that a pass acts
// on is here, with what the passes need to know of it, and no pass
// switches on a source string that isn't. It grows a row per feature. D21
// wants every name perl gives a meaning to in it, so that a program can't
// define a sub called `q`: that list is PERL_WORDS, below.

export type Name =
    // `use VERSION;` and `use PRAGMA ...;` (D16).
    | { kind: 'use' }
    // A builtin that is a statement: `say EXPR;`, with brackets round its
    // one argument or without (D21). `rt` is the runtime function the
    // generated C calls.
    | { kind: 'statement'; rt: string }
    // One of perl's named unary operators (D41): one argument, in brackets
    // or without, and without them it takes everything that binds tighter
    // than the row of perlop's table that is theirs.
    // `topic` (D330): with no argument it is of `$_`, as perl's is.
    | { kind: 'unary'; rt: string; bare?: string; effect?: true; volatile?: true; topic?: true; list?: string }
    // Step 22 (D207): `bare` is the runtime function for the operator with
    // no argument, which `rand` and `srand` may be written with where an
    // expression ends; `effect`: it may stand alone as a statement, perl
    // being silent of it there; `volatile`: perl does not fold it (D53).
    // `time` is a term: no argument, and an operator after it.
    | { kind: 'term'; rt: string }
    // A word that is a value (D47, D48). `c` is the C for it. `bare`: perl
    // takes what follows the word for its argument whenever it can, so
    // only what can't be one may follow it (`undef`, T105).
    | { kind: 'constant'; c: string; bare?: true }
    // The words of step 5's statements (D56). `unless` is an `if` whose
    // test is turned round, and takes no `elsif` or `else` (D54).
    | { kind: 'my' }
    | { kind: 'if'; unless?: true }
    | { kind: 'elsif' }
    | { kind: 'else' }
    // The words of step 6's (D62). `until` is a `while` whose test is
    // turned round; both are modifiers too. `for` is the C-style loop, and the
    // loop over a list, which is all `foreach` is here (step 9b).
    // `last` leaves its loop, and `next` goes on to its next time round.
    | { kind: 'while'; until?: true }
    | { kind: 'for'; each?: true }
    | { kind: 'jump'; leaves?: true }
    // The words of step 8's (D72): `sub NAME(...) { }`, `return`, and
    // `no`, which begins the one pragma that is turned off (D67).
    | { kind: 'sub' }
    | { kind: 'return' }
    | { kind: 'no' }
    // The builtins that name an array (D80): `push` and `unshift` take the
    // array and a list, with brackets or without; `pop` and `shift` the
    // array, in brackets unless it ends the expression (T152); `splice`
    // and `scalar` always have brackets.
    // And `resize`, `$#a = N;` (step 16d, D251), which no word spells: a
    // statement of its own, its one argument the new last index.
    | { kind: 'arrayop'; shape: 'push' | 'pop' | 'splice' | 'scalar' | 'resize'; rt: string }
    // The builtins that take a list and name no array (step 10a): `join`,
    // a separator and a list, and `reverse`, a list; with brackets or
    // without.
    | { kind: 'listop'; rt: string }
    // `map` and `grep` (step 10b): a block and a list, and no brackets of
    // their own (D85, D87).
    | { kind: 'binder' }
    // `sort` (step 10c): a list, or a block and a list.
    | { kind: 'sort' }
    // The builtins that name a hash (step 12a): `keys` and `values` take
    // the hash, `exists` and `delete` an element of one; with brackets or
    // without, and without them nothing that binds tighter than a named
    // unary operator may follow (T220, T225).
    | { kind: 'hashop'; shape: 'hash' | 'elem' }
    // A builtin whose arguments are in brackets, always (D41): `min` to
    // `min + rt.length - 1` of them, each count with a runtime function
    // of its own.
    // With `changes`, the count of arguments at which the first is a
    // variable the call changes, as a statement of its own: `substr` of
    // four (step 16d, D254), whose last runtime function makes the new
    // string.
    // `opens`: an `open` (step 21b), which may close what nothing holds
    // first, and so has the code say which of its slots are in use (T700).
    // `list` (steps 21c and 22d, of a `unary` too): the runtime function
    // that adds its values to a list, where a list is wanted of it
    // (`readdir`, `gmtime`, `localtime`). `test`: a file test (step 21c,
    // D400), a minus and a letter, which the lexer makes one word of.
    | { kind: 'function'; min: number; rt: readonly string[]; changes?: number; opens?: true; list?: string; test?: true }
    // Step 15 (D143, D145, 15b): `try BLOCK catch ($e) BLOCK`; `...`, a
    // statement alone that dies; and `STDERR`, the one file handle, after
    // `say` or `print`, whose `err` is the runtime function then.
    | { kind: 'try' }
    | { kind: 'catch' }
    | { kind: 'yada' }
    | { kind: 'handle'; say: string; print: string; printf: string }
    // Step 21a (D211, D214, D217, D218): `STDIN`, read by `<STDIN>` and
    // asked of by `eof(STDIN)`, and nowhere else; `eof`; `exit`, a
    // statement whose argument is a named unary operator's. STDOUT is a
    // `handle` beside STDERR.
    | { kind: 'stdin' }
    | { kind: 'eof'; rt: string }
    // Step 21b (D270 to D283): `open`, whose three arguments the parser
    // reads; `$!`, a value with no arguments.
    | { kind: 'open' }
    | { kind: 'errno'; rt: string }
    | { kind: 'exit'; rt: string }
    // `chomp` and `chop` (step 16c, D130): a statement on one scalar
    // variable, built as the variable assigned what `rt` makes of it.
    | { kind: 'changer'; rt: string }
    // `split` (step 20b): a pattern, then a string and a limit (D356, D357).
    | { kind: 'split' }
    // `__SUB__` (step 14): in a sub with no name, its own reference.
    | { kind: 'cursub' }
    // Step 17a (D19, D170 to D178): `class NAME { ... }`, and the words of
    // a class's block, `field`, `method` and `ADJUST`; `__CLASS__`, in a
    // method, an `ADJUST` or a field's default, the object's own class.
    | { kind: 'class' }
    | { kind: 'field' }
    | { kind: 'method' }
    | { kind: 'adjust' }
    | { kind: 'curclass' }
    // Step 17b (D332, D333): `role NAME { ... }`, which the roles perl has
    // and 5.42 does not (D181); `does`, its operator, is in PRECEDENCE.
    | { kind: 'role' };

export const NAMES: ReadonlyMap<string, Name> = new Map<string, Name>([
    ['use', { kind: 'use' }],
    ['say', { kind: 'statement', rt: 'rt_say_list' }],
    ['print', { kind: 'statement', rt: 'rt_print_list' }],
    // Step 16b (D128): `printf` is a statement as `print` is, and
    // `sprintf` a value as `join` is; the list's first value is the
    // format, which compiler/src/format.ts reads.
    ['printf', { kind: 'statement', rt: 'rt_printf' }],
    ['length', { kind: 'unary', rt: 'rt_length', topic: true }],
    ['uc', { kind: 'unary', rt: 'rt_uc', topic: true }],
    ['lc', { kind: 'unary', rt: 'rt_lc', topic: true }],
    ['ucfirst', { kind: 'unary', rt: 'rt_ucfirst', topic: true }],
    ['lcfirst', { kind: 'unary', rt: 'rt_lcfirst', topic: true }],
    // What `\Q` is in a string (step 16d, D256).
    ['quotemeta', { kind: 'unary', rt: 'rt_quotemeta', topic: true }],
    ['ord', { kind: 'unary', rt: 'rt_ord', topic: true }],
    ['chr', { kind: 'unary', rt: 'rt_chr', topic: true }],
    ['defined', { kind: 'unary', rt: 'rt_defined', topic: true }],
    // `ref` (step 13a; D112): ARRAY, HASH, or the empty string.
    ['ref', { kind: 'unary', rt: 'rt_ref', topic: true }],
    // Step 22a (D201 to D203): perl's named unary operators of numbers.
    ['int', { kind: 'unary', rt: 'rt_num_int', topic: true }],
    ['abs', { kind: 'unary', rt: 'rt_num_abs', topic: true }],
    ['sqrt', { kind: 'unary', rt: 'rt_num_sqrt', topic: true }],
    ['sin', { kind: 'unary', rt: 'rt_num_sin', topic: true }],
    ['cos', { kind: 'unary', rt: 'rt_num_cos', topic: true }],
    ['exp', { kind: 'unary', rt: 'rt_num_exp', topic: true }],
    ['log', { kind: 'unary', rt: 'rt_num_log', topic: true }],
    ['hex', { kind: 'unary', rt: 'rt_hex', topic: true }],
    ['oct', { kind: 'unary', rt: 'rt_oct', topic: true }],
    ['atan2', { kind: 'function', min: 2, rt: ['rt_atan2'] }],
    // Step 22c (D205 to D207).
    ['rand', { kind: 'unary', rt: 'rt_rand', bare: 'rt_rand0', effect: true, volatile: true }],
    ['srand', { kind: 'unary', rt: 'rt_srand', bare: 'rt_srand0', effect: true, volatile: true }],
    ['time', { kind: 'term', rt: 'rt_time' }],
    // Step 22d (D407 to D410). A date is its string where one value is
    // wanted and its nine numbers where a list is; with no argument, of
    // `time`. `sleep` may be a statement alone. `floor` and `ceil` are
    // what `use v5.42` brings in from `builtin`.
    ['gmtime', { kind: 'unary', rt: 'rt_gmtime', bare: 'rt_gmtime0', list: 'rt_list_add_gmtime', volatile: true }],
    ['localtime', { kind: 'unary', rt: 'rt_localtime', bare: 'rt_localtime0', list: 'rt_list_add_localtime', volatile: true }],
    ['sleep', { kind: 'unary', rt: 'rt_sleep', effect: true, volatile: true }],
    ['floor', { kind: 'unary', rt: 'rt_floor' }],
    ['ceil', { kind: 'unary', rt: 'rt_ceil' }],
    ['true', { kind: 'constant', c: 'rt_bool(1)' }],
    ['false', { kind: 'constant', c: 'rt_bool(0)' }],
    ['undef', { kind: 'constant', c: 'rt_undef()', bare: true }],
    // `__LINE__` and `__FILE__` (step 16d, D255): the parser makes each the
    // literal it is, the token's own line and the program's path.
    ['__LINE__', { kind: 'constant', c: '' }],
    ['__FILE__', { kind: 'constant', c: '' }],
    // `__PACKAGE__` (step 18a): the package or the class it stands in, a
    // string the parser knows.
    ['__PACKAGE__', { kind: 'constant', c: '' }],
    ['my', { kind: 'my' }],
    ['if', { kind: 'if' }],
    ['unless', { kind: 'if', unless: true }],
    ['elsif', { kind: 'elsif' }],
    ['else', { kind: 'else' }],
    ['while', { kind: 'while' }],
    ['until', { kind: 'while', until: true }],
    ['for', { kind: 'for' }],
    ['foreach', { kind: 'for', each: true }],
    ['last', { kind: 'jump', leaves: true }],
    ['next', { kind: 'jump' }],
    ['sub', { kind: 'sub' }],
    ['return', { kind: 'return' }],
    ['no', { kind: 'no' }],
    ['push', { kind: 'arrayop', shape: 'push', rt: 'rt_push' }],
    ['unshift', { kind: 'arrayop', shape: 'push', rt: 'rt_unshift' }],
    ['pop', { kind: 'arrayop', shape: 'pop', rt: 'rt_pop' }],
    ['shift', { kind: 'arrayop', shape: 'pop', rt: 'rt_shift' }],
    ['splice', { kind: 'arrayop', shape: 'splice', rt: 'rt_splice' }],
    ['scalar', { kind: 'arrayop', shape: 'scalar', rt: 'rt_count' }],
    ['$#=', { kind: 'arrayop', shape: 'resize', rt: 'rt_last_index_store' }],
    ['join', { kind: 'listop', rt: 'rt_join' }],
    ['sprintf', { kind: 'listop', rt: 'rt_sprintf' }],
    ['map', { kind: 'binder' }],
    ['grep', { kind: 'binder' }],
    ['sort', { kind: 'sort' }],
    ['reverse', { kind: 'listop', rt: 'rt_list_add_reversed' }],
    // `scalar reverse LIST` (step 16d, D258), which no one word spells: the
    // list joined, and its characters reversed.
    ['scalar reverse', { kind: 'listop', rt: 'rt_reverse_string' }],
    ['keys', { kind: 'hashop', shape: 'hash' }],
    ['values', { kind: 'hashop', shape: 'hash' }],
    ['exists', { kind: 'hashop', shape: 'elem' }],
    ['delete', { kind: 'hashop', shape: 'elem' }],
    ['substr', { kind: 'function', min: 2, rt: ['rt_substr2', 'rt_substr3', 'rt_substr4'], changes: 4 }],
    // Step 15: `die` and `warn` are list operators, with brackets or
    // without (D142, D146).
    ['die', { kind: 'listop', rt: 'rt_die' }],
    ['warn', { kind: 'listop', rt: 'rt_warn' }],
    ['try', { kind: 'try' }],
    ['catch', { kind: 'catch' }],
    ['...', { kind: 'yada' }],
    ['STDERR', { kind: 'handle', say: 'rt_say_err_list', print: 'rt_print_err_list', printf: 'rt_printf_err' }],
    ['STDOUT', { kind: 'handle', say: 'rt_say_list', print: 'rt_print_list', printf: 'rt_printf' }],
    ['STDIN', { kind: 'stdin' }],
    ['eof', { kind: 'eof', rt: 'rt_eof_stdin' }],
    // Step 21b. `open(TARGET, MODE, PATH)` is built as the builtin named
    // for its mode, of the target assigned its handle (`open handle`: a
    // new one, or the one the variable holds) and then of the path, the
    // order perl works them out in (T698, D287); no
    // program can write a name with a blank in it. `eof handle` is `eof`
    // of a handle that is not STDIN.
    ['open', { kind: 'open' }],
    ['open <', { kind: 'function', min: 2, rt: ['rt_open_read'], opens: true }],
    ['open >', { kind: 'function', min: 2, rt: ['rt_open_write'], opens: true }],
    ['open >>', { kind: 'function', min: 2, rt: ['rt_open_append'], opens: true }],
    ['open handle', { kind: 'function', min: 0, rt: ['rt_handle_new', 'rt_handle'] }],
    ['close', { kind: 'function', min: 1, rt: ['rt_close'] }],
    ['eof handle', { kind: 'function', min: 1, rt: ['rt_eof_fh'] }],
    // Step 21c (D399 to D405). A file test is one word, a minus and its
    // letter; the two that ask a file's size may close what nothing holds
    // first (D402), as an `open` may. `opendir(TARGET, PATH)` is built as
    // `open dir`, of the target assigned its handle and then of the path,
    // as `open` is.
    ['-e', { kind: 'function', min: 1, rt: ['rt_ft_e'], test: true }],
    ['-f', { kind: 'function', min: 1, rt: ['rt_ft_f'], test: true }],
    ['-d', { kind: 'function', min: 1, rt: ['rt_ft_d'], test: true }],
    ['-s', { kind: 'function', min: 1, rt: ['rt_ft_s'], test: true, opens: true }],
    ['-z', { kind: 'function', min: 1, rt: ['rt_ft_z'], test: true, opens: true }],
    ['-r', { kind: 'function', min: 1, rt: ['rt_ft_r'], test: true }],
    ['-w', { kind: 'function', min: 1, rt: ['rt_ft_w'], test: true }],
    ['-x', { kind: 'function', min: 1, rt: ['rt_ft_x'], test: true }],
    ['unlink', { kind: 'function', min: 1, rt: ['rt_unlink'] }],
    ['rename', { kind: 'function', min: 2, rt: ['rt_rename'] }],
    ['mkdir', { kind: 'function', min: 1, rt: ['rt_mkdir', 'rt_mkdir_mode'] }],
    ['rmdir', { kind: 'function', min: 1, rt: ['rt_rmdir'] }],
    ['opendir', { kind: 'open' }],
    ['open dir', { kind: 'function', min: 2, rt: ['rt_opendir'], opens: true }],
    ['readdir', { kind: 'function', min: 1, rt: ['rt_readdir'], list: 'rt_list_add_names' }],
    ['closedir', { kind: 'function', min: 1, rt: ['rt_closedir'] }],
    ['print handle', { kind: 'function', min: 1, rt: ['rt_handle_out'] }],
    ['$!', { kind: 'errno', rt: 'rt_errstr' }],
    ['exit', { kind: 'exit', rt: 'rt_exit' }],
    ['index', { kind: 'function', min: 2, rt: ['rt_index2', 'rt_index3'] }],
    ['rindex', { kind: 'function', min: 2, rt: ['rt_rindex2', 'rt_rindex3'] }],
    ['split', { kind: 'split' }],
    ['chomp', { kind: 'changer', rt: 'rt_chomp' }],
    ['chop', { kind: 'changer', rt: 'rt_chop' }],
    ['__SUB__', { kind: 'cursub' }],
    // Step 17a: `blessed` and `reftype`, which `use v5.42` brings in from
    // `builtin`, are named unary operators to perl as `ref` is (D176).
    ['blessed', { kind: 'unary', rt: 'rt_blessed' }],
    ['reftype', { kind: 'unary', rt: 'rt_reftype' }],
    // D324: `refaddr`, a named unary operator as perl has it.
    ['refaddr', { kind: 'unary', rt: 'rt_refaddr' }],
    ['class', { kind: 'class' }],
    ['field', { kind: 'field' }],
    ['method', { kind: 'method' }],
    ['ADJUST', { kind: 'adjust' }],
    ['__CLASS__', { kind: 'curclass' }],
    ['role', { kind: 'role' }],
]);

// Step 25a (D366): the types that are not a class's or a role's name. No
// class, role or package is called one (T946); a sub, a method or a key
// may be, and none is a reserved word.
export const TYPE_NAMES: ReadonlySet<string> = new Set(['Int', 'Num', 'Str', 'Bool', 'Any', 'Maybe', 'ArrayRef', 'HashRef', 'CodeRef']);

// Step 25a (D368): what each operator and builtin gives where one value
// is wanted, as a type, for types.ts; one with no row gives `Any`. A row
// is a type's name, or a rule of its operands' types: `arith`, an Int of
// Ints and Bools and a Num otherwise (D23, D35, D47); `same`, its first
// operand's; `either`, one operand or the other (`&&`, `||`); `orelse`,
// the left less undef, or the right (`//`, and `||`, which gives its
// left side only when it is true, and so never undef); `length`, an Int of what
// cannot be undef and a Maybe[Int] otherwise (T948). No row is a guess
// (T947, T953): each is read from the runtime, and t/9300 to t/9304 run
// every one over the edge values under CURLY_TYPE_CHECK_ALL, where a row
// that says more than the runtime does is the compiler's fault.
// `int`, `abs`, `/`, `**` and unary minus follow the value, and are Num.
export const RESULTS: ReadonlyMap<string, string> = new Map([
    ['infix +', 'arith'], ['infix -', 'arith'], ['infix *', 'arith'], ['prefix -', 'arith'],
    ['infix /', 'Num'], ['infix **', 'Num'], ['infix %', 'Int'],
    ['infix <<', 'Int'], ['infix >>', 'Int'], ['infix &', 'Int'], ['infix |', 'Int'], ['infix ^', 'Int'], ['prefix ~', 'Int'],
    ['infix .', 'Str'], ['infix x', 'Str'],
    ['infix <', 'Bool'], ['infix >', 'Bool'], ['infix <=', 'Bool'], ['infix >=', 'Bool'], ['infix ==', 'Bool'], ['infix !=', 'Bool'],
    ['infix lt', 'Bool'], ['infix gt', 'Bool'], ['infix le', 'Bool'], ['infix ge', 'Bool'], ['infix eq', 'Bool'], ['infix ne', 'Bool'],
    ['infix <=>', 'Int'], ['infix cmp', 'Int'],
    ['prefix !', 'Bool'], ['prefix not', 'Bool'], ['infix xor', 'Bool'], ['prefix +', 'same'],
    ['infix &&', 'either'], ['infix and', 'either'], ['infix ||', 'orelse'], ['infix or', 'orelse'], ['infix //', 'orelse'],
    ['length', 'length'], ['uc', 'Str'], ['lc', 'Str'], ['ucfirst', 'Str'], ['lcfirst', 'Str'], ['quotemeta', 'Str'], ['chr', 'Str'],
    ['ord', 'Int'], ['defined', 'Bool'], ['ref', 'Str'],
    ['int', 'Num'], ['abs', 'Num'], ['sqrt', 'Num'], ['sin', 'Num'], ['cos', 'Num'], ['exp', 'Num'], ['log', 'Num'], ['atan2', 'Num'], ['rand', 'Num'],
    ['hex', 'Int'], ['oct', 'Int'], ['time', 'Int'], ['index', 'Int'], ['rindex', 'Int'],
    ['floor', 'Num'], ['ceil', 'Num'], ['sleep', 'Int'],
    ['substr', 'Str'], ['substr changed', 'Str'], ['chomp', 'same'], ['chop', 'Str'],
    ['blessed', 'MaybeStr'], ['reftype', 'MaybeStr'], ['refaddr', 'MaybeInt'],
    ['open handle', 'Handle'], ['die', 'None'],
    ['join', 'Str'], ['sprintf', 'Str'], ['scalar reverse', 'Str'],
    ['array scalar', 'Int'], ['hash exists', 'Bool'], ['hash count', 'Int'],
]);

// perl's string bitwise operators (`use v5.42` brings the feature that
// makes them), cut by D204 (T46).
export const STRINGWISE: ReadonlySet<string> = new Set(['&.', '|.', '^.', '~.', '&.=', '|.=', '^.=']);

// Step 22 (D207): a builtin perl works out as the program runs, never as
// it compiles (D53); and one that may be a statement alone.
export const isVolatile = (word: string): boolean => {
    const name = NAMES.get(word);
    return name?.kind === 'term' || (name?.kind === 'unary' && name.volatile === true);
};
// What adds a builtin's values to a list, where a list is wanted of it
// (steps 21c and 22d): `readdir`, `gmtime`, `localtime`.
export const listFn = (word: string): string | undefined => {
    const name = NAMES.get(word);
    return name?.kind === 'unary' || name?.kind === 'function' ? name.list : undefined;
};
// A file test (step 21c, D400).
export const isFileTest = (word: string): boolean => {
    const name = NAMES.get(word);
    return name?.kind === 'function' && name.test === true;
};
export const isEffect = (word: string): boolean => {
    const name = NAMES.get(word);
    return name?.kind === 'unary' && name.effect === true;
};

// The words of perl that the language cut, and the decision that cut each
// (SURFACE.md's rows): where one stands where a value should, the refusal
// names the word and the decision, not only what was found (D322).
export const CUT_WORDS: ReadonlyMap<string, string> = new Map([
    ['bless', 'D19'], ['our', 'D19'], ['local', 'D17'], ['each', 'D101'],
    ['wantarray', 'D18'], ['eval', 'D20'],
    // Steps 21c and 22d: what of files and of time is not in the language.
    ['stat', 'D399'], ['lstat', 'D399'], ['chmod', 'D399'], ['chown', 'D399'], ['utime', 'D399'], ['chdir', 'D399'],
    ['link', 'D399'], ['symlink', 'D399'], ['readlink', 'D399'], ['glob', 'D399'],
    ['rewinddir', 'D399'], ['telldir', 'D399'], ['seekdir', 'D399'], ['times', 'D411'],
]);

// Every word perl 5.42 gives a meaning to: its own keyword table, whole
// (regen/keywords.pl of the 5.42.0 source, 266 words), whether the
// language has the word or not. A program may not name a sub for one
// (D21): perl would ignore the definition, or not compile the call (T28).
export const PERL_KEYWORDS: readonly string[] = [
    'ADJUST', 'AUTOLOAD', 'BEGIN', 'CHECK', 'DESTROY', 'END', 'INIT',
    'UNITCHECK', '__CLASS__', '__DATA__', '__END__', '__FILE__', '__LINE__',
    '__PACKAGE__', '__SUB__', 'abs', 'accept', 'alarm', 'all', 'and', 'any',
    'atan2', 'bind', 'binmode', 'bless', 'break', 'caller', 'catch', 'chdir',
    'chmod', 'chomp', 'chop', 'chown', 'chr', 'chroot', 'class', 'close',
    'closedir', 'cmp', 'connect', 'continue', 'cos', 'crypt', 'dbmclose',
    'dbmopen', 'default', 'defer', 'defined', 'delete', 'die', 'do', 'dump',
    'each', 'else', 'elsif', 'endgrent', 'endhostent', 'endnetent',
    'endprotoent', 'endpwent', 'endservent', 'eof', 'eq', 'eval', 'evalbytes',
    'exec', 'exists', 'exit', 'exp', 'fc', 'fcntl', 'field', 'fileno',
    'finally', 'flock', 'for', 'foreach', 'fork', 'format', 'formline', 'ge',
    'getc', 'getgrent', 'getgrgid', 'getgrnam', 'gethostbyaddr',
    'gethostbyname', 'gethostent', 'getlogin', 'getnetbyaddr', 'getnetbyname',
    'getnetent', 'getpeername', 'getpgrp', 'getppid', 'getpriority',
    'getprotobyname', 'getprotobynumber', 'getprotoent', 'getpwent',
    'getpwnam', 'getpwuid', 'getservbyname', 'getservbyport', 'getservent',
    'getsockname', 'getsockopt', 'given', 'glob', 'gmtime', 'goto', 'grep',
    'gt', 'hex', 'if', 'index', 'int', 'ioctl', 'isa', 'join', 'keys', 'kill',
    'last', 'lc', 'lcfirst', 'le', 'length', 'link', 'listen', 'local',
    'localtime', 'lock', 'log', 'lstat', 'lt', 'm', 'map', 'method', 'mkdir',
    'msgctl', 'msgget', 'msgrcv', 'msgsnd', 'my', 'ne', 'next', 'no', 'not',
    'oct', 'open', 'opendir', 'or', 'ord', 'our', 'pack', 'package', 'pipe',
    'pop', 'pos', 'print', 'printf', 'prototype', 'push', 'q', 'qq', 'qr',
    'quotemeta', 'qw', 'qx', 'rand', 'read', 'readdir', 'readline',
    'readlink', 'readpipe', 'recv', 'redo', 'ref', 'rename', 'require',
    'reset', 'return', 'reverse', 'rewinddir', 'rindex', 'rmdir', 's', 'say',
    'scalar', 'seek', 'seekdir', 'select', 'semctl', 'semget', 'semop',
    'send', 'setgrent', 'sethostent', 'setnetent', 'setpgrp', 'setpriority',
    'setprotoent', 'setpwent', 'setservent', 'setsockopt', 'shift', 'shmctl',
    'shmget', 'shmread', 'shmwrite', 'shutdown', 'sin', 'sleep', 'socket',
    'socketpair', 'sort', 'splice', 'split', 'sprintf', 'sqrt', 'srand',
    'stat', 'state', 'study', 'sub', 'substr', 'symlink', 'syscall',
    'sysopen', 'sysread', 'sysseek', 'system', 'syswrite', 'tell', 'telldir',
    'tie', 'tied', 'time', 'times', 'tr', 'truncate', 'try', 'uc', 'ucfirst',
    'umask', 'undef', 'unless', 'unlink', 'unpack', 'unshift', 'untie',
    'until', 'use', 'utime', 'values', 'vec', 'wait', 'waitpid', 'wantarray',
    'warn', 'when', 'while', 'write', 'x', 'xor', 'y',
];

// And the names that are not keywords and are not free either: the
// functions `use v5.42;` brings in from `builtin` (perl warns of a sub
// named for one, T28), with the rest of that module's; the subs perl
// calls by itself; and its file handles, which it would rather read after
// `say` than call.
export const PERL_OTHER: readonly string[] = [
    'true', 'false', 'inf', 'nan', 'weaken', 'unweaken', 'is_weak', 'blessed', 'refaddr', 'reftype', 'ceil', 'floor',
    'is_tainted', 'trim', 'stringify', 'created_as_string', 'created_as_number', 'indexed', 'is_bool', 'export_lexically',
    'load_module',
    'import', 'unimport', 'CLONE', 'CLONE_SKIP',
    // The roles perl's two words (D181, D333): its `sub does` is an
    // ambiguous call, resolved as CORE::does (T806).
    'role', 'does',
    'STDIN', 'STDOUT', 'STDERR', 'ARGV', 'ARGVOUT', 'DATA', 'ENV', 'INC',
];

export const PERL_WORDS: ReadonlySet<string> = new Set([...PERL_KEYWORDS, ...PERL_OTHER]);

// `v`, a digit, and digits or underscores: a version string to perl when
// it has not yet seen a sub of that name (T136).
export const isVersionString = (word: string): boolean => /^v[0-9][0-9_]*$/.test(word);

// The perl whose meaning the language keeps (D2, D16).
export const VERSION = 'v5.42';

// The pragmas, a closed list (D16): each with the arguments it must be
// written with, as strings. `rt` is what one does when the program starts,
// if anything; `utf8` is the lexer's business and nothing else's.
export type Pragma = { args: readonly string[]; rt?: string };
export const PRAGMAS: ReadonlyMap<string, Pragma> = new Map<string, Pragma>([
    ['utf8', { args: [] }],
    // Written `no warnings 'recursion';` (D67): it changes nothing here,
    // and under perl it silences the warning at 100 calls deep. The key is
    // the two words, since `use warnings` is no pragma of the language's.
    ['no warnings', { args: ['recursion'] }],
    // perl's standard streams as UTF-8 (D39).
    ['open', { args: [':std', ':encoding(UTF-8)'], rt: 'rt_use_open' }],
    // perl 5.42 compiles `class` only under it (step 17a): `use v5.42`
    // alone does not bring the feature in.
    ['experimental', { args: ['class'] }],
]);

// Step 17a. The names no method, reader, writer or `my method` may have
// (D19, D178): what `UNIVERSAL` gives every object and what perl calls by
// itself (T409, T416); the special blocks, which a method of their name is
// (T423); the thirteen functions `use v5.42` brings in, which perl will
// not install a method over (T423); and its file handles. Run under perl
// 5.42.0, 2026-11-27: of the 299 words of the table above as a method's
// name, these 25 and no others failed to be a method, declared and called
// with brackets and without (and the first list works, but means more).
// `does` is the roles perl's (D333, T806): a method of its name works
// there, and the language keeps the word for the operator.
export const METHOD_RESERVED: ReadonlySet<string> = new Set([
    'new', 'isa', 'does', 'can', 'DOES', 'VERSION', 'DESTROY', 'AUTOLOAD', 'import', 'unimport', 'CLONE', 'CLONE_SKIP', 'ADJUST',
    'BEGIN', 'CHECK', 'END', 'INIT', 'UNITCHECK',
    'true', 'false', 'weaken', 'unweaken', 'is_weak', 'blessed', 'refaddr', 'reftype', 'ceil', 'floor', 'is_tainted', 'trim', 'indexed',
    'STDIN', 'STDOUT', 'STDERR', 'ARGV', 'ARGVOUT', 'ENV', 'INC', 'DATA',
]);

// The packages perl holds by the end of a program's preamble, every pragma
// of D16's said (step 17a, T426): a class whose name begins with one of
// these is that package, or one inside it, to perl. Run under perl 5.42.0,
// 2026-11-27, walking %main:: after the preamble; those that begin with a
// capital, the rest being refused by the capital a class's name begins
// with.
// The files of perl's own that a program's preamble loads (step 18a, T868):
// `%INC` after every pragma D16 allows, a class, a `try`, a pattern with
// `\\p{}`, a failed `open`, `uc` and `fc`; run under perl 5.42.0 and under
// the roles perl, 2026-12-02. `-I` comes before perl's own directories, so
// a file of the program's at one of these paths is the one perl loads; on
// a file system that ignores case, `Open.pm` is `open.pm`.
export const PREAMBLE_FILES: readonly string[] = [
    'Carp.pm', 'Encode.pm', 'Encode/Alias.pm', 'Encode/Config.pm', 'Encode/Encoding.pm', 'Encode/MIME/Name.pm', 'Exporter.pm', 'Fcntl.pm',
    'PerlIO.pm', 'PerlIO/encoding.pm', 'Storable.pm', 'XSLoader.pm', 'bytes.pm', 'constant.pm', 'experimental.pm', 'feature.pm', 'open.pm',
    'overloading.pm', 'parent.pm', 'strict.pm', 'utf8.pm', 'version.pm', 'version/regex.pm', 'warnings.pm', 'warnings/register.pm',
    // And what the preamble looks for and does not find in perl's own
    // directories, so that `%INC` never shows it (T877): Encode::Config
    // tries Encode::ConfigLocal, and Storable Log::Agent. `Errno`,
    // `Config` and `File::Glob` are looked for by constructs the language
    // refuses today, and are here against the day it takes one.
    'Encode/ConfigLocal.pm', 'Log/Agent.pm', 'Errno.pm', 'Config.pm', 'File/Glob.pm',
];

export const HELD_PACKAGES: ReadonlySet<string> = new Set([
    'CORE', 'Carp', 'DB', 'DynaLoader', 'Encode', 'Exporter', 'ExtUtils', 'Fcntl', 'IO', 'Internals', 'Log', 'PerlIO',
    'Regexp', 'Storable', 'Tie', 'UNIVERSAL', 'XSLoader', 'SUPER',
]);

// The three classes the runtime holds (D182), which no program may name
// until the metaobject protocol shows them (D177).
export const CORE_CLASSES: ReadonlySet<string> = new Set(['Object', 'Role', 'Class']);

// The representations an instance may have (step 17c; D339), each named
// as `reftype` names it.
export const REPRESENTATIONS: ReadonlyMap<string, number> = new Map([['SCALAR', 1], ['ARRAY', 2], ['HASH', 3], ['CODE', 4]]);

// What perl 5.42's sv_reftype can give, and Regexp, the class of qr//:
// perl's `isa` is true of such a name for any object whose referent has that
// reftype, whatever its class (`$o isa OBJECT` of every 17a object), so no
// class or role is named one (D341, T838).
export const REFTYPE_NAMES: ReadonlySet<string> = new Set([
    'SCALAR', 'REF', 'ARRAY', 'HASH', 'CODE', 'GLOB', 'LVALUE', 'FORMAT', 'IO', 'VSTRING',
    'REGEXP', 'INVLIST', 'OBJECT', 'UNKNOWN', 'Regexp',
]);

// The largest Unicode scalar value, and the surrogates, which aren't any
// (D42).
export const isScalarValue = (n: number): boolean => n >= 0 && n <= 0x10FFFF && !(n >= 0xD800 && n <= 0xDFFF);
// The 66 noncharacters: perl warns when one is printed (T88).
export const isNoncharacter = (n: number): boolean => (n >= 0xFDD0 && n <= 0xFDEF) || (n & 0xFFFE) === 0xFFFE;

// The largest Int (D23): 2^63 - 1. A literal can't be negative: a minus
// before one is an operator, so the smallest Int, -2^63, has no literal.
export const INT_MAX = 9223372036854775807n;

// The largest hex, binary or octal literal (D38): perl warns that a
// larger one is not portable.
export const BASED_MAX = 0xFFFFFFFFn;

// The longest decimal literal perl compiles, in characters, underscores
// aside: one more is `Number too long` (T91).
export const DECIMAL_MAX_LENGTH = 250;

// Operators: perlop's table, "Operator Precedence and Associativity", as
// perl 5.42's own perlop.pod has it, highest precedence first, every row
// of it though few are in the language yet. An operator with `in` is in;
// `rt` is the runtime function the generated C calls for it, and an
// operator that is in and has none does nothing (unary plus). The lexer
// takes the longest symbol here that matches, so `--` is never two minus
// signs and `**` never two stars, as perl has it (T27); the parser reads
// its precedence from a row's place in the list.
export type Assoc = 'left' | 'right' | 'nonassoc' | 'chained' | 'chain/na';
// `list`: in list context, with its left operand in brackets, the
// operator works on a list (`x`). `sign`: a prefix operator perl warns
// about after a named unary operator (T94). `when`: the operator works its
// right operand out only when this runtime test says so of its left, and
// its value is one operand or the other (D49). `logic`: it takes an undef,
// and may follow a bare `undef` (D48). `bang`: perl warns of a precedence
// problem when the operator, unbracketed, is the left operand of a
// comparison (T115). `assign`: the operator puts a value in the variable
// on its left: what `rt` gives of the variable and the right side, or the
// right side itself if there is no `rt`, and with `when` only when the
// test says so of the variable (D56). `concat`: perl joins a row of these
// as one operation (D57). `tests`: a prefix operator that tests its
// operand for truth, and hands a test on to it (D53).
export type Op = { op: string; in?: true; rt?: string; range?: true; list?: true; sign?: true; when?: string; logic?: true; bang?: true; assign?: true; concat?: true; tests?: true };
export type Level = {
    assoc: Assoc;
    prefix?: readonly Op[];     // before its operand
    infix?: readonly Op[];      // between two
    other?: readonly string[];  // neither: `++`, `?:`
    what?: string;              // perlop's words, for a row that isn't a list of symbols
};

const ops = (...names: string[]): Op[] => names.map(op => ({ op }));
const live = (op: string, rt: string): Op => ({ op, in: true, rt });
const lazy = (op: string, when: string): Op => ({ op, in: true, when, logic: true });
const put = (op: string, rt: string): Op => ({ op, in: true, rt, assign: true });
const NAMED_UNARY = 'named unary operators';

export const PRECEDENCE: readonly Level[] = [
    { assoc: 'left', what: 'terms and list operators (leftward)' },
    { assoc: 'left', infix: ops('->') },
    { assoc: 'nonassoc', other: ['++', '--'] },
    { assoc: 'right', infix: [{ op: '**', in: true, rt: 'rt_pow' }] },
    { assoc: 'right', prefix: [{ op: '!', in: true, rt: 'rt_not', bang: true, tests: true }, live('~', 'rt_bit_not'), ...ops('~.', '\\'), { op: '+', in: true, sign: true }, { op: '-', in: true, rt: 'rt_neg', sign: true }] },
    // A pattern match (step 19): the right side is a pattern and nothing
    // else, which the parser reads.
    { assoc: 'left', infix: [{ op: '=~', in: true }, { op: '!~', in: true }] },
    { assoc: 'left', infix: [{ op: '*', in: true, rt: 'rt_mul' }, { op: '/', in: true, rt: 'rt_div' }, { op: '%', in: true, rt: 'rt_mod' }, { op: 'x', in: true, rt: 'rt_repeat', list: true }] },
    { assoc: 'left', infix: [{ op: '+', in: true, rt: 'rt_add' }, { op: '-', in: true, rt: 'rt_sub' }, { op: '.', in: true, rt: 'rt_concat', concat: true }] },
    // Step 22b (D204): the bit operators, numeric under `use v5.42`.
    { assoc: 'left', infix: [live('<<', 'rt_shl'), live('>>', 'rt_shr')] },
    { assoc: 'nonassoc', what: NAMED_UNARY },
    // `EXPR isa NAME` (step 17a), NAME a class of the program's; `EXPR does
    // NAME` (step 17b, D333), NAME a role of the program's, in the same
    // row, as the roles perl has it (T810).
    { assoc: 'nonassoc', infix: [{ op: 'isa', in: true }, { op: 'does', in: true }] },
    { assoc: 'chained', infix: [live('<', 'rt_num_lt'), live('>', 'rt_num_gt'), live('<=', 'rt_num_le'), live('>=', 'rt_num_ge'),
        live('lt', 'rt_str_lt'), live('gt', 'rt_str_gt'), live('le', 'rt_str_le'), live('ge', 'rt_str_ge')] },
    { assoc: 'chain/na', infix: [live('==', 'rt_num_eq'), live('!=', 'rt_num_ne'), live('eq', 'rt_str_eq'), live('ne', 'rt_str_ne'),
        live('<=>', 'rt_num_cmp'), live('cmp', 'rt_str_cmp'), ...ops('~~')] },
    { assoc: 'left', infix: [live('&', 'rt_bit_and'), ...ops('&.')] },
    { assoc: 'left', infix: [live('|', 'rt_bit_or'), ...ops('|.'), live('^', 'rt_bit_xor'), ...ops('^.')] },
    { assoc: 'left', infix: [lazy('&&', 'rt_is_true')] },
    { assoc: 'left', infix: [lazy('||', 'rt_is_false'), ...ops('^^'), lazy('//', 'rt_is_undef')] },
    // A range, in a list (D80): whole numbers from one end to the other.
    { assoc: 'nonassoc', infix: [{ op: '..', in: true, range: true }, ...ops('...')] },
    { assoc: 'right', other: ['?', ':'] },
    // "= += -= *= etc.": the list is perlop's, under Assignment Operators.
    // An undef on the left of `+=`, `-=` and `.=` is 0 or the empty
    // string, as perl has it, and those three have functions of their own.
    { assoc: 'right', infix: [{ op: '=', in: true, assign: true }, put('**=', 'rt_pow'), put('+=', 'rt_add_to'), put('*=', 'rt_mul'),
        put('-=', 'rt_sub_from'), put('/=', 'rt_div'), { ...put('.=', 'rt_concat_to'), concat: true }, put('%=', 'rt_mod'), put('x=', 'rt_repeat'),
        { op: '&&=', in: true, assign: true, when: 'rt_is_true' }, { op: '||=', in: true, assign: true, when: 'rt_is_false' },
        { op: '//=', in: true, assign: true, when: 'rt_is_undef' },
        put('&=', 'rt_bit_and'), put('<<=', 'rt_shl'), put('|=', 'rt_bit_or_to'), put('>>=', 'rt_shr'), put('^=', 'rt_bit_xor_to'),
        ...ops('&.=', '|.=', '^.=', '^^=')], what: 'and goto last next redo dump' },
    { assoc: 'left', infix: ops(',', '=>') },
    { assoc: 'nonassoc', what: 'list operators (rightward)' },
    { assoc: 'right', prefix: [{ ...live('not', 'rt_not'), tests: true }] },
    { assoc: 'left', infix: [lazy('and', 'rt_is_true')] },
    { assoc: 'left', infix: [lazy('or', 'rt_is_false'), { op: 'xor', in: true, rt: 'rt_xor', logic: true }] },
];

// Every operator's spelling, the words among them too.
export const OPERATORS: ReadonlySet<string> = new Set(
    PRECEDENCE.flatMap(l => [...(l.prefix ?? []), ...(l.infix ?? [])].map(o => o.op).concat(l.other ?? [])));

// An operator in the language at this place, and its row; or undefined.
export type Found = { row: number; assoc: Assoc } & Omit<Op, 'op' | 'in'>;
const find = (place: 'prefix' | 'infix') => (op: string): Found | undefined => {
    for (const [row, level] of PRECEDENCE.entries()) {
        const found = level[place]?.find(o => o.op === op && o.in);
        if (found) return { ...found, row, assoc: level.assoc };
    }
    return undefined;
};
export const prefixOp = find('prefix');
export const infixOp = find('infix');

// `++` and `--`, which stand before a variable or after it (D52). `rt`
// gives what the variable holds afterwards, and `before` what `$x++` is
// worth when that isn't simply what `$x` held (an undef is 0, T43).
export type StepOp = { rt: string; before?: string };
const STEPS: ReadonlyMap<string, StepOp> = new Map([['++', { rt: 'rt_inc', before: 'rt_before_inc' }], ['--', { rt: 'rt_dec' }]]);
export const stepOp = (op: string): StepOp | undefined => STEPS.get(op);

// The names a variable may not have (D55): perl's `sort` owns `$a` and
// `$b`, and `$_` is its own thing.
// A label: capitals, digits and `_`, a capital first (D61).
export const isLabel = (word: string): boolean => /^[A-Z][A-Z0-9_]*$/.test(word);

// The longest name perl takes: one more is `Identifier too long` (T126).
export const NAME_MAX_LENGTH = 251;

export const RESERVED: ReadonlySet<string> = new Set(['a', 'b', '_']);

// The row of the named unary operators: `length`, written without
// brackets, takes for its argument everything in the rows above this one.
export const NAMED_UNARY_ROW = PRECEDENCE.findIndex(l => l.what === NAMED_UNARY);

// The row of `? :`, which is neither before nor between; of the comma,
// which a list of arguments is made of; and of `and`, the tightest of the
// word operators that stand between two operands.
export const TERNARY_ROW = PRECEDENCE.findIndex(l => l.other?.includes('?'));
export const COMMA_ROW = PRECEDENCE.findIndex(l => l.infix?.some(o => o.op === ','));
export const AND_ROW = PRECEDENCE.findIndex(l => l.infix?.some(o => o.op === 'and'));

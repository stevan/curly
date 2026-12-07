// Shared between the runtime and generated code. Every name is prefixed
// rt_/RT_: macOS's <stdlib.h> pulls in <sys/wait.h>, which has a P_PID,
// and its <sys/types.h> defines major() and minor() as macros.
#ifndef RT_H
#define RT_H
#include <stddef.h>
#include <stdint.h>
#include <setjmp.h>

// On a local the generated C declares and a program may never read: a
// variable that is only ever set, the value of `$x++;`.
#define RT_UNUSED __attribute__((unused))

// A value is two words, a tag and a payload (D25), so that a 64-bit
// integer fits whole; both C compilers pass the pair in registers. The
// union gains a member per kind of value. No tag is 0: memory that was
// never made a value then faults at the first operator that checks it.
// A reference (step 13a; D112) is a value of its own: AREF to an array,
// HREF to a hash, its payload the container's block, `as.a`, the very
// block an array's or a hash's variable holds.
// A scalar whose reference is taken lives in a cell (step 13c): an array's
// block holding one value, which the variable's slot holds as a CELL, and
// SREF is a reference to it, its payload the same block.
// A sub's reference (step 14; D161) is CODE, its payload a block of the
// collector's as an array's is: its first item the sub's C function, FN,
// which no program sees, and then what the sub captured, each a cell or a
// container, in the order the compiler numbered them.
enum { RT_TAG_INT = 1, RT_TAG_NUM = 2, RT_TAG_STR = 3, RT_TAG_UNDEF = 4, RT_TAG_BOOL = 5, RT_TAG_ARRAY = 6, RT_TAG_ABSENT = 7, RT_TAG_HASH = 8,
       RT_TAG_AREF = 9, RT_TAG_HREF = 10, RT_TAG_CELL = 11, RT_TAG_SREF = 12, RT_TAG_CODE = 13, RT_TAG_FN = 14, RT_TAG_OBJ = 15,
       // A file handle (step 21b; D271): a reference, to perl a glob's.
       RT_TAG_GLOB = 16 };
// An object (step 17a; D176, runtime/obj.c) is OBJ, its payload an
// instance, a block of the collector's: its class, then its fields. It is
// a reference by D112, true, `==` by identity, and a fault as a number or
// a string.

// Whether a tag is one of the references, each true, defined, `==` by
// identity, and a fault as a number or a string (D112).
static inline int rt_ref_tag(uint64_t tag) {
    return tag == RT_TAG_AREF || tag == RT_TAG_HREF || tag == RT_TAG_SREF || tag == RT_TAG_CODE || tag == RT_TAG_OBJ || tag == RT_TAG_GLOB;
}

// An array (D80): a row of values that grows and shrinks in place, the
// collector's as a heap string is, with storage of its own. It is what an
// array variable's slot holds, and what a list is while a statement builds
// and uses it: a list is an array with no name, in a temporary. An array
// holds no array, but it may hold a reference to one (step 13a). `dead`
// says it was collected, and nothing may read it.
typedef struct rt_array {
    uint64_t count;
    uint64_t room;          // how many values `items` has space for
    struct rt_value_ *items;
    uint64_t dead;
    uint64_t frozen;        // how many `foreach` loops are over it (D80)
    // A hash is this block too (step 12, runtime/hash.c): `items` holds a
    // key and its value by turns, and `index` finds a key's pair.
    uint32_t *index;
    uint64_t slots;
    uint64_t gone;          // how many of its pairs are holes, deleted
    // How many unused values come before `items` in its allocation, left
    // by `shift` and kept for `unshift`, as perl's AvALLOC is to AvARRAY
    // (D327): the allocation is `items - front`, and `room` counts from
    // `items`. Always 0 for a hash.
    uint64_t front;
    // The class of an instance with a representation (step 17c; D339): an
    // array, a hash, a scalar's cell or a sub's block whose class is the
    // block's own, not a reference's, so that every reference to it is the
    // instance (T829). NULL for every other block. It is set once, as `new`
    // makes the block, and nothing copies it: a copy is a new block.
    struct rt_array *blessed;
    // What its elements may be (step 25b; D374, D378): the stamp of a
    // container declared with a type, a bit for each tag an element may
    // have, undef's among them always (D375), and for a class's or a
    // role's name the class's or the role's block, asked as `isa` and
    // `does` ask (`holds_how` 1 and 2; and 4 says the block is a hash,
    // for a fault's words). All zero for a container with no type, which
    // is every one a program with no annotation has. Put on as the block
    // is made and never changed (T959); a copy is a new block with none.
    uint32_t holds;
    uint32_t holds_how;
    struct rt_array *holds_of;
} rt_array;

// A Str (D24): Unicode characters, held as UTF-8, and never changed once
// made. `len` is its bytes and `chars` its characters, which are the same
// number when every character is ASCII. The byte after the last is a NUL,
// which is not part of the string; a string may hold NULs of its own.
//
// `where` says whose its memory is (D26, D66). A constant is a literal of
// the program or the runtime's own, and is 0 so that a constant written
// as its three first members is one. A heap string was made as the
// program ran, and is the collector's. A scratch string is a number as a
// string, on the C stack for as long as one operation runs, and never
// what a runtime function returns. A dead one was a heap string, and was
// collected: nothing may read it. A slice is a result of `.=`, whose bytes
// are in a buffer that later appends to it may extend (D326), and are not
// followed by a NUL.
enum { RT_STR_CONSTANT = 0, RT_STR_HEAP = 1, RT_STR_SCRATCH = 2, RT_STR_DEAD = 3, RT_STR_SLICE = 4 };

typedef struct rt_str {
    uint64_t len;
    uint64_t chars;
    const char *bytes;
    uint64_t where;
} rt_str;

typedef struct rt_value_ {
    uint64_t tag;
    union { int64_t i; double n; uint64_t bits; const rt_str *s; rt_array *a; } as;
} rt_value;

// What a sub that returns nothing gives a list: no value at all (D79).
// It is never an operand: a list leaves it out as it is built.
static inline rt_value rt_absent(void) {
    rt_value v;
    v.tag = RT_TAG_ABSENT;
    v.as.i = 0;
    return v;
}

static inline rt_value rt_int(int64_t n) {
    rt_value v;
    v.tag = RT_TAG_INT;
    v.as.i = n;
    return v;
}

// A Num (D23): a double, and always a finite one (D37); the operators see
// to that, and a literal that isn't was refused. The compiler hands a
// literal over as its bits.
static inline rt_value rt_num(double x) {
    rt_value v;
    v.tag = RT_TAG_NUM;
    v.as.n = x;
    return v;
}

static inline rt_value rt_num_bits(uint64_t bits) {
    rt_value v;
    v.tag = RT_TAG_NUM;
    v.as.bits = bits;
    return v;
}

// A string literal is a constant in the generated C, and this is its
// value.
static inline rt_value rt_string(const rt_str *s) {
    rt_value v;
    v.tag = RT_TAG_STR;
    v.as.s = s;
    return v;
}

// undef (D48): the one value that is no value. Its payload is nothing.
static inline rt_value rt_undef(void) {
    rt_value v;
    v.tag = RT_TAG_UNDEF;
    v.as.i = 0;
    return v;
}

// A boolean (D47): `true` or `false`, and what a comparison gives. The
// payload is 1 or 0.
static inline rt_value rt_bool(int truth) {
    rt_value v;
    v.tag = RT_TAG_BOOL;
    v.as.i = truth != 0;
    return v;
}

// A frame (D66): every variable and temporary of one function, as slots
// the collector can see. A slot whose tag is 0 holds no value yet. The
// frames are a list from the context, the newest first; the generated C
// opens one as a function begins and closes it as it returns, and a
// runtime function that makes more than one value opens one too.
// While a frame of the generated code's is in a call of a sub, or in an
// `open` (step 21b, T700), it says which of its slots are in use: those
// before `live`, the variables in scope, and those from `base`, its first
// temporary, to `top`, the temporaries made so far. A collection empties
// the others first, so that a handle left in one by a statement or a
// block that has ended is closed, as perl closes it then. `top` is 0
// otherwise: every slot is kept.
typedef struct rt_frame {
    struct rt_frame *prev;
    uint64_t count;
    rt_value *slots;
    uint64_t live, base, top;
} rt_frame;

// A sort that is under way (sort.c).
typedef struct rt_sort rt_sort;

// The context (D28): everything the runtime knows that isn't a value,
// passed first to every runtime function and every compiled sub, so that
// nothing is global and a second context can one day run beside this one.
typedef struct rt_ctx {
    const char *file;       // the program's path, as the compiler was given it
    int64_t line;           // the line of the statement that is running, and above its 32 bits the file's number (step 18a)
    // Step 18a (D344). `files`: each file's path as perl spells it, by its
    // number, for a program of more than one. `uses`: while a module's
    // statements run, the `use` lines on the way to it from the main file,
    // outermost first, which a `die` out of them names (T855).
    const char *const *paths;
    const int64_t *uses;
    int64_t use_count;
    int out_utf8;           // `use open ':std', ':encoding(UTF-8)';` was said (D39)
    rt_frame *frames;       // the roots: the newest frame, and through it the rest
    rt_value *shared;       // the file's variables, which a sub reaches through here
    uint64_t deep;          // what the open frames count for, against the limit on recursion
    struct rt_sort *sorts;  // the sorts that are under way, the newest first
    // Step 15 (unwind.c): the `try`s that are open, the newest first; every
    // freeze held, in the order made; and what a `die` threw, on its way
    // to a `catch`.
    struct rt_try *tries;
    rt_array **frozen;
    uint64_t frozen_count, frozen_room;
    rt_value thrown;
    // A string read as a number, or a `**`, underflowed: perl's errno is
    // ERANGE from then on, and an uncaught `die` exits with it (T319, D151).
    uint64_t underflowed;
    // The bytes at the end of the message a `die` or `warn` just made that are
    // ` at FILE line N.`, when FILE holds a byte past ASCII: they are written
    // as they are, as perl writes them (D322), and the check of D39 is on
    // the program's own text before them.
    uint64_t path_tail;
    // Which collection this is: one more at the start of every
    // `rt_collect`, the only place a string is freed and its memory may be
    // handed out again (D322).
    uint64_t generation;
    // Where the last string past ASCII was indexed by character (D322,
    // review R6): its bytes, its length and the generation it was read in,
    // which say which string it is, and then character `cursor_k` begins at
    // byte `cursor_at`. It holds no reference and is no root: a string is
    // freed only in a collection, which moves the generation, and a string
    // never changes (D24), so while all three match it is the same string
    // (two strings of one buffer with one length have the same bytes, D326).
    // When they don't, it is not used.
    const char *cursor_bytes;
    uint64_t cursor_len;
    uint64_t cursor_generation;
    uint64_t cursor_k;
    uint64_t cursor_at;
    struct rt_block *heap;  // every string made and not yet collected
    struct rt_block *dead;  // under poison, the collected: kept, never handed out again
    uint64_t held;          // the bytes of both, headers and all: what the cap is on
    uint64_t since;         // bytes allocated since the last collection
    uint64_t threshold;     // and how many of them bring the next
    // Counted for the runtime's own tests, and used by nothing else.
    uint64_t allocations;   // strings made, ever
    uint64_t collections;   // collections run
    uint64_t objects;       // strings on the heap now
    // The knobs (D63), read from the environment as the program starts.
    // 0 is off.
    uint64_t stress;        // CURLY_GC_STRESS: a collection at every nth allocation
    uint64_t poison;        // CURLY_GC_POISON: a collected string's memory is kept
    uint64_t cap;           // CURLY_HEAP_CAP: `out of memory` when more would be held
    // A fourth, for the tests alone (D240): the matcher without what it
    // remembers, its runs and its skips, to hold the matcher with them to.
    uint64_t re_plain;      // CURLY_RE_PLAIN
    // Step 25a (D368): every typed place tested as the program runs, the
    // ones the checker proved too, whose failing is then the compiler's.
    uint64_t type_all;      // CURLY_TYPE_CHECK_ALL
    // What the collector has reached and not yet walked (step 13a): a
    // container holds references to others, a chain of them may be as
    // long as memory allows, and C's stack is not used for it. Kept
    // between collections, and not counted against the cap.
    struct rt_array **marks;
    uint64_t marking;       // how many are on it
    uint64_t mark_room;     // and how many it has room for
    // The core of the object system (step 17a; D182): `Object`, `Role`
    // and `Class`, made as the program starts, roots of the collector's.
    rt_value core[3];
    // Step 22 (num.c): perl's drand48, its 48 bits and whether a seed was
    // given (D205); and CURLY_TIME, the virtual clock, 0 for the machine's
    // (D206).
    uint64_t rand_state;
    uint64_t rand_seeded;
    uint64_t clock;
    // Step 21 (io.c): the program's arguments, and the bytes of the last
    // line read from stdin, kept here so that a fault leaves none to free.
    int argc;
    char **argv;
    char *read_buf;
    size_t read_room;
    uint64_t stdin_lines;   // how many lines have been read: perl's `$.` for STDIN, which a `die` names
    // Step 21b (file.c). The files the program's handles are for, each
    // closed when its handle is collected; perl's errno, which an uncaught
    // `die` exits with (D272), and whether the last `open` failed, which
    // is when `$!` may be read (D273); the handle read last, which a
    // message names (D279): 0 none, 1 stdin, 2 the file `last_file`, 3 a
    // file that had given a line and whose handle was collected since
    // (perl may have freed it, and may not).
    struct rt_file *files;
    // Step 21d (D413): the files a handle for writing was open on when a
    // collection, and not `close`, closed it. perl may hold the handle
    // still, and what was printed with it.
    struct rt_file *dropped;
    int perl_errno;
    int open_failed;
    int stdin_ended;        // the end of stdin was met: no read looks again
    int last_read;
    rt_array *last_file;
} rt_ctx;
enum { RT_CORE_OBJECT = 0, RT_CORE_ROLE = 1, RT_CORE_CLASS = 2 };

// Run a compiled program: make its context, call its body, return the
// status main should. The generated C's main is this and nothing else.
int rt_run(void (*body)(rt_ctx *cx), const char *file);
int rt_run_args(void (*body)(rt_ctx *cx), const char *file, int argc, char **argv);

// Open a frame of `count` slots, all holding no value, and close it: the
// newest must be the one closed.
void rt_enter(rt_ctx *cx, rt_frame *frame, rt_value *slots, uint64_t count);
void rt_leave(rt_ctx *cx, rt_frame *frame);

// A collection, now (D26): every heap string that no slot of any frame
// holds is freed. The runtime runs one by itself inside an allocation,
// when the knobs or the bytes allocated say so; this is for its tests.
void rt_collect(rt_ctx *cx);

// Files and handles (step 21b; D270 to D283; file.c).
// `rt_handle`: what `open` puts in its variable, a new handle for an
// undef and a handle itself; `rt_handle_new` for a `my`. The three
// `open`s: 1, or undef when the system refuses, the path first, as it is
// worked out first. `rt_close`: 1. A line, every line, and `eof`, of a
// handle. `rt_handle_out`: the handle `print` is given, looked at before
// its list is worked out (T683), the list's first item; and the three
// ways to write the rest of the list to it.
// `rt_errstr`: `$!`. `rt_file_count`: how many files are open, for the
// runtime's own tests.
rt_value rt_handle_new(rt_ctx *cx);
rt_value rt_handle(rt_ctx *cx, rt_value v);
rt_value rt_open_read(rt_ctx *cx, rt_value handle, rt_value path);
rt_value rt_open_write(rt_ctx *cx, rt_value handle, rt_value path);
rt_value rt_open_append(rt_ctx *cx, rt_value handle, rt_value path);
rt_value rt_close(rt_ctx *cx, rt_value handle);
rt_value rt_readline_fh(rt_ctx *cx, rt_value handle);
void rt_list_add_lines_fh(rt_ctx *cx, rt_value list, rt_value handle);
rt_value rt_eof_fh(rt_ctx *cx, rt_value handle);
// Step 21c (D399 to D405): the file tests, each 1, the empty string, or
// undef with perl's errno set; `unlink`, `rename`, `mkdir` and `rmdir`, 1
// or 0; a handle's directory, `readdir`'s next name or every name left.
rt_value rt_ft_e(rt_ctx *cx, rt_value path);
rt_value rt_ft_f(rt_ctx *cx, rt_value path);
rt_value rt_ft_d(rt_ctx *cx, rt_value path);
rt_value rt_ft_s(rt_ctx *cx, rt_value path);
rt_value rt_ft_z(rt_ctx *cx, rt_value path);
rt_value rt_ft_r(rt_ctx *cx, rt_value path);
rt_value rt_ft_w(rt_ctx *cx, rt_value path);
rt_value rt_ft_x(rt_ctx *cx, rt_value path);
rt_value rt_unlink(rt_ctx *cx, rt_value path);
rt_value rt_rename(rt_ctx *cx, rt_value from, rt_value to);
rt_value rt_mkdir(rt_ctx *cx, rt_value path);
rt_value rt_mkdir_mode(rt_ctx *cx, rt_value path, rt_value mode);
rt_value rt_rmdir(rt_ctx *cx, rt_value path);
rt_value rt_opendir(rt_ctx *cx, rt_value handle, rt_value path);
rt_value rt_readdir(rt_ctx *cx, rt_value handle);
void rt_list_add_names(rt_ctx *cx, rt_value list, rt_value handle);
rt_value rt_closedir(rt_ctx *cx, rt_value handle);
rt_value rt_handle_out(rt_ctx *cx, rt_value handle);
void rt_say_fh_list(rt_ctx *cx, rt_value list);
void rt_print_fh_list(rt_ctx *cx, rt_value list);
void rt_printf_fh(rt_ctx *cx, rt_value list);
rt_value rt_errstr(rt_ctx *cx);
uint64_t rt_file_count(rt_ctx *cx);

// `use open ':std', ':encoding(UTF-8)';` (D39): from here a character
// past ASCII may be printed.
void rt_use_open(rt_ctx *cx);
// Step 18a: the program's files; the `use` lines a module's statements run
// under, none for the main file's; and the file and line a statement is at.
void rt_files(rt_ctx *cx, const char *const *files);
void rt_uses(rt_ctx *cx, const int64_t *uses, int64_t count);
#define RT_LINE_OF(at) ((int64_t)((uint64_t)(at) & 0xffffffffu))
#define RT_FILE_OF(cx, at) ((cx)->paths != NULL ? (cx)->paths[(uint64_t)(at) >> 32] : (cx)->file)
#define RT_LINE(cx) RT_LINE_OF((cx)->line)
#define RT_FILE(cx) RT_FILE_OF(cx, (cx)->line)

// `say`: the value as a string, and a newline; `print`: without one. The
// bytes are UTF-8. Faults: a character past ASCII without `use open`
// (perl would print another byte, or warn), and a noncharacter (D42).
void rt_say(rt_ctx *cx, rt_value v);
void rt_print(rt_ctx *cx, rt_value v);

// Arithmetic (D23, D35). Each is done on whole numbers when both operands
// are integral (an Int, or a whole Num below 2^53) and on doubles
// otherwise, as perl does it; rt.c has the rule for each. The faults:
// `integer overflow`, `float overflow`, `not a number`, `division by
// zero`, `modulus by zero`, `modulus of a number outside the integers`;
// and where perl has two answers by what was done with a value before
// (D40, D45).
rt_value rt_add(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_sub(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_mul(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_div(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_mod(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_pow(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_neg(rt_ctx *cx, rt_value a);

// `++` and `--` (D52): what the variable holds afterwards, by what it
// held. And what `$x++` is worth: what `$x` held, or 0 for an undef.
rt_value rt_inc(rt_ctx *cx, rt_value a);
rt_value rt_dec(rt_ctx *cx, rt_value a);
rt_value rt_before_inc(rt_ctx *cx, rt_value a);

// `+=`, `-=` and `.=`: the operator, but an undef on the left is 0, or
// the empty string, as perl has it (D56). The other assigning operators
// are the operators themselves, and fault on one.
rt_value rt_add_to(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_sub_from(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_concat_to(rt_ctx *cx, rt_value a, rt_value b);

// Strings (D24, D40 to D44). An operand that is a number is made a
// string as `say` prints it, and one that is a string is made a number by
// D40's rule where a number is wanted; rt.c has both. `x` takes a count,
// `substr` and `index` positions, cut toward zero. A character is a
// Unicode scalar value, and positions count characters.
rt_value rt_concat(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_repeat(rt_ctx *cx, rt_value a, rt_value count);
rt_value rt_length(rt_ctx *cx, rt_value a);
rt_value rt_uc(rt_ctx *cx, rt_value a);
rt_value rt_lc(rt_ctx *cx, rt_value a);
rt_value rt_ord(rt_ctx *cx, rt_value a);
rt_value rt_chr(rt_ctx *cx, rt_value a);
rt_value rt_substr2(rt_ctx *cx, rt_value a, rt_value offset);
rt_value rt_substr3(rt_ctx *cx, rt_value a, rt_value offset, rt_value count);
// What `substr($s, OFFSET, LENGTH, REPLACEMENT);` leaves in `$s` (step 16d, D254).
rt_value rt_substr4(rt_ctx *cx, rt_value a, rt_value offset, rt_value count, rt_value put);
rt_value rt_index2(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_index3(rt_ctx *cx, rt_value a, rt_value b, rt_value position);

// Truth, definedness and comparison (D49). Truth is perl's: false is
// undef, `false`, a number that is zero, the empty string and the string
// `0`. The three tests are what the generated C branches on, for `&&`,
// `||`, `//` and `? :`, whose right operands and branches are C that may
// not run; each gives 1 or 0.
int rt_is_true(rt_ctx *cx, rt_value v);
int rt_is_false(rt_ctx *cx, rt_value v);
int rt_is_undef(rt_ctx *cx, rt_value v);
rt_value rt_not(rt_ctx *cx, rt_value a);
rt_value rt_xor(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_defined(rt_ctx *cx, rt_value a);

// `== != < > <= >=` and `<=>`: both operands as numbers, compared as
// whole numbers when both are integral and as doubles otherwise.
rt_value rt_num_eq(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_num_ne(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_num_lt(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_num_gt(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_num_le(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_num_ge(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_num_cmp(rt_ctx *cx, rt_value a, rt_value b);

// `eq ne lt gt le ge` and `cmp`: both operands as strings, compared
// character by character.
rt_value rt_str_eq(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_str_ne(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_str_lt(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_str_gt(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_str_le(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_str_ge(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_str_cmp(rt_ctx *cx, rt_value a, rt_value b);

// The context of a call, perl's three (D18). A compiled sub is handed one
// and, for each parameter, where its argument is, or NULL.
enum { RT_VOID = 0, RT_SCALAR = 1, RT_LIST = 2 };

// The limit on recursion (D68), which is the implementation's and no part
// of the language: the frames that are open may count for this much, each
// counting 16 bytes a slot and RT_CALL_BYTES besides, which is more of the
// C stack than a call was measured to take under any compiler
// (docs/briefs/step8-stack.c). So the count runs out, and `recursion too
// deep` is the fault, while nearly half of the stack is left; and rt_run
// stops a program that was given a smaller stack before it starts.
// What it needs is 8176 KB and not 8 MB: that is what macOS gives a
// program by default, 16 KB short of 8 MB, and a program run from a
// plain shell there stopped before it started (the tests never saw it:
// Apple's make raises the limit for what it runs).
#define RT_CALL_BYTES 1024
#define RT_DEPTH_LIMIT (UINT64_C(4) << 20)
#define RT_STACK_NEEDED (UINT64_C(8176) << 10)

// The faults of a call: a wrong number of arguments, as `too few
// arguments for NAME: got 1, expected 2`; and `NAME WHAT`, for a sub whose
// value was used when it has none (D18), and for one that returned nothing
// where perl wants a list (D71).
#define RT_NO_VALUE "has no value: it does not end in a return or an expression"
#define RT_EMPTY_METHOD "is an empty method with no signature, called where a list is wanted: perl gives the object and the arguments back; write return in it"
#define RT_LISTED "returned a list where one value is wanted"
#define RT_NOTHING "returned nothing where a list is wanted"
void rt_fault_arguments(rt_ctx *cx, const char *name, int64_t got, int64_t least, int64_t most) __attribute__((noreturn));
void rt_fault_sub(rt_ctx *cx, const char *name, const char *what) __attribute__((noreturn));

// Arrays and lists (D76, D80). A list is built in a temporary: made empty,
// and added to, left to right, a value at a time (an absent one is left
// out), an array's values, a range's, a slice's, a list's N times. None
// of the adding can start a collection: only `rt_array_new` allocates
// from the heap, and what it makes is in a slot before anything else is.
rt_value rt_array_new(rt_ctx *cx);
// A hash (step 12; D27): its keys in the order they were first stored. A
// key is made a string as `.` makes one. An element is read, made and
// stored as an array's is, a made one by the number of its pair, which
// holds until a key is deleted or the hash assigned.
rt_value rt_hash_new(rt_ctx *cx);
rt_value rt_helem(rt_ctx *cx, rt_value hash, rt_value key);
rt_value rt_helem_store(rt_ctx *cx, rt_value hash, rt_value key, rt_value v);
int64_t rt_helem_make(rt_ctx *cx, rt_value hash, rt_value key);
rt_value rt_helem_get(rt_ctx *cx, rt_value hash, int64_t pair);
rt_value rt_helem_put(rt_ctx *cx, rt_value hash, int64_t pair, rt_value v);
rt_value rt_hash_exists(rt_ctx *cx, rt_value hash, rt_value key);
rt_value rt_hash_delete(rt_ctx *cx, rt_value hash, rt_value key);
rt_value rt_hash_count(rt_ctx *cx, rt_value hash);
void rt_list_add_pairs(rt_ctx *cx, rt_value list, rt_value hash);
void rt_list_add_keys(rt_ctx *cx, rt_value list, rt_value hash);
void rt_list_add_values(rt_ctx *cx, rt_value list, rt_value hash);
// `%h = LIST`, and a hash as the last target of a list assignment, from
// the list's value `n` on; an odd number of values is a fault.
void rt_hash_assign(rt_ctx *cx, rt_value hash, rt_value list);
void rt_hash_rest(rt_ctx *cx, rt_value hash, rt_value list, int64_t n);
void rt_list_add(rt_ctx *cx, rt_value list, rt_value v);
void rt_list_add_all(rt_ctx *cx, rt_value list, rt_value array);
void rt_list_add_range(rt_ctx *cx, rt_value list, rt_value from, rt_value to);
// The elements of `from` at each of `indexes`, undef for one past either
// end. `how` 1: `from` is a list, and one with no values gives nothing at
// all (T164). `how` 2: an index past either end is a fault, where perl
// would make the element (T161).
void rt_list_add_slice(rt_ctx *cx, rt_value list, rt_value from, rt_value indexes, int how);
void rt_list_add_repeat(rt_ctx *cx, rt_value list, rt_value values, rt_value count);
// A list assignment: the value for target `n`, undef past the last; and
// for an array, the last target, every value from `n` on.
rt_value rt_list_item(rt_ctx *cx, rt_value list, int64_t n);
void rt_array_rest(rt_ctx *cx, rt_value array, rt_value list, int64_t n);
// A `foreach` (D17, D80): how many values its list has; an element in its
// list, a fault past either end, where perl would make it (T161); and the
// freeze of an array its list names, a count, for a loop in a loop: while
// it is not 0, whatever stores to the array or changes its size faults.
int64_t rt_list_length(rt_ctx *cx, rt_value list);
rt_value rt_elem_strict(rt_ctx *cx, rt_value array, rt_value index);
void rt_freeze(rt_ctx *cx, rt_value array);
void rt_thaw(rt_ctx *cx, rt_value array);
// A `foreach` over one range: its ends, and whether it has any values. An
// end below -2^63 + 513 is a fault, as perl has it (T166).
int rt_range_ends(rt_ctx *cx, rt_value from, rt_value to, int64_t *lo, int64_t *hi);
// `@a = LIST`: the array's values are the list's, copied.
void rt_array_assign(rt_ctx *cx, rt_value array, rt_value list);
// How many, and the last index, -1 for none.
rt_value rt_count(rt_ctx *cx, rt_value array);
rt_value rt_last_index(rt_ctx *cx, rt_value array);
// `$#a = N;` (step 16d, D251): the array made N + 1 long; below -1 a fault.
void rt_last_index_store(rt_ctx *cx, rt_value array, rt_value n);
// The first value of a list, or undef: `(LIST)[N]` where one is wanted.
rt_value rt_first(rt_ctx *cx, rt_value list);
// An element, read: undef past either end, and nothing is made.
rt_value rt_elem(rt_ctx *cx, rt_value array, rt_value index);
// An element, stored: the array grows to hold it, and before the start it
// is a fault. Gives what was stored.
rt_value rt_elem_store(rt_ctx *cx, rt_value array, rt_value index, rt_value v);
// An element, made, for an operator that reads it and stores it: where it
// is, from the start. Then read and stored there.
int64_t rt_elem_make(rt_ctx *cx, rt_value array, rt_value index);
rt_value rt_elem_get(rt_ctx *cx, rt_value array, int64_t at);
rt_value rt_elem_put(rt_ctx *cx, rt_value array, int64_t at, rt_value v);
// `push` and `unshift` give the new count; `pop` and `shift` undef from
// an empty array.
rt_value rt_push(rt_ctx *cx, rt_value array, rt_value list);
rt_value rt_unshift(rt_ctx *cx, rt_value array, rt_value list);
rt_value rt_pop(rt_ctx *cx, rt_value array);
rt_value rt_shift(rt_ctx *cx, rt_value array);
// `splice`: `given` is how many of offset and length were written. What
// was removed is added to `removed`, and `put` goes where it was.
void rt_splice(rt_ctx *cx, rt_value removed, rt_value array, int given, rt_value offset, rt_value length, rt_value put);
// `say LIST` and `print LIST`: every value is looked at before any is
// written, so a fault leaves nothing of the list on stdout.
void rt_say_list(rt_ctx *cx, rt_value list);
void rt_print_list(rt_ctx *cx, rt_value list);
// A call's arguments when they were built as one list: where its values
// are, one after another. A slurpy parameter: every argument from `from`
// on, copied into `array`, from `flat` if the arguments are a list and
// from where `argv` says each is otherwise.
rt_value *rt_list_items(rt_ctx *cx, rt_value list);
// The one value of a list of one, and no value for a list of none: what
// a sub that gives no list gives a call that wants one.
rt_value rt_only(rt_ctx *cx, rt_value list);
void rt_slurp(rt_ctx *cx, rt_value array, int64_t argc, rt_value **argv, rt_value *flat, int64_t from);
// Step 12b. A hash as a last parameter, filled from the arguments left;
// an odd number of them is a fault as the sub is entered.
void rt_slurp_hash(rt_ctx *cx, rt_value hash, int64_t argc, rt_value **argv, rt_value *flat, int64_t from);
void rt_fault_odd_arguments(rt_ctx *cx, const char *name) __attribute__((noreturn));
// An element and a slice of a hash in a list where perl would make a key
// that is not there; a slice read, stored to and deleted; and an array's
// slice stored to.
rt_value rt_helem_strict(rt_ctx *cx, rt_value hash, rt_value key);
void rt_list_add_hslice(rt_ctx *cx, rt_value list, rt_value hash, rt_value keys, int strict);
void rt_hslice_store(rt_ctx *cx, rt_value hash, rt_value keys, rt_value list);
void rt_hash_delete_slice(rt_ctx *cx, rt_value list, rt_value hash, rt_value keys);
void rt_slice_store(rt_ctx *cx, rt_value array, rt_value indexes, rt_value list);
// `sort` (step 10c; D82, D83; sort.c). The generated code drives a sort
// with a block: `rt_sort_begin`, then `rt_sort_next` for as long as it
// gives two values to compare, the block's value handed to
// `rt_sort_answer` each time, then `rt_sort_end`, which adds the values in
// order to `into`. `lone`: a list of one value is looked at once, as perl
// looks at it for the blocks it throws away (T190). `rt_sort_strings` is
// a sort with no block, and `rt_sort_in_place` the fault for an undef in
// an array that perl would sort in place (T187).
rt_sort *rt_sort_begin(rt_ctx *cx, rt_value list, int lone);
int rt_sort_next(rt_ctx *cx, rt_sort *s, rt_value *a, rt_value *b);
void rt_sort_answer(rt_ctx *cx, rt_sort *s, rt_value v);
void rt_sort_end(rt_ctx *cx, rt_sort *s, rt_value into);
void rt_sort_strings(rt_ctx *cx, rt_value list, rt_value into);
void rt_sort_in_place(rt_ctx *cx, rt_value list);
// `reverse`: the values of `values`, last first, added to `list`. `join`:
// the separator made a string, used or not (T190), then each value, as `.`
// makes one.
void rt_list_add_reversed(rt_ctx *cx, rt_value list, rt_value values);
rt_value rt_join(rt_ctx *cx, rt_value separator, rt_value list);
// runtime/format.c (step 16b): the list is the format and its values.
rt_value rt_sprintf(rt_ctx *cx, rt_value list);
void rt_printf(rt_ctx *cx, rt_value list);
// runtime/strfn.c (step 16c).
rt_value rt_ucfirst(rt_ctx *cx, rt_value a);
// `\Q` in a string (step 16d, D256): perl's quotemeta, past ASCII by its table.
rt_value rt_quotemeta(rt_ctx *cx, rt_value a);
// `scalar reverse` (step 16d, D258): the characters of a string in the other order.
rt_value rt_reverse_string(rt_ctx *cx, rt_value a);
// And a fault for a list with nothing in it, which perl reads as `$_` (T672).
void rt_reverse_some(rt_ctx *cx, rt_value list);
rt_value rt_lcfirst(rt_ctx *cx, rt_value a);
rt_value rt_rindex2(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_rindex3(rt_ctx *cx, rt_value a, rt_value b, rt_value position);
rt_value rt_chomp(rt_ctx *cx, rt_value a);
rt_value rt_chop(rt_ctx *cx, rt_value a);
// runtime/num.c (step 22; D200 to D207). `int` and `abs` give an Int
// where perl gives an integer; the float functions a Num; `hex` and `oct`
// what perl takes in silence; the bit operators perl's unsigned answer,
// a fault from 2^63; `rand` perl's drand48; `time` the clock or CURLY_TIME.
rt_value rt_num_int(rt_ctx *cx, rt_value a);
rt_value rt_num_abs(rt_ctx *cx, rt_value a);
rt_value rt_num_sqrt(rt_ctx *cx, rt_value a);
rt_value rt_num_log(rt_ctx *cx, rt_value a);
rt_value rt_num_exp(rt_ctx *cx, rt_value a);
rt_value rt_num_sin(rt_ctx *cx, rt_value a);
rt_value rt_num_cos(rt_ctx *cx, rt_value a);
rt_value rt_atan2(rt_ctx *cx, rt_value y, rt_value x);
rt_value rt_hex(rt_ctx *cx, rt_value a);
rt_value rt_oct(rt_ctx *cx, rt_value a);
rt_value rt_bit_and(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_bit_or(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_bit_xor(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_bit_or_to(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_bit_xor_to(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_bit_not(rt_ctx *cx, rt_value a);
rt_value rt_shl(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_shr(rt_ctx *cx, rt_value a, rt_value b);
rt_value rt_rand(rt_ctx *cx, rt_value n);
rt_value rt_rand0(rt_ctx *cx);
rt_value rt_srand(rt_ctx *cx, rt_value n);
rt_value rt_srand0(rt_ctx *cx);
rt_value rt_time(rt_ctx *cx);
// Step 22d (D407 to D410): a date's string, or its nine numbers added to
// a list; `sleep`, which moves the virtual clock; `floor` and `ceil`.
rt_value rt_gmtime(rt_ctx *cx, rt_value v);
rt_value rt_gmtime0(rt_ctx *cx);
void rt_list_add_gmtime(rt_ctx *cx, rt_value list, rt_value v);
rt_value rt_localtime(rt_ctx *cx, rt_value v);
rt_value rt_localtime0(rt_ctx *cx);
void rt_list_add_localtime(rt_ctx *cx, rt_value list, rt_value v);
rt_value rt_sleep(rt_ctx *cx, rt_value v);
rt_value rt_floor(rt_ctx *cx, rt_value v);
rt_value rt_ceil(rt_ctx *cx, rt_value v);

// References (step 13a; D107, D112; runtime/ref.c). `[ LIST ]` is the
// list itself, which is a new array, made a reference; `{ LIST }` a new
// hash assigned from the list, made one; `\@a` and `\%h` the variable's
// own container. `rt_deref` is what an arrow reads through: the container
// a reference points at, as the value an array's or a hash's variable
// holds (`hash` 0 for an array, 1 for a hash), and the fault for undef
// and for anything that is not that reference. `rt_vivify` is the same
// for a variable that is stored through: undef there becomes a new
// container, and the variable a reference to it. `rt_elem_hop` and
// `rt_helem_hop` go one hop further for a store: the element of a
// container, made a new container if it is undef or not there (which is a
// store, and checks the freeze), and the container it points at.
rt_value rt_aref(rt_ctx *cx, rt_value array);
rt_value rt_href(rt_ctx *cx, rt_value hash);
rt_value rt_deref(rt_ctx *cx, rt_value v, int hash);
rt_value rt_vivify(rt_ctx *cx, rt_value *slot, int hash);
rt_value rt_elem_hop(rt_ctx *cx, rt_value array, rt_value index, int hash);
rt_value rt_helem_hop(rt_ctx *cx, rt_value container, rt_value key, int hash);
// `ref`: ARRAY, HASH, SCALAR or REF, or the empty string.
rt_value rt_ref(rt_ctx *cx, rt_value v);
// References to scalars (step 13c; D110). `hash` above is 2 for the scalar
// through a reference, and what is given back then is the cell, a CELL.
// `rt_cell_wrap` puts what a slot holds in a new cell, which the slot then
// holds; `rt_sref` is a reference to the cell a slot holds. RT_CELL is the
// value in a cell, a place: the cell's one value, which never moves.
void rt_cell_wrap(rt_ctx *cx, rt_value *slot);
rt_value rt_sref(rt_ctx *cx, rt_value cell);
#define RT_CELL(v) ((v).as.a->items[0])
// Subs with no name and calls through a reference (step 14; D161, D164;
// runtime/ref.c). Every compiled sub is a function of this type: its
// context, perl's three, where its arguments are, and `self`, the slot that
// holds the reference it was called through, NULL for a call by name. The
// generated code calls it: the runtime still calls no generated code (D83).
// `rt_code_new` makes a sub's reference with room for `count` captures,
// each undef until `rt_code_capture` stores one; `rt_code` is the check of
// a call through a reference, D107's two faults, and gives the reference
// back; RT_CODE_FN is the function it holds, and RT_CAPTURES where its
// captures begin, which never move.
typedef rt_value (*rt_code_fn)(rt_ctx *cx, int want, int64_t argc, rt_value **argv, rt_value *flat, rt_value *self);
rt_value rt_code_new(rt_ctx *cx, rt_code_fn fn, int64_t count);
void rt_code_capture(rt_ctx *cx, rt_value code, int64_t at, rt_value v);
rt_value rt_code(rt_ctx *cx, rt_value v);
#define RT_CODE_FN(v) ((rt_code_fn)(uintptr_t)(v).as.a->items[0].as.bits)
#define RT_CAPTURES(v) ((v)->as.a->items + 1)
// A closure over a `foreach`'s variable (D162): what the loop froze stays
// frozen for good from the moment the closure is made. A bit of its own in
// the count, which no `die` gives back.
void rt_freeze_forever(rt_ctx *cx, rt_value container);
void rt_freeze_all_forever(rt_ctx *cx, rt_value frozen);
// The containers a chain in the list of a loop, a `map`, a `grep` or a
// `sort` went through, every one frozen while it runs (D114, T251): each
// added to a list of its own as the list is built, then all frozen, and
// all given back on every way out.
void rt_frozen_add(rt_ctx *cx, rt_value frozen, rt_value container);
void rt_freeze_all(rt_ctx *cx, rt_value frozen);
void rt_thaw_all(rt_ctx *cx, rt_value frozen);
// `die`, `try` and `catch` (step 15; D141, D142; unwind.c). A `try` in
// the generated code is `rt_try_begin`, then `if (setjmp(t.jump) == 0)`
// round its block, which ends with `rt_try_end`, as does every way out of
// it by `return`, `last` or `next`; and on the jump, the catch's variable
// is `rt_caught`. `rt_die` makes perl's message of its list and throws
// it; `rt_throw` throws a value, to the newest `try` or, with none open,
// out of the program: the message on stderr and exit status 255 (D12).
typedef struct rt_try {
    struct rt_try *outer;
    rt_frame *frames;
    uint64_t deep;
    struct rt_sort *sorts;
    uint64_t frozen;
    jmp_buf jump;
} rt_try;
void rt_try_begin(rt_ctx *cx, rt_try *t);
void rt_try_end(rt_ctx *cx, rt_try *t);
rt_value rt_caught(rt_ctx *cx);
void rt_throw(rt_ctx *cx, rt_value v) __attribute__((noreturn));
void rt_die(rt_ctx *cx, rt_value list) __attribute__((noreturn));
// `warn` (15b): the message made as a `die`'s is, on stderr; `true`. And
// `say STDERR LIST`, `print STDERR LIST`.
rt_value rt_warn(rt_ctx *cx, rt_value list);
void rt_say_err_list(rt_ctx *cx, rt_value list);
void rt_print_err_list(rt_ctx *cx, rt_value list);

// Classes and objects (step 17a; D170 to D178, D182, D187; obj.c). The
// generated code makes each class as the program starts, `rt_class_new`
// with its parent (undef for none, which is `Object`), how many fields an
// instance has, its constructor and how many method numbers there are,
// then `rt_class_method` for each of its own; `rt_core` makes the three
// of the core before anything else, called by the generated code of a
// program that declares a class (a program with none makes nothing). A constructor is generated code: it
// calls `rt_new_args`, which looks at the pairs and faults before anything
// is made, `rt_object_new`, and then the functions of the fields and the
// `ADJUST` blocks. `rt_method` finds a method by its number, the faults of
// a call that has none; `rt_class_maker` is `__CLASS__->new`'s
// constructor; RT_FIELD is a field's place in an instance, which never
// moves.
void rt_core(rt_ctx *cx);
rt_value rt_class_new(rt_ctx *cx, const rt_str *name, rt_value parent, int64_t fields, rt_code_fn make, int64_t methods);
void rt_class_method(rt_ctx *cx, rt_value cls, int64_t id, rt_code_fn fn);
rt_value rt_object_new(rt_ctx *cx, rt_value cls);
rt_code_fn rt_method(rt_ctx *cx, rt_value v, int64_t id, const char *name);
rt_code_fn rt_class_maker(rt_ctx *cx, rt_value obj);
rt_value rt_class_name(rt_ctx *cx, rt_value obj);
rt_value rt_isa(rt_ctx *cx, rt_value v, rt_value cls);
// Roles (step 17b; D332, D333): each an instance of `Role` (D182), made
// as the program starts before the classes; `rt_class_does` puts one in a
// class's list, every role it does, its roles' roles too; `rt_does` is
// `EXPR does NAME`.
rt_value rt_role_new(rt_ctx *cx, const rt_str *name);
void rt_class_does(rt_ctx *cx, rt_value cls, rt_value role);
rt_value rt_does(rt_ctx *cx, rt_value v, rt_value role);
rt_value rt_blessed(rt_ctx *cx, rt_value v);
rt_value rt_reftype(rt_ctx *cx, rt_value v);
rt_value rt_refaddr(rt_ctx *cx, rt_value v);
void rt_new_args(rt_ctx *cx, const char *cls, int64_t argc, rt_value **argv, rt_value *flat, int64_t count,
                 const rt_str *const *names, const unsigned char *required, rt_value **places);
#define RT_FIELD(o, k) ((o).as.a->items[(k) + 1])
// An instance with a representation (step 17c; D339 to D341): its block
// made, a copy of what `new` was given, and put in `place`, its class its
// own; then the generated constructor runs each `ADJUST`.
enum { RT_REPR_SCALAR = 1, RT_REPR_ARRAY = 2, RT_REPR_HASH = 3, RT_REPR_CODE = 4 };
void rt_repr_new(rt_ctx *cx, rt_value *place, rt_value cls, int64_t kind, int64_t argc, rt_value **argv, rt_value *flat);

// Step 25b (D374): a container given its stamp, as it is made.
void rt_stamp(rt_ctx *cx, rt_value container, uint32_t mask, rt_value cls, int how);

// Step 25a (runtime/type.c): a typed place held to its type, and what a
// sub with `returns` gives back. `how` is 0, or 1 for a class and 2 for a
// role in `cls`. Step 25b-ii (D377): with one of the two bits below the
// place holds a reference to an array or a hash, and `mask`, `cls` and
// the low bits of `how` are the stamp that container has, exactly;
// RT_TYPE_OR_UNDEF, and undef passes too (a `Maybe` of one).
enum { RT_TYPE_ARRAY_OF = 8, RT_TYPE_HASH_OF = 16, RT_TYPE_OR_UNDEF = 32 };
void rt_type_test(rt_ctx *cx, rt_value v, uint32_t mask, rt_value cls, int how, const char *shown, const char *what, int proven);
void rt_type_returned(rt_ctx *cx, int want, rt_value r, uint32_t mask, rt_value cls, int how, const char *shown, const char *what);

// A fault (D13): stdout as far as it got, then
// `fault: WHAT at FILE line N.` on stderr, and exit 1. Never returns, and
// nothing can catch it.
void rt_fault(rt_ctx *cx, const char *what) __attribute__((noreturn));

// A bug in the compiler or the runtime, found as the program ran (D66):
// `internal: WHAT at FILE line N.` on stderr, after what the program
// printed, and exit status 2. Never the program's doing.
void rt_internal(rt_ctx *cx, const char *what) __attribute__((noreturn));
// Step 21 (io.c): the outside. `rt_readline` is the next line of stdin or
// undef, and `rt_list_add_lines` every line that is left; `rt_eof_stdin`
// is `eof(STDIN)`; `rt_argv` and `rt_environ` fill `@ARGV` and `%ENV`,
// in slots, as the program starts, `%ENV` then read-only; `rt_exit`
// flushes and exits with the low eight bits of a whole number; and
// `rt_printf_err` is `printf STDERR`.
// A hash with this bit in its count of freezes may not be changed at all
// (D216): `%ENV`.
#define RT_FROZEN_READONLY ((uint64_t)1 << 61)
rt_value rt_readline(rt_ctx *cx);
void rt_list_add_lines(rt_ctx *cx, rt_value list);
rt_value rt_eof_stdin(rt_ctx *cx);
void rt_argv(rt_ctx *cx, rt_value *argv);
void rt_environ(rt_ctx *cx, rt_value *env);
void rt_exit(rt_ctx *cx, rt_value status) __attribute__((noreturn));
void rt_printf_err(rt_ctx *cx, rt_value list);
// ---- step 19: a pattern match (runtime/regex.c; D226 to D237). A
// pattern is a program the compiler wrote, a constant of the generated C:
// its instructions, its classes, how many groups capture, and whether it
// is under /i and under /g.
typedef struct rt_regex {
    const int32_t *code;
    const int32_t *classes;
    int32_t groups;
    int32_t icase;
    int32_t global;
    int32_t size;       // how many words `code` is
    int32_t marks;      // how many MARKs and RUNs it has, each with a number of its own (D240)
    int32_t backrefs;   // whether it has a backreference, which nothing is remembered with
} rt_regex;
rt_value rt_match(rt_ctx *cx, const rt_regex *re, rt_value subject);
rt_value rt_match_not(rt_ctx *cx, const rt_regex *re, rt_value subject);
void rt_match_list(rt_ctx *cx, rt_value list, const rt_regex *re, rt_value subject);
// ---- step 20a: a transliteration (runtime/trans.c; D351, D358). The
// table the compiler made of its two lists: `ranges`, four words each, the
// first and last character, a kind, and for RT_TR_LINEAR the character the
// first becomes, for RT_TR_CONSTANT the one each becomes; sorted, apart.
// Under /c the table takes every character no range holds, and does
// `ckind` and `cto` with it; under /s it squeezes.
enum { RT_TR_IDENTITY = 0, RT_TR_LINEAR = 1, RT_TR_CONSTANT = 2, RT_TR_DELETE = 3 };
typedef struct rt_trans {
    const int32_t *ranges;
    int32_t count;
    int32_t complement;
    int32_t ckind;
    int32_t cto;
    int32_t squeeze;
} rt_trans;
rt_value rt_trans_count(rt_ctx *cx, const rt_trans *t, rt_value subject);
rt_value rt_trans_apply(rt_ctx *cx, const rt_trans *t, rt_value subject);
// ---- step 20b: split (runtime/split.c; D356, D357, D359): the fields of
// a string by a pattern, where a list is wanted, or how many there are.
// `how`: 1, awk's way, the blanks the string begins with skipped first; 2,
// a limit is given (an Int, else a fault), or the unseen one (T891).
void rt_split(rt_ctx *cx, rt_value list, const rt_regex *re, rt_value subject, rt_value limit, int64_t how);
rt_value rt_split_count(rt_ctx *cx, const rt_regex *re, rt_value subject, rt_value limit, int64_t how);

// `s///` (step 20c; subst.c): the place's value made a string; every match
// it replaces, its bounds and its groups' added to a list; how many; `$1`
// of match k (n 0 is `$&`); the new string with match k replaced; and with
// the text after the last match added.
rt_value rt_subst_subject(rt_ctx *cx, rt_value v);
void rt_subst_find(rt_ctx *cx, rt_value found, const rt_regex *re, rt_value subject);
int64_t rt_subst_count(rt_ctx *cx, const rt_regex *re, rt_value found);
rt_value rt_subst_group(rt_ctx *cx, const rt_regex *re, rt_value subject, rt_value found, int64_t k, int64_t n);
rt_value rt_subst_add(rt_ctx *cx, rt_value made, const rt_regex *re, rt_value subject, rt_value found, int64_t k, rt_value replacement);
rt_value rt_subst_rest(rt_ctx *cx, rt_value made, const rt_regex *re, rt_value subject, rt_value found);

#endif

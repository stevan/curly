# The adversarial review of step 25c's build (2026-12-04)

A reader who did not write the build, given the decisions (D383 to
D390), `LANGUAGE.md`'s "Methods" under "Types", the review of the
proposal (`../../step25c-review/FINDINGS.md`), `types.ts` (`sigOf`,
`keeps`, `held`, `called`, `selfOfMethod`, `unwritten`, and the cases
`methcall`, `classcall` and `new`), the parser's and `compose.ts`'s
part of D388, perl 5.42 and the roles perl, asked for a call the
compiler calls proven whose value is outside its type, a refusal or a
stamp that is wrong for the method that runs, a program with no
annotation that the step changed, or a claim of the documents that the
build does not keep. Every program was run with
`CURLY_TYPE_CHECK_ALL=1` and `CURLY_GC_STRESS=1` (the ones by hand with
`CURLY_GC_POISON=1` too, `run.sh`), and held to perl on its erasure.

**No hole: no wrong output, no `internal:`, no crash of the compiler,
and no program with no annotation changed.** One gap, a refusal whose
advice cannot be followed:

| Finding | Directory | Kind |
|---|---|---|
| 1. Where the method a class ends with is a **reader of a field with no type**, D385's refusal ends "write returns Int, or a type under it". A reader has nowhere to write `returns` (`field $m :reader returns Int` is `expected ';', found 'returns'`); what mends it is the field's type, `field Int $m :reader`, which no message says. It is the commonest way to meet D385 at all: a role's `method name returns Str;` met by `field $name :param :reader;`. The same words are given for a role's reader, and for a parent's reader under a class with an empty block. (For an array's reader and a writer the build already says something else: "give P a method of its own that returns".) | `f1-reader-advice/` | gap: a refusal whose advice does not work |

The mend is one branch in `keeps`: when `mine.method.how === 'reader'`
and the field is a scalar with no type, "give the field `$m` of B the
type Int, or a type under it".

Each directory has the programs and, in `NAME.out`, perl's output on
the erasure and the build's, as `run.sh` printed them. A program the
parser refuses is `NAME.pl.txt`.

Notes, in `notes/`:

- `two-requirements`: `method name returns Str; method name returns
  Int;` in one role is refused in T826's words, "method name twice in
  role R, required and defined: perl takes the definition in silence":
  nothing is defined. The words are older than the step (`method name;
  method name;` gets them from the compiler before it), and D388 gives
  them a second way to be said.
- `role-field-said`: one field of a role is "the field $n of C" where
  `C->new(n => "s")` is refused and "the field $n of R" where
  `$c->set_n("s")` is. D390.6 has the second.
- `added-below`: "where the declaration above says nothing the class
  is free, and may add types" (`LANGUAGE.md`). What it costs is not
  said: a parameter the declaration above does not have is no typed
  place through the receiver's type, so `$o->k(1, [1, 2])` of a `my A
  $o` faults in `B`'s `k(Int $x, ArrayRef[Int] $ys = [0])`, `was given
  an ArrayRef whose array has no type`, where `B->new->k(1, [1, 2])`
  runs. It is D382.1's rule and D386's, kept; a sentence would spare
  the reader.
- `soft-below`: the other way round. `B`'s `k(Int $x //= 5)` over `A`'s
  `k(Int $x)` is kept (D385 reads the type, and a default is free), and
  `$o->k(undef)` of a `my A $o` is refused for `A`'s, though the object
  is a `B` and perl prints `B 5`. Right by the receiver's type; noted
  because it is a refusal perl would run.
- `super-class-method`: not this step's. `$self->SUPER::make(...)` of a
  parent's class method is refused as "no parent of B has a method
  called make, and perl dies when the call is made"; perl runs it and
  prints `5 x`. The compiler before the step says the same.
- **The tree moved under the review**: `types.ts` was committed at
  09:47 and 09:54 (`rolesOf` read from `compose.ts`'s list). Every
  count below is of a run begun after 10:18, on the tree as it then
  stood (`bd88b255`); the table of D385, first run across the change,
  was run again whole, with the same result.
- `comment-says-returns`: a reminder of the checks' own reading, not
  new. `TYPED` in `t/checks.py` now takes `returns T;` for an
  annotation, and it reads comments: a file with no annotation and the
  comment `# the method returns Str; and no more` fails `erasure`,
  loudly, as one that says `# as in: my Int $x` already did.

Tried, and held (the generators are in `generators/`, with what each
does and how each was made to fail on purpose; eight of the programs
written by hand are in `held/`, with their outputs):

- **The proposal's review, run again**: all 48 programs of
  `step25c-review/` and its ten `.pl.txt` spellings. Of the 48, 15 are
  now refused by D385, 2 by D384, 4 for an argument or a result that
  cannot fit, 12 stop on a `fault:` (each at a place that is not called
  proven: an array's reader, an untyped parent's method read into a
  typed `my`, `$class->kind`, an undef receiver) and 15 print what perl
  prints; of the spellings, 8 are refused by D385, one prints what perl
  prints and one is the signature on a requirement, refused as it was.
  None is `internal:`.
- **D385, by a table** (`kept.py`), 4,320 layouts: who declares
  `m returns Int` (a class's own method, its reader, its reader under
  another name, its parent, its role, a requirement it meets itself;
  a role's method, its requirement, its sub-role's requirement, its
  sub-role's method, its reader), by how the object's class stands
  under that (a child, a grandchild through an empty class and through
  one that says the method again; doing the role, below a class that
  does it with a method of its own or with none, doing a role that
  does it, below a class that does that, doing it again below a
  parent that does), by who gives the class the method it ends with
  (its own method, reader, renamed reader; a role's method, a role's
  sub-role's, a role's reader; a writer, an array's reader, nothing),
  by what that says it returns (nothing, `Str`, `Num`, `Maybe[Int]`,
  `Bool`, `Any`, and `Int` as the control), by the object being of
  that class or of an empty class below it. Each layout that compiles
  is then called through 16 receivers at once and, if anything but
  perl's output comes of that, through each alone: a typed variable, a
  `Maybe`, an element of a typed array and of a typed hash, `pop`, a
  sub that `returns` the type, `for my T $x`, `?:` and `//` of typed
  variables, `$self` in the declarer's own method and in a closure in
  it, an element through an `ArrayRef[T]`, a typed parameter, a typed
  field, the call as an operand of `+`, the call as a typed sub's
  `return`. 2,732 are refused by D385,
  1,082 by the roles' own rules (a role done again below a parent that
  does it, a conflict, a reader beside a role's method, a requirement
  not met), and 506 compile, each printing with all 16 receivers what
  perl prints: every one of those has the method the class ends with
  returning `Int`, or nothing given below the declarer. None is
  `internal:`, none a fault.
- **D385, at random** (`drawn.py`), 3,533 hierarchies of up to
  three roles and four classes, each with `m` a method, a reader, a
  renamed reader, a requirement or nothing, of a type drawn from nine,
  `:isa` and `:does` drawn too. For each that compiles, every pair of
  a class and a type it is under (asked of perl, `DOES`) calls `m`
  through a variable of the type, through a `Maybe` of it in a list,
  and through `$self` in the type's own method. 2,153 are refused (968 by D385, the
  rest by the roles' own rules), and 1,380 compile, 4,069 pairs in
  all, each the same as perl under the knob.
- **What is under what** (`under.py`): 22 types by 22 (the four plain
  ones, `Maybe` of three, `ArrayRef`, `HashRef`, `CodeRef`, the three
  with a type inside, `Maybe` of two of those, a class, its subclass
  that does a role, another class that does it, the role, `Maybe` of
  three), the lower as a subclass's method over the upper's and as a
  reader meeting the upper as a role's requirement. 53 pairs are
  accepted; each was run with every value the generator has of the
  lower type (`-3`, `9223372036854775807`, `1e300`, `""`, `"12"`,
  `!1`, undef, a reference to a typed array of the file's, to a plain
  one, a subclass's object ...), 234 programs: 226 the same as perl
  under the knob, and 8 the generator's own `0 + "inf"`, a fault
  before any call. The other 431 pairs are refused by D385. (`Int` is
  under `Num` is under `Str`, D366's, so two roles that require one
  name as `Int` and as `Str` are both met by `returns Int`.)
- **D385's parameters and D386** (`taken.py`), 460 layouts: 11
  signatures above (`Int`, `ArrayRef[Int]`, an untyped one before it,
  an `Int` before it, `= 3`, `//= 3`, `Maybe[Int]`, untyped, slurpy,
  none, `HashRef[Int]`) by 25 below (those, and no signature, `$`, a
  slurpy after, one more typed with a default, `Num`, `ArrayRef[Num]`,
  `ArrayRef`, untyped that pushes a string, `||=`, `Maybe[ArrayRef[Int]]`
  ...), below a class, below a role, through `$self`, and on `NAME->new`
  where they are one; each kept layout called with nine lists of
  arguments. 249 are refused by D385; the 1,881 calls of the rest are 395 the
  same as perl, 257 refused for an argument that cannot fit (D368),
  702 faults where perl dies too (the count of arguments, a number
  used as a reference) and 527 faults where perl runs. Every fault with perl running was read by its
  words: the method that ran testing its own parameter on a value
  outside it (417, each pair of type and value checked: an `Int`
  given a `Num`, a `Str`, undef, a reference; and so on), a `[ ... ]`
  or `{ ... }` at a parameter the declaration above gives no type
  (48, all with nothing, an untyped or a slurpy parameter above:
  `added-below`), and the generator's own `join` of a reference or an
  undef (62). No `[ ... ]` was made with a type the method that ran
  did not want.
- **No annotation, nothing changed**: every `.pl` of the tree, 10,926
  files, through the passes of the tree before the step (`22cbf8bc`)
  and of the build (`front.ts`). Of the 10,460 with no annotation,
  4,155 give the same C byte for byte and 6,305 the same refusal at the
  same place; none differs. Of the annotated ones outside the step's
  own tests and reviews, two differ, `t/9208` and `t/9209`, in their C
  alone (the knob's test of a call).
- **`$self`**, by hand: assigned (refused, D175), declared again in a
  closure (refused, D178), in a closure two deep, in `ADJUST`, in a
  role's method and a closure in it with the class and a class below
  each saying the method again; a file's own `my $self`, a sub's and an
  anonymous sub's parameter `$self`, a class method's first parameter
  named `$self` (none typed); a role's `my method` beside the class's
  own `my method` of the name with another type (`->&priv` reaches the
  role's in the role's method and the class's in the class's, each
  proven and each true); `SUPER::` in a role and on a class method's
  first parameter (refused before the checker).
- **Readers**: a parent's `ADJUST`, and a method it calls, reading a
  child's typed reader (perl has run every field by then, and so has
  the build: `k 5`); `$self` in a field's default (refused); a field
  with a type and neither default nor `:param` (refused, D369);
  `:param` through `__CLASS__->new`, `$class->new`, `NAME->new(%args)`,
  `(@args)` and a key in a variable (each a fault at the field, not
  `internal:` at the reader); `//=` and `||=` fields given undef and
  0; a field changed by `+=` and `.=` in a method; `:reader(other)`;
  a reader and a writer given too many and too few arguments (perl's
  deaths); a writer over and under a method.
- **What else could answer a call**: a `sub` of a class under a
  method's name and a method under a `sub`'s (refused, D323), `sub
  new` and `method DESTROY` (refused), a class method on an object
  (refused), a `my method` under a public one's name in a subclass
  (`$self->m` in the parent is an `Any`, and faults at its own typed
  place), `:repr` classes (no field; methods typed and held as any
  other), a class in a module over a typed parent in another
  (refused there, `lib/Kid.pm:4:31`), a role in a module whose only
  annotation is `method name returns Maybe[ Str ] ;` with a comment
  after it (compiles, erases to perl the roles perl takes, and `use`d
  from a file with no annotation holds the class to it).
- **D384**: never refused where nobody wrote the type: `?:`, `//`,
  `||`, `&&` of `new`s of one class, of a class and its subclass, of
  two subclasses, of a `new` and undef, four deep; `Shape->new->side
  if $d` and through `make`, `twin` and `me`; `$self` in a role
  calling what only the class has. Refused where it was: a variable, a
  role's variable for a method the class's parent has, a reader, a
  writer and a role's method named in the "has one" list rightly; a
  `my method` and a class method of the name get the older refusals.
- **D388**: a blank before the `;`, two on a line, a comment after,
  `Maybe[ Int ]`, `returns R` of the role itself and `Maybe[R]`
  chained three deep through `$self`, `returns Any`, a method named
  `returns` required with and without a type, an unknown type, the `;`
  on the next line, a signature, in a class, with no type, two
  requirements of one name, a requirement beside a definition, a
  role's requirement over its sub-role's with another type (the class
  is held to both, so refused), two roles side by side.
- **`LANGUAGE.md`'s "Methods"**: each program there and each line it
  calls refused, run: `Shape` and `Square`, `Circle`, `$s->scale("x")`,
  `my Bool $ok = $s->area`, `Bag`, `$s->side` and `my $any = $s;
  $any->side`, `Named`, `Shape->unit` and `Square->unit`, a typed hash's
  element as a receiver, an undef `Maybe[Shape]`. All as written.
- **The knob changes nothing**: a counter whose typed `next` prints as
  it goes, called in every place a call can stand (36 lines), prints
  the same with the knob, without it, and under perl.

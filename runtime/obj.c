// Classes and objects (step 17a; D170 to D178, D182, D187). rt.c includes
// this file: it is a part of the runtime, apart for its subject.
//
// An object is a value, OBJ, whose payload is an instance: a block of the
// collector's as an array is, its first item its class and then one item a
// field, every field of the class's parents first. A scalar field holds a
// cell from construction (T432), an array's or a hash's its container, so
// the collector walks an instance as it walks an array, and a loop freezes
// a field as it freezes any array.
//
// A class is an object too, an instance of `Class` (D182): its items are
// its class, its name, its parent, how many fields an instance has, its
// constructor (an FN, which the collector skips and no program sees), the
// roles it does, and then its method table, one item a method's number,
// an FN or undef. `Object`, `Role` and `Class` are made here, by hand, as
// a program starts, and held in the context; no program can name them
// (D177), and they give a program's classes nothing to dispatch to
// (finding 16 of step 17's review). Every class a program declares is made
// by the generated code as the program starts, a parent before its
// children, with its parent's table copied and its own methods put over
// it. The runtime calls no generated code (D83): it finds the function,
// and the generated code calls it.

#define CLASS_OF 0
#define CLASS_NAME 1
#define CLASS_PARENT 2
#define CLASS_FIELDS 3
#define CLASS_MAKER 4
#define CLASS_DOES 5
#define CLASS_TABLE 6

#define UNDEF_OBJECT "undef where an object is wanted"

// How many of a string's bytes a message shows, at most `max`, never
// cutting a character in two (step 17c's build review, finding 9): a cut
// before a byte that continues a character moves back to its start.
static int shown(const rt_str *s, uint64_t max) {
    uint64_t n = s->len > max ? max : s->len;
    while (n > 0 && n < s->len && ((unsigned char)s->bytes[n] & 0xC0) == 0x80) n--;
    return (int)n;
}
#define NOT_OBJECT "not an object"

static rt_value fn_value(rt_code_fn fn) {
    rt_value f;
    f.tag = RT_TAG_FN;
    f.as.bits = (uint64_t)(uintptr_t)fn;
    return f;
}

static rt_array *instance_of(rt_ctx *cx, rt_value v) {
    if (v.tag != RT_TAG_OBJ || v.as.a->dead || v.as.a->count == 0) rt_internal(cx, "an object that is no instance");
    return v.as.a;
}

// A class's block, every item undef but its class and name, which the
// caller fills before it allocates again. The one allocation is the block;
// the items are storage, and start no collection.
static rt_value class_block(rt_ctx *cx, rt_value of, const rt_str *name, int64_t methods) {
    rt_value c = rt_array_new(cx);
    append(cx, c.as.a, of);
    append(cx, c.as.a, rt_string(name));
    for (int64_t k = CLASS_PARENT; k < CLASS_TABLE + methods; k++) append(cx, c.as.a, rt_undef());
    c.as.a->items[CLASS_FIELDS] = rt_int(0);
    c.tag = RT_TAG_OBJ;
    return c;
}

static const rt_str STR_OBJECT_CLASS = { 6, 6, "Object", RT_STR_CONSTANT };
static const rt_str STR_ROLE_CLASS = { 4, 4, "Role", RT_STR_CONSTANT };
static const rt_str STR_CLASS_CLASS = { 5, 5, "Class", RT_STR_CONSTANT };

// The core (D182), bootstrapped: `Class` is an instance of itself, and
// `Object` and `Role` instances of it; `Role` and `Class` are subclasses of
// `Object`, and `Class` does `Role`. Each is in the context's own slots
// before the next is made.
void rt_core(rt_ctx *cx) {
    cx->core[RT_CORE_CLASS] = class_block(cx, rt_undef(), &STR_CLASS_CLASS, 0);
    cx->core[RT_CORE_CLASS].as.a->items[CLASS_OF] = cx->core[RT_CORE_CLASS];
    cx->core[RT_CORE_OBJECT] = class_block(cx, cx->core[RT_CORE_CLASS], &STR_OBJECT_CLASS, 0);
    cx->core[RT_CORE_ROLE] = class_block(cx, cx->core[RT_CORE_CLASS], &STR_ROLE_CLASS, 0);
    cx->core[RT_CORE_ROLE].as.a->items[CLASS_PARENT] = cx->core[RT_CORE_OBJECT];
    cx->core[RT_CORE_CLASS].as.a->items[CLASS_PARENT] = cx->core[RT_CORE_OBJECT];
    rt_value does = rt_array_new(cx);
    // (The list is in a slot of the context's before it is filled.)
    cx->core[RT_CORE_CLASS].as.a->items[CLASS_DOES] = does;
    append(cx, does.as.a, cx->core[RT_CORE_ROLE]);
}

rt_value rt_class_new(rt_ctx *cx, const rt_str *name, rt_value parent, int64_t fields, rt_code_fn make, int64_t methods) {
    if (parent.tag != RT_TAG_UNDEF) instance_of(cx, parent);
    rt_value c = class_block(cx, cx->core[RT_CORE_CLASS], name, methods);
    rt_array *a = c.as.a;
    a->items[CLASS_PARENT] = parent.tag == RT_TAG_UNDEF ? cx->core[RT_CORE_OBJECT] : parent;
    a->items[CLASS_FIELDS] = rt_int(fields);
    a->items[CLASS_MAKER] = fn_value(make);
    if (parent.tag != RT_TAG_UNDEF) {
        rt_array *p = parent.as.a;
        for (int64_t k = 0; k < methods && CLASS_TABLE + (uint64_t)k < p->count; k++) a->items[CLASS_TABLE + k] = p->items[CLASS_TABLE + k];
    }
    return c;
}

void rt_class_method(rt_ctx *cx, rt_value cls, int64_t id, rt_code_fn fn) {
    rt_array *a = instance_of(cx, cls);
    if (id < 0 || CLASS_TABLE + (uint64_t)id >= a->count) rt_internal(cx, "a method numbered past its class's table");
    a->items[CLASS_TABLE + id] = fn_value(fn);
}

// A new instance of `cls`, every field undef until the class's fields are
// made, in order (T400). One allocation, the block; the items are storage.
rt_value rt_object_new(rt_ctx *cx, rt_value cls) {
    rt_array *c = instance_of(cx, cls);
    int64_t fields = c->items[CLASS_FIELDS].as.i;
    rt_value o = rt_array_new(cx);
    append(cx, o.as.a, cls);
    for (int64_t k = 0; k < fields; k++) append(cx, o.as.a, rt_undef());
    o.tag = RT_TAG_OBJ;
    return o;
}

// An instance with a representation (step 17c; D339): a reference whose
// block holds its class.
static int repr_instance(rt_value v) {
    return (v.tag == RT_TAG_AREF || v.tag == RT_TAG_HREF || v.tag == RT_TAG_SREF || v.tag == RT_TAG_CODE)
        && !v.as.a->dead && v.as.a->blessed != NULL;
}

// The class of an object, of either kind, as a value; undef for what is
// no object.
static rt_value class_value(rt_value v) {
    if (v.tag == RT_TAG_OBJ) return v.as.a->items[CLASS_OF];
    if (repr_instance(v)) {
        rt_value c;
        c.tag = RT_TAG_OBJ;
        c.as.a = v.as.a->blessed;
        return c;
    }
    return rt_undef();
}

static rt_array *class_of(rt_ctx *cx, rt_value obj) {
    if (repr_instance(obj)) return instance_of(cx, class_value(obj));
    return instance_of(cx, instance_of(cx, obj)->items[CLASS_OF]);
}

// A method call (D172): the function the object's class has for method
// number `id`. undef, anything that is not an object, and an object whose
// class has no such method are faults, where perl dies (17-undef,
// 17-unblessed, 17-missing).
rt_code_fn rt_method(rt_ctx *cx, rt_value v, int64_t id, const char *name) {
    if (v.tag == RT_TAG_UNDEF) rt_fault(cx, UNDEF_OBJECT);
    if (v.tag != RT_TAG_OBJ && !repr_instance(v)) {
        if (!a_scalar(v.tag)) rt_fault(cx, "not a value");
        rt_fault(cx, NOT_OBJECT);
    }
    rt_array *c = class_of(cx, v);
    rt_value f = id >= 0 && CLASS_TABLE + (uint64_t)id < c->count ? c->items[CLASS_TABLE + id] : rt_undef();
    if (f.tag != RT_TAG_FN) {
        char what[600];
        const rt_str *cls = c->items[CLASS_NAME].as.s;
        snprintf(what, sizeof what, "an object of %.*s has no method %.300s", shown(cls, 250), cls->bytes, name);
        rt_fault(cx, what);
    }
    return (rt_code_fn)(uintptr_t)f.as.bits;
}

// `__CLASS__->new` (D173): the constructor of the object's own class.
rt_code_fn rt_class_maker(rt_ctx *cx, rt_value obj) {
    rt_value f = class_of(cx, obj)->items[CLASS_MAKER];
    if (f.tag != RT_TAG_FN) rt_internal(cx, "a class with no constructor");
    return (rt_code_fn)(uintptr_t)f.as.bits;
}

// `__CLASS__`, and what `ref` and `blessed` give of an object: its class's
// name, a constant of the generated code's.
rt_value rt_class_name(rt_ctx *cx, rt_value obj) {
    return class_of(cx, obj)->items[CLASS_NAME];
}

// `EXPR isa NAME`: an object of the class or of one below it; anything
// else is false, as perl has it (17-isa).
rt_value rt_isa(rt_ctx *cx, rt_value v, rt_value cls) {
    if (!a_scalar(v.tag)) rt_fault(cx, "not a value");
    rt_value of = class_value(v);
    if (of.tag != RT_TAG_OBJ) return rt_bool(0);
    rt_array *want = instance_of(cx, cls);
    for (rt_value c = of; c.tag == RT_TAG_OBJ; c = instance_of(cx, c)->items[CLASS_PARENT]) {
        if (c.as.a == want) return rt_bool(1);
    }
    return rt_bool(0);
}

// A role (step 17b): an instance of `Role` (D182) with its name, and
// nothing a program can call. Its code is the classes' that do it, copied
// into each as the program compiled (D332).
rt_value rt_role_new(rt_ctx *cx, const rt_str *name) {
    return class_block(cx, cx->core[RT_CORE_ROLE], name, 0);
}

// One more role a class does, in the list its block holds, made at the
// first. The class and the role are in the caller's slots, and the
// collector moves nothing, so the block outlives the allocation.
void rt_class_does(rt_ctx *cx, rt_value cls, rt_value role) {
    instance_of(cx, role);
    rt_array *a = instance_of(cx, cls);
    if (a->items[CLASS_DOES].tag == RT_TAG_UNDEF) {
        rt_value list = rt_array_new(cx);
        a->items[CLASS_DOES] = list;
    }
    append(cx, a->items[CLASS_DOES].as.a, role);
}

// `EXPR does NAME` (D333): an object whose class, or a parent of it, does
// the role, its roles' roles counted. undef is false, as perl has it; any
// other value is a fault, where the roles perl takes a string for a
// class's name and answers for that class (T805).
rt_value rt_does(rt_ctx *cx, rt_value v, rt_value role) {
    if (!a_scalar(v.tag)) rt_fault(cx, "not a value");
    if (v.tag == RT_TAG_UNDEF) return rt_bool(0);
    rt_value of = class_value(v);
    if (of.tag != RT_TAG_OBJ) rt_fault(cx, "does of what is no object: only an object, or undef, does a role");
    rt_array *want = instance_of(cx, role);
    for (rt_value c = of; c.tag == RT_TAG_OBJ; c = instance_of(cx, c)->items[CLASS_PARENT]) {
        rt_value list = instance_of(cx, c)->items[CLASS_DOES];
        if (list.tag == RT_TAG_UNDEF) continue;
        for (uint64_t k = 0; k < list.as.a->count; k++) {
            if (list.as.a->items[k].as.a == want) return rt_bool(1);
        }
    }
    return rt_bool(0);
}

static const rt_str STR_OBJECT = { 6, 6, "OBJECT", RT_STR_CONSTANT };

// `blessed`: an object's class's name, and undef for anything else.
rt_value rt_blessed(rt_ctx *cx, rt_value v) {
    if (!a_scalar(v.tag)) rt_fault(cx, "not a value");
    return v.tag == RT_TAG_OBJ || repr_instance(v) ? rt_class_name(cx, v) : rt_undef();
}

// `reftype`: what a reference is, OBJECT for an object, and undef for
// what is no reference. A reference to a scalar that holds a reference is
// REF, as `ref` has it (R17-11-ref-ref-object).
rt_value rt_reftype(rt_ctx *cx, rt_value v) {
    if (!a_scalar(v.tag)) rt_fault(cx, "not a value");
    if (v.tag == RT_TAG_OBJ) return rt_string(&STR_OBJECT);
    // An instance with a representation is what its block is (T835):
    // SCALAR, or REF while it holds a reference, ARRAY, HASH or CODE.
    if (rt_ref_tag(v.tag)) return rt_reftype_of(cx, v);
    return rt_undef();
}

// `refaddr` (D324): where what a reference is to lives, as a whole number,
// and undef for what is no reference. The collector never moves what it
// holds, and `==` of two references compares the same pointer, so two
// references give one number exactly when `==` is true of them. The number
// itself is the machine's, as perl's is, and no two runs need agree on it.
rt_value rt_refaddr(rt_ctx *cx, rt_value v) {
    if (!a_scalar(v.tag)) rt_fault(cx, "not a value");
    if (!rt_ref_tag(v.tag)) return rt_undef();
    return rt_int((int64_t)(uintptr_t)v.as.a);
}

// The pairs a constructor was given (D178, D187), looked at before any of
// the construction runs: an odd count, then each name in turn (no
// parameter of the class or a parent, or one given twice), then the first
// required parameter not given. `places[k]` is then where parameter k's
// value is, or NULL. A name is made a string as `.` makes one, on the C
// stack, and compared by its bytes.
void rt_new_args(rt_ctx *cx, const char *cls, int64_t argc, rt_value **argv, rt_value *flat, int64_t count,
                 const rt_str *const *names, const unsigned char *required, rt_value **places) {
    char what[700];
    for (int64_t k = 0; k < count; k++) places[k] = NULL;
    if (argc % 2 != 0) {
        snprintf(what, sizeof what, "an odd number of arguments for %.300s->new: they are names and values by turns", cls);
        rt_fault(cx, what);
    }
    for (int64_t n = 0; n < argc; n += 2) {
        rt_value *key = flat != NULL ? &flat[n] : argv[n];
        scratch number;
        const rt_str *s = to_str(cx, *key, &number);
        int64_t found = -1;
        for (int64_t k = 0; k < count; k++) {
            if (names[k]->len == s->len && memcmp(names[k]->bytes, s->bytes, s->len) == 0) found = k;
        }
        int len = shown(s, 200);
        if (found < 0) {
            snprintf(what, sizeof what, "%.300s->new was given %.*s, which is no parameter of %.300s", cls, len, s->bytes, cls);
            rt_fault(cx, what);
        }
        if (places[found] != NULL) {
            snprintf(what, sizeof what, "%.300s->new was given %.*s twice", cls, len, s->bytes);
            rt_fault(cx, what);
        }
        places[found] = flat != NULL ? &flat[n + 1] : argv[n + 1];
    }
    for (int64_t k = 0; k < count; k++) {
        if (required[k] && places[k] == NULL) {
            snprintf(what, sizeof what, "%.300s->new was not given %.*s, which it needs", cls, (int)names[k]->len, names[k]->bytes);
            rt_fault(cx, what);
        }
    }
}

// An instance with a representation (step 17c; D339, D340, D341): a new
// block of the kind, a copy of what `new` was given, its class its own.
// `SCALAR` takes one value and `CODE` one code reference, held as given
// (the innermost, for an instance of an instance, T837); `ARRAY` any list;
// `HASH` keys and values by turns, each key once, with every hash's faults
// besides. The faults of the count come before anything is made. The
// block is put in `place`, a slot of the caller's, as it is made, so that
// a key the hash allocates leaves it reached; the rest is storage.
void rt_repr_new(rt_ctx *cx, rt_value *place, rt_value cls, int64_t kind, int64_t argc, rt_value **argv, rt_value *flat) {
    rt_array *c = instance_of(cx, cls);
    const rt_str *name = c->items[CLASS_NAME].as.s;
    int len = shown(name, 250);
    char what[700];
#define ARG(n) (flat != NULL ? flat[(n)] : *argv[(n)])
    if ((kind == RT_REPR_SCALAR || kind == RT_REPR_CODE) && argc != 1) {
        snprintf(what, sizeof what, "%.*s->new takes one %s, not %lld (D340)", len, name->bytes,
                 kind == RT_REPR_SCALAR ? "value, its SCALAR's" : "code reference, its CODE's", (long long)argc);
        rt_fault(cx, what);
    }
    if (kind == RT_REPR_CODE && ARG(0).tag != RT_TAG_CODE) {
        snprintf(what, sizeof what, "%.*s->new takes a code reference, its CODE's (D340)", len, name->bytes);
        rt_fault(cx, what);
    }
    if (kind == RT_REPR_HASH && argc % 2 != 0) {
        snprintf(what, sizeof what, "an odd number of arguments for %.*s->new: a HASH's are keys and values by turns (D340)", len, name->bytes);
        rt_fault(cx, what);
    }
    rt_value b = rt_array_new(cx);
    b.as.a->blessed = c;
    switch (kind) {
    case RT_REPR_SCALAR: b.tag = RT_TAG_SREF; break;
    case RT_REPR_ARRAY: b.tag = RT_TAG_AREF; break;
    case RT_REPR_HASH: b.tag = RT_TAG_HREF; break;
    case RT_REPR_CODE: b.tag = RT_TAG_CODE; break;
    default: rt_internal(cx, "a representation that is none of the four");
    }
    *place = b;
    if (kind == RT_REPR_CODE) {
        rt_value code = ARG(0);
        if (code.as.a->blessed != NULL && code.as.a->count == 1 && code.as.a->items[0].tag == RT_TAG_CODE) code = code.as.a->items[0];
        append(cx, b.as.a, code);
        return;
    }
    if (kind == RT_REPR_HASH) {
        rt_value h = b;
        h.tag = RT_TAG_HASH;
        for (int64_t n = 0; n + 1 < argc; n += 2) {
            scratch number;
            const rt_str *key = to_str(cx, ARG(n), &number);
            if (hash_find(cx, h.as.a, key) >= 0) {
                snprintf(what, sizeof what, "%.*s->new was given the key %.*s twice (D340)", len, name->bytes, shown(key, 200), key->bytes);
                rt_fault(cx, what);
            }
            int64_t pair = hash_make(cx, h, ARG(n));
            h.as.a->items[2 * pair + 1] = scalar(cx, ARG(n + 1));
        }
        return;
    }
    for (int64_t n = 0; n < argc; n++) append(cx, b.as.a, scalar(cx, ARG(n)));
#undef ARG
}

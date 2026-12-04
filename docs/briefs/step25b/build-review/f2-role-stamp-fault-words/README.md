GAP (D380, LANGUAGE.md "Arrays and hashes"): a container whose element
type is a role, given what is no object, faults in rt_does's words and
not the stamp's:

    $ ./rolenon 1
    fault: does of what is no object: only an object, or undef, does a role at rolenon.pl line 10.

D380: "a fault at a store names the container's type and what was given".
stamp_takes (runtime/rt.c) calls rt_does for holds_how 2, and rt_does
faults for a value that is no object before stamp_fault is reached. (A
typed scalar, `my Named $x = $s`, argument 3, says the same: type_holds in
runtime/type.c, step 25a.)

And the knob's own report is lost the same way: with the copy of the
runtime of f1 (no `held` in rt_elem_put), roleknob.pl under
CURLY_TYPE_CHECK_ALL=1 prints "stored" and then
`fault: does of what is no object: only an object, or undef, does a role at roleknob.pl line 10.`,
exit 1, where D380 has `internal:` and exit 2: `kept` reaches rt_does too.

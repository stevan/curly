GAP (D380): under CURLY_TYPE_CHECK_ALL seven shapes of read of a stamped
container are not held to the stamp, so a store that misses `held` is not
shown by them. D380: "each read of an element of a stamped container is
tested against the stamp too".

Not `kept`: rt_list_add_hslice and rt_helem_strict and rt_hash_delete (and
so rt_hash_delete_slice) in runtime/hash.c; rt_list_add_slice and
rt_splice's removed values in runtime/rt.c.

Shown with a copy of the runtime (never the repository's) in which
rt_elem_put and rt_helem_put had their `held` removed; `knob.pl N` under
the knob, N = 1..30. 1 to 7 (a hash slice, delete, an element of a hash
in a foreach's and a map's list, an array slice, splice, a delete slice),
15 and 16 (a slice in join and sort), 26 and 27 (a slice through a
reference) print the Str out of the Int container and say nothing; the
rest give `internal:` (30 reads no value).

    mkdir /tmp/mut && cp -r bin compiler runtime package.json /tmp/mut/
    # remove `held(cx, h, v);` from rt_helem_put and `held(cx, a, v);` from rt_elem_put
    cd /tmp/mut && node bin/curlyc.ts -o knob knob.pl
    for n in $(seq 1 30); do CURLY_TYPE_CHECK_ALL=1 ./knob $n; done

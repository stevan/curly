# T895, T914: the captures between the fields, undef for a group that took no part; trailing empty values go, captures too, unless a limit is given.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split /(,)/, "a,b");
say show(split /(-)|(\+)/, "a-b+c");
say show(split /(,)(x)?/, "a,b,");
say show(split /(x)/, "x");
say show(split /(x)/, "x", -1);
say show(split /,(a*)/, "x,");
say show(split /,()/, "a,b,");
say show(split /(,)()/, "a,");
say show(split /(,)/, "a,b,", -1);
say show(split /(a)|b/, "xaybz");

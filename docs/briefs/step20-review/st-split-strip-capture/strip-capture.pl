use v5.42;
# With no limit, perl strips every trailing value that is empty or undef,
# a group's capture as well as a field (pp_split: SvCUR(TOPs) == 0).
# The proposal: "trailing empty fields go, and any undef among them".
sub show(@l) { scalar(@l) . ":" . join "|", map { defined ? "[$_]" : "u" } @l }
say show(split /,(a*)/, "x,");          # perl: 1:[x]
say show(split /(,)()/, "a,");          # perl: 2:[a]|[,]
say show(split /,()/, "a,b,");          # perl: 3:[a]|[]|[b]
say show(split /,(a*)/, "x,,");         # perl: 1:[x]

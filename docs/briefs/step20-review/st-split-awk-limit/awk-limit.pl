use v5.42;
# Awk's way drops the leading blanks before the limit is counted, and a
# string of blanks has no fields, whatever the limit.
sub show(@l) { scalar(@l) . ":" . join "|", map { "[$_]" } @l }
say show(split ' ', "  a b ", 1);       # perl: 1:[a b ]
say show(split ' ', "   ", 1);          # perl: 0:
say show(split ' ', "   ", -1);         # perl: 0:
say show(split /\s+/, "  a b ", 1);     # perl: 1:[  a b ]

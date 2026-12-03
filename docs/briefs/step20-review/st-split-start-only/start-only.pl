use v5.42;
# perl reads a pattern as /^/m when its compiled program is ^ and the end
# (regcomp.c, RXf_START_ONLY): `(?:^)`, `(?:(?:^))`, and `^` with blanks
# and a comment under /x. Step 19 takes each of them as a pattern.
sub show(@l) { scalar(@l) . ":" . join "|", map { s/\n/\\n/gr } @l }
my $s = "a\nb\nc";
say show(split /(?:^)/, $s);            # perl: 3:a\n|b\n|c
say show(split /(?:(?:^))/, $s);        # perl: 3:a\n|b\n|c
say show(split m{ (?: ^ ) }x, $s);      # perl: 3:a\n|b\n|c
say show(split /^ # a line's start
/x, $s);                                # perl: 3:a\n|b\n|c
say show(split /(^)/, $s);              # perl: 1:a\nb\nc
say show(split /^|^/, $s);              # perl: 1:a\nb\nc

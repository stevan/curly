use v5.42;
# Where one value is wanted perl 5.42 counts a trailing group that a
# quantifier allowing none left unset as if it held something: in scalar
# context pp_split tests `m - s == 0` on the group's offsets, and after the
# group was tried and given back its start is stale and its end -1. Where a
# list is wanted the same group is undef, and stripped. The two disagree.
my $n = split /(\d)?\d/, "x1";
my @f = split /(\d)?\d/, "x1";
say "$n ", scalar(@f);                  # perl: 2 1
$n = split /(a)?./, "a";
@f = split /(a)?./, "a";
say "$n ", scalar(@f);                  # perl: 2 0
say "true" if split /(a)?./, "a";       # perl: true
say "false" unless my @g = split /(a)?./, "a";   # perl: false

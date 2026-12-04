# kind: fault
# @ARGV has no stamp (D377).
use v5.42;
say "before";
my ArrayRef[Str] $args = \@ARGV;
say "after";

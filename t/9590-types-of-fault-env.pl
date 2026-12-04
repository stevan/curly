# kind: fault
# %ENV has no stamp (D377).
use v5.42;
say "before";
my HashRef[Str] $env = \%ENV;
say "after";

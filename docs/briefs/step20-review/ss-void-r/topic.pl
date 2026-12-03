use v5.42;
# The same on $_, the only s/// the rules let stand in a loop over a list.
for ("abc") { s/a/X/r; say }

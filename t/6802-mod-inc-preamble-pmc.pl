# kind: refused
# inc: t/6802-mod-inc-preamble-pmc.lib
# perl runs the program's strict.pmc for its own strict.pm (T877).
use v5.42;
say 1;

# kind: refused
# inc: t/6787-mod-inc-preamble-file.lib
# perl loads the program's open.pm for its own (T868).
use v5.42;
say 1;

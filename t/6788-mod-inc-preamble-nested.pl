# kind: refused
# inc: t/6788-mod-inc-preamble-nested.lib
# perl loads the program's warnings/register.pm for its own (T868).
use v5.42;
say 1;

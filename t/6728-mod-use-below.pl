# kind: refused
# inc: t/6728-mod-use-below.lib
# perl loads M before the first statement (T849).
use v5.42;
say "first";
use M;

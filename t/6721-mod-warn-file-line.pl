# kind: warns
# inc: t/6721-mod-warn-file-line.lib
# T856: a warn at a module's top level names the module's file.
use v5.42;
use In;
warn "main";

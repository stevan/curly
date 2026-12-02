# inc: t/6704-mod-own-below.lib
# A module's statements call its own subs and classes, written below them; a sub reads a my not yet run.
use v5.42;
use experimental 'class';
use Early;
say Early::k();

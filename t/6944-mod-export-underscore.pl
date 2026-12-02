# kind: refused
# inc: t/6944-mod-export-underscore.lib
# T888: the sub is main's, U has no import, and perl warns: Attempt to call undefined import method with arguments ("_") via package "U".
use v5.42;
use U qw(_);
say _(1);

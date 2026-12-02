# kind: refused
# inc: t/6733-mod-use-missing.lib
# perl dies (T847): Can't locate Nope.pm in @INC.
use v5.42;
use M;
use Nope;

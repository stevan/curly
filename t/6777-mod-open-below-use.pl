# kind: refused
# inc: t/6777-mod-open-below-use.lib
# perl runs M's statements before the layer is on (T862).
use v5.42;
use M;
use open ':std', ':encoding(UTF-8)';

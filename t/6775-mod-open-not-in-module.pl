# kind: refused
# inc: t/6775-mod-open-not-in-module.lib
# perl prints a module's character past ASCII as one byte, or the main file's as two (T862).
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
use M;

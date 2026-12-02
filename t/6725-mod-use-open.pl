# inc: t/6725-mod-use-open.lib
# D345, T862: use open in every file, above its first use of a module.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
use Loud;
say "main: é";

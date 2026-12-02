# inc: t/6701-mod-diamond.lib
# A diamond: D is run once, before B and C, which are before A.
use v5.42;
use A;
say "main";
say A::names();

# inc: t/6708-mod-package-block-in-module.lib
# A module with its package line and a block of another package; the main file names both.
use v5.42;
use Shape;
say Shape::area(2, 3);
say Shape::Util::double(4);

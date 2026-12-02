# kind: refused
# inc: t/6729-mod-use-in-block.lib
# perl loads M though the block never runs (T849).
use v5.42;
if (0) {
    use M;
}

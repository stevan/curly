# kind: refused
# inc: t/6934-mod-import-not-passed-on.lib
# perl dies as it runs: Undefined subroutine &main::ok called; an import is its file's alone.
use v5.42;
use Check qw(check);
check(1);
ok(1, "not mine");

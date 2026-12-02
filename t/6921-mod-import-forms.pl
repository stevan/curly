# inc: t/6921-mod-import-forms.lib
# D350: the list as qw, as strings, in brackets, twice over, and an empty one.
use v5.42;
use Test ('ok', "is");
use Test qw(ok ok);
use Test 'ok';
use Test 'ok', 'is',;
use Test ();
use Test;
use Test qw();
ok(1, "forms");
is(2, 2, "is");

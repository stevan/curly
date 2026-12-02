# inc: t/6932-mod-import-reader-same-name.lib
# T881: a :reader of an import's name is the class's method, and the import the bare call.
use v5.42;
use experimental 'class';
use Test qw(ok);
class K {
    field $ok :param :reader;
    method m {
        return ok($ok, "the field is true");
    }
}
my $k = K->new(ok => 1);
$k->m;
say $k->ok;

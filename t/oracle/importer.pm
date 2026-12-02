# The referee of imports (step 18d, D350): a variation of grey-static's
# importer.pm, loaded by the oracle with -Mimporter for a test that has a
# sub marked :export. Stock perl has no such attribute (`Invalid CODE
# attribute: export`); this gives it one, and makes `use Name qw(a b);` of
# a package that has such subs a lexical import of them.
#
#   sub ok :export (...) { }      recorded under its package and name, and
#                                 the package given an `import`
#   use Test qw(ok is);           perl calls Test->import('ok', 'is'), which
#                                 is builtin::export_lexically of the two
#
# It loads nothing with a capital in its name as the program compiles: the
# program's own -I directories come before perl's in @INC, and a module of
# the program's called B would be the one found (the review of 18d, T889).
use v5.42;
use experimental qw(builtin);
use builtin qw[ export_lexically load_module ];
use attributes ();
package importer {
    my %EXPORT;
    # perl warns when an import masks another of its name, `"state"
    # subroutine &ok masks earlier declaration in same scope`: quiet here,
    # as in grey-static's, so that a name listed twice says nothing. The
    # language refuses the cases where the two differ (D350).
    my sub export_from ($from, @imports) {
        no warnings 'shadow';
        for (@imports) {
            die "\"$_\" is not exported by $from\n" unless $EXPORT{$from}{$_};
        }
        export_lexically( map { ("&$_" => $EXPORT{$from}{$_}) } @imports ) if @imports;
    }
    # The name a sub has in its package: the entry of the package's table
    # that holds it, a glob or the sub itself.
    my sub name_of ($pkg, $code) {
        no strict 'refs';
        my $stash = \%{"${pkg}::"};
        for my $name (keys %$stash) {
            my $entry = $stash->{$name};
            my $held = ref $entry eq 'CODE' ? $entry : ref \$entry eq 'GLOB' ? *{$entry}{CODE} : undef;
            return $name if defined $held && $held == $code;
        }
        die "importer: a sub marked :export has no name in package $pkg\n";
    }
    # `export` is taken out before attributes.pm sees it, which would warn
    # `CODE package attribute may clash with future reserved word: export`
    # of a lowercase attribute that a package handles for itself.
    my $attrs = \&attributes::import;
    no warnings 'redefine';
    *attributes::import = sub {
        my ($class, $pkg, $ref, @attrs) = @_;
        if (ref $ref eq 'CODE' && grep { $_ eq 'export' } @attrs) {
            $EXPORT{$pkg}{ name_of($pkg, $ref) } = $ref;
            no strict 'refs';
            *{"${pkg}::import"} = sub ($from, @imports) { export_from($from, @imports) }
                unless defined &{"${pkg}::import"};
            @attrs = grep { $_ ne 'export' } @attrs;
            return unless @attrs;
        }
        @_ = ($class, $pkg, $ref, @attrs);
        goto &$attrs;
    };
    # grey-static's own spelling, `use importer 'Name' => qw(a b);`, which
    # the language does not have (D350.1).
    sub import ($, $from = undef, @imports) {
        return unless defined $from;
        load_module($from);
        export_from($from, @imports);
    }
}
1;

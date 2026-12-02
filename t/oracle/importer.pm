use v5.42;
use experimental qw(builtin);
use builtin qw[ export_lexically load_module ];
use attributes ();
package importer {
    my %EXPORT;
    my sub export_from ($from, @imports) {
        no warnings 'shadow';
        for (@imports) {
            die "\"$_\" is not exported by $from\n" unless $EXPORT{$from}{$_};
        }
        export_lexically( map { ("&$_" => $EXPORT{$from}{$_}) } @imports ) if @imports;
    }
    my $attrs = \&attributes::import;
    no warnings 'redefine';
    *attributes::import = sub {
        my ($class, $pkg, $ref, @attrs) = @_;
        if (ref $ref eq 'CODE' && grep { $_ eq 'export' } @attrs) {
            require B;
            my $name = B::svref_2object($ref)->GV->NAME;
            $EXPORT{$pkg}{$name} = $ref;
            no strict 'refs';
            *{"${pkg}::import"} = sub ($from, @imports) { export_from($from, @imports) }
                unless defined &{"${pkg}::import"};
            @attrs = grep { $_ ne 'export' } @attrs;
            return unless @attrs;
        }
        @_ = ($class, $pkg, $ref, @attrs);
        goto &$attrs;
    };
    sub import ($, $from = undef, @imports) {
        return unless defined $from;
        load_module($from);
        export_from($from, @imports);
    }
}
1;

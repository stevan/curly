# grey-static's streams: a lazy pipeline of sources and operations, from
# stevan/grey-static (a2f7ad5), lib/grey/static/stream/, every class but
# the three that want the concurrency classes (Throttle, Debounce,
# Timeout), with the functional classes they are made of
# (examples/grey-functional.pl has those and their tests), and the tests,
# t/grey/static/02-stream/, as a program that prints what each test
# compared. The classes are as written but for the bends (D8), each marked
# "bend:" and recorded in examples/BENDS.md; one file, so no use lines
# (step 18), and the Error class is the port's own.
use v5.42;
use experimental 'class';

# ---- functional/, as examples/grey-functional.pl has them

# bend: grey::static::error's Error class is not ported (Stevan: not
# wanted); the port's own has the one class method the classes call
class Error {
    sub throw ($class, %opts) { die "$opts{message}: $opts{hint}\n" }
}

class Supplier {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Supplier",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method get { return $f->(); }
}

class Function {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Function",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method apply ($t) { return $f->($t); }

    method curry    ($t) { Supplier ->new( f => sub      { return $f->($t) } ) }
    method compose  ($g) { __CLASS__->new( f => sub ($t) { return $f->($g->apply($t)) } ) }
    method and_then ($g) { __CLASS__->new( f => sub ($t) { return $g->apply($f->($t)) } ) }
}

class BiFunction {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for BiFunction",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method apply ($t, $u) { return $f->($t, $u); }

    method curry    ($t) { Function ->new( f => sub ($u)     { return $f->($t, $u) } ) }
    method rcurry   ($u) { Function ->new( f => sub ($t)     { return $f->($t, $u) } ) }
    method and_then ($g) { __CLASS__->new( f => sub ($t, $u) { return $g->apply($f->($t, $u)) } ) }
}

class Predicate {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Predicate",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method test ($t) { return (!!$f->($t)); }

    method not      { __CLASS__->new( f => sub ($t) { return !(!!$f->($t)) } ) }
    method and ($p) { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) && (!!$p->test($t)) } ) }
    method or  ($p) { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) || (!!$p->test($t)) } ) }
}

class Consumer {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Consumer",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method accept($t) { $f->($t); return }

    method and_then ($g) {
        __CLASS__->new( f => sub ($t) { $f->($t); $g->accept($t); return } )
    }
}

class BiConsumer {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for BiConsumer",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method accept($t, $u) { $f->($t, $u); return }

    method and_then ($g) {
        __CLASS__->new( f => sub ($t, $u) { $f->($t, $u); $g->accept($t, $u); return } )
    }
}

# ---- Stream/Source.pm

class Stream::Source {
    method     next { ... }
    method has_next { ... }
}

# ---- Stream/Operation.pm

class Stream::Operation {}

class Stream::Operation::Node :isa(Stream::Operation) {
    method     next { ... }
    method has_next { ... }
}

class Stream::Operation::Terminal :isa(Stream::Operation) {
    method apply { ... }
}

# ---- Stream/Source/FromArray.pm

class Stream::Source::FromArray :isa(Stream::Source) {
    field $array :param :reader;
    field $index = 0;

    ADJUST {
        Error->throw(
            message => "Invalid 'array' parameter for Stream::Source::FromArray",
            hint => "Expected an ARRAY reference, got: " . (ref($array) || 'scalar')
        ) unless ref($array) eq 'ARRAY';
    }

    method     next { $array->[$index++]  }
    method has_next { $index < scalar $array->@* }
}

# ---- Stream/Source/FromArray/OfStreams.pm

class Stream::Source::FromArray::OfStreams :isa(Stream::Source) {
    field $sources :param;

    field $index = 0;

    method next { $sources->[$index]->next }

    method has_next {
        until ($sources->[$index]->has_next) {
            return false if ++$index > $#{$sources};
        }
        return true;
    }
}

# ---- Stream/Source/FromIterator.pm

class Stream::Source::FromIterator :isa(Stream::Source) {
    field $seed     :param;
    field $next     :param;
    field $has_next :param;

    field $current;
    ADJUST {
        # bend: blessed($next) && $next->can('apply'), and ->can('test') below (T416)
        Error->throw(
            message => "Invalid 'next' parameter for Stream::Source::FromIterator",
            hint => "Expected a Function object or CODE reference"
        ) unless ($next isa Function) || ref($next) eq 'CODE';

        if (defined $has_next) {
            Error->throw(
                message => "Invalid 'has_next' parameter for Stream::Source::FromIterator",
                hint => "Expected a Predicate object or CODE reference"
            ) unless ($has_next isa Predicate) || ref($has_next) eq 'CODE';
        }
        $current = $seed;
    }

    method     next { $current = $next->apply($current) }
    method has_next {
        return true unless defined $has_next;
        return $has_next->test($current);
    }
}

# ---- Stream/Source/FromRange.pm

class Stream::Source::FromRange :isa(Stream::Source) {
    field $start :param :reader;
    field $end   :param :reader;
    field $step  :param :reader = 1;

    field $current;
    ADJUST {
        Error->throw(
            message => "Invalid 'start' parameter for Stream::Source::FromRange",
            hint => "Expected a number, got: " . (defined $start ? "'$start'" : "undef")
        ) unless defined $start && $start =~ /^-?\d+(?:\.\d+)?$/;

        Error->throw(
            message => "Invalid 'end' parameter for Stream::Source::FromRange",
            hint => "Expected a number, got: " . (defined $end ? "'$end'" : "undef")
        ) unless defined $end && $end =~ /^-?\d+(?:\.\d+)?$/;

        Error->throw(
            message => "Invalid 'step' parameter for Stream::Source::FromRange",
            hint => "Step must be a non-zero number, got: " . (defined $step ? "'$step'" : "undef")
        ) unless defined $step && $step =~ /^-?\d+(?:\.\d+)?$/ && $step != 0;

        $current = $start;
    }

    method next {
        my $next = $current;
        $current += $step;
        return $next;
    }

    method has_next { $current <= $end }
}

# ---- Stream/Source/FromSupplier.pm

class Stream::Source::FromSupplier :isa(Stream::Source) {
    field $supplier :param :reader;

    method next { $supplier->get }
    method has_next { true }
}

# ---- Stream/Operation/Buffered.pm

class Stream::Operation::Buffered :isa(Stream::Operation::Node) {
    field $source :param;

    field @buffer    :reader;
    field $buffering :reader = false;

    field @replay;

    method start_buffering { $buffering = true  }
    method stop_buffering  { $buffering = false }

    method clear_buffer { @buffer = () }
    method flush_buffer {
        my @temp = @buffer;
        $self->clear_buffer;
        return @temp;
    }

    method rewind { @replay = $self->flush_buffer }

    method next {
        return shift @replay if @replay;

        my $val = $source->next;
        push @buffer => $val if $buffering;
        return $val;
    }

    method has_next {
        @replay || $source->has_next
    }
}

# ---- Stream/Operation/Collect.pm

class Stream::Operation::Collect :isa(Stream::Operation::Terminal) {
    field $source      :param;
    field $accumulator :param;

    method apply {
        while ($source->has_next) {
            my $next = $source->next;
            $accumulator->accept($next);
        }
        return $accumulator->result;
    }
}

# ---- Stream/Operation/Every.pm

class Stream::Operation::Every :isa(Stream::Operation::Node) {
    field $source :param :reader;
    field $stride :param :reader;
    field $event  :param :reader;

    field $seen = -1;

    method next {
        my $next = $source->next;
        if (++$seen >= $stride) {
            $event->accept($next);
            $seen = 0;
        }
        return $next;
    }

    method has_next { $source->has_next }
}

# ---- Stream/Operation/FlatMap.pm

class Stream::Operation::FlatMap :isa(Stream::Operation::Node) {
    field $source :param :reader;
    field $mapper :param :reader;

    field $current;
    field $next;

    method next { $next }

    method has_next {
        # bend: $self->_populate_current or return false if not defined $current; (D260)
        if (not defined $current) {
            return false unless $self->_populate_current;
        }
        while (true) {
            if ($current->has_next) {
                $next = $current->next;
                return true;
            }
            else {
                $self->_populate_current
                    or return false;
            }
        }
    }

    method _populate_current {
        if ($source->has_next) {
            my $x = $source->next;
            my $s = $mapper->apply( $x );
            $current = $s->source;
            return true;
        }
        else {
            return false;
        }
    }
}

# ---- Stream/Operation/Flatten.pm

class Stream::Operation::Flatten :isa(Stream::Operation::Node) {
    field $source  :param;
    field $flatten :param;

    field $next;
    field @stack;

    method next { shift @stack }

    method has_next {
        return true if @stack;
        while ($source->has_next) {
            push @stack => $flatten->apply( $source->next );
            return true if @stack;
        }
        return false;
    }
}

# ---- Stream/Operation/ForEach.pm

class Stream::Operation::ForEach :isa(Stream::Operation::Terminal) {
    field $source   :param;
    field $consumer :param;

    method apply {

        while ($source->has_next) {
            $consumer->accept($source->next);
        }
        return;
    }
}

# ---- Stream/Operation/Gather.pm

class Stream::Operation::Gather :isa(Stream::Operation::Node) {
    field $source :param;
    field $init   :param;
    field $reduce :param;
    field $finish :param = undef;

    field $acc;
    field $next;

    ADJUST {
        $acc = $init->get;
    }

    method next { $finish ? $finish->apply($next) : $next }

    method has_next {
        $next = undef;

        my $seen = 0;
        while ($source->has_next) {
            $seen++;
            my $candidate = $source->next;
            if ( $reduce->apply($candidate, $acc) ) {
                $next = $acc;
                $acc  = $init->get;
                return true;
            }
        }
        if (!(defined $next) && $seen != 0) {
            $next = $acc;
            return true;
        }
        return false;
    }
}

# ---- Stream/Operation/Grep.pm

class Stream::Operation::Grep :isa(Stream::Operation::Node) {
    field $source    :param;
    field $predicate :param;

    field $next;

    method next { $next }

    method has_next {
        return false unless $source->has_next;
        $next = $source->next;
        until ($predicate->test($next)) {
            return false unless $source->has_next;
            $next = $source->next;
        }
        return true;
    }
}

# ---- Stream/Operation/Map.pm

class Stream::Operation::Map :isa(Stream::Operation::Node) {
    field $source :param;
    field $mapper :param;

    method next     { $mapper->apply( $source->next ) }
    method has_next { $source->has_next }
}

# ---- Stream/Operation/Match.pm

class Stream::Operation::Match :isa(Stream::Operation::Terminal) {
    field $matcher  :param :reader;
    field $source   :param :reader;

    method apply {
        my $current = $matcher;
        while ($source->has_next) {
            my $op = $source->next;

            if ($current->is_match($op)) {
                if ($current->has_next) {
                    $current = $current->next;
                }
                else {
                    return $current->match_found($op);
                }
            }
            else {
                last;
            }
        }
        return;
    }
}

# ---- Stream/Operation/Peek.pm

class Stream::Operation::Peek :isa(Stream::Operation::Node) {
    field $source   :param;
    field $consumer :param;

    method next {
        my $val = $source->next;
        $consumer->accept( $val );
        return $val;
    }

    method has_next { $source->has_next }
}

# ---- Stream/Operation/Recurse.pm

class Stream::Operation::Recurse :isa(Stream::Operation::Node) {
    field $source      :param :reader;
    field $can_recurse :param :reader;
    field $recurse     :param :reader;

    field $next;
    field @stack;

    ADJUST {
        push @stack => $source;
    }

    method next { $next }

    method has_next {
        while (@stack) {
            if ($stack[-1]->has_next) {
                my $candidate = $stack[-1]->next;
                if ( $can_recurse->test( $candidate ) ) {
                    push @stack => $recurse->apply($candidate);
                }

                $next = $candidate;
                return true;
            }
            else {
                pop @stack;
                next;
            }
        }
        return false;
    }

}

# ---- Stream/Operation/Reduce.pm

class Stream::Operation::Reduce :isa(Stream::Operation::Terminal) {
    field $source  :param;
    field $initial :param;
    field $reducer :param;

    method apply {
        my $acc = $initial;
        while ($source->has_next) {
            $acc = $reducer->apply($source->next, $acc);
        }
        return $acc;
    }
}

# ---- Stream/Operation/Take.pm

class Stream::Operation::Take :isa(Stream::Operation::Node) {
    field $source :param;
    field $amount :param;

    field $taken = 0;
    field $next = undef;

    method next { $next }

    method has_next {
        return false if $taken >= $amount;
        return false unless $source->has_next;
        $next = $source->next;
        $taken++;
        return true;
    }
}

# ---- Stream/Operation/TakeUntil.pm

class Stream::Operation::TakeUntil :isa(Stream::Operation::Node) {
    field $source    :param;
    field $predicate :param;

    field $done = false;
    field $next = undef;

    method next { $next }

    method has_next {
        return false if $done || !$source->has_next;
        $next = $source->next;
        $done = $predicate->test($next);
        return true;
    }
}

# ---- Stream/Operation/When.pm

class Stream::Operation::When :isa(Stream::Operation::Node) {
    field $source    :param;
    field $consumer  :param;
    field $predicate :param;

    method next {
        my $val = $source->next;
        $consumer->accept( $val ) if $predicate->test( $val );
        return $val;
    }

    method has_next { $source->has_next }
}

# ---- Stream/Match.pm

class Stream::Match {
    field $predicate :param :reader;

    field $next      :param = undef;
    field $skippable :param = false;
    field $on_match  :param = undef;

    field $was_skipped = false;

    method set_next ($n) { $next = $n }

    method has_next {
        return false unless defined $next;
        return $next->has_next if $was_skipped;
        return true;
    }

    method next {
        if ($was_skipped) {
            $was_skipped = false;
            return $next->next;
        }
        return $next;
    }

    method match_found ($op) { $on_match ? $on_match->apply($op) : $op }

    method matches ($op) { $predicate->test($op) }

    method is_match ($op) {
        return true  if $self->matches($op);
        return false unless $next;
        if ($skippable) {
            if ($next->is_match($op)) {
                $was_skipped = true;
                return true;
            }
        }
        return false;
    }
}

# ---- Stream/Match/Builder.pm

class Stream::Match::Builder {
    field $match_root;
    field $current_match;

    method build_matcher (%opts) {
        $opts{on_match} = Function->new( f => $opts{on_match} )
            unless blessed $opts{on_match};

        $opts{predicate} = Predicate->new( f => $opts{predicate} )
            unless blessed $opts{predicate};

        # bend, the tests' own: the oracle reads a whole hash passed whole as an
        # order shown (t/checks.py, hash_order_shown), so its pairs are sorted
        return Stream::Match->new( map { ($_ => $opts{$_}) } sort keys %opts );
    }

    method build { $match_root }

    # bend: each die on one line, as it was over two (D150)
    method starts_with (%opts) {
        die "Cannot call 'starts_with' twice" if defined $match_root;
        $match_root    = $self->build_matcher(map { ($_ => $opts{$_}) } sort keys %opts);
        $current_match = $match_root;
        $self;
    }

    method followed_by(%opts) {
        die "Cannot call 'followed_by' without calling 'starts_with' first" unless defined $current_match;
        $current_match->set_next( $self->build_matcher(map { ($_ => $opts{$_}) } sort keys %opts) );
        $current_match = $current_match->next;
        $self;
    }

    method matches_on (%opts) {
        die "Cannot call 'matches_on' without calling 'starts_with' first" unless defined $current_match;
        $current_match->set_next( $self->build_matcher(map { ($_ => $opts{$_}) } sort keys %opts) );
        $current_match = $current_match->next;
        $self;
    }
}

# ---- Stream/Collectors.pm

# bend: package Stream::Collectors, two subs called as class methods, is a
# class (package, step 18; class methods, D323)
class Stream::Collectors {

    sub ToList { Stream::Collectors::Accumulator->new }

    sub JoinWith($, $sep='') {
        Stream::Collectors::Accumulator->new(
            finisher => sub (@acc) { join $sep, @acc }
        )
    }

}

class Stream::Collectors::Accumulator {
    field $finisher :param = undef;
    field @acc;

    method accept ($arg) { push @acc => $arg; return; }

    method result { $finisher ? $finisher->( @acc ) : @acc }
}

# ---- Stream.pm

class Stream {
    # bend: flat_map_as, which names its class by a value, is left out (D173),
    # as are throttle, debounce and timeout, which want the concurrency classes
    field $source :param :reader;
    field $prev   :param :reader = undef;

    field $on_open;
    field $on_close;

    method is_head { not defined $prev }

    method has_on_open  { defined $on_open  }
    method has_on_close { defined $on_close }

    method call_on_open  {
        $on_open ->accept( $self );
        return;
    }
    method call_on_close {
        $on_close->accept( $self );
        return;
    }

    method on_open  ($f) {
        $on_open = blessed $f ? $f : Consumer->new( f => $f );
        return $self;
    }
    method on_close ($f) {
        $on_close = blessed $f ? $f : Consumer->new( f => $f );
        return $self;
    }
    sub of ($class, @list) {

        @list = $list[0]->@*
            if scalar @list == 1 && ref $list[0] eq 'ARRAY';
        $class->new(
            source => Stream::Source::FromArray->new( array => \@list )
        )
    }
    sub generate ($class, $f) {

        $class->new(
            source => Stream::Source::FromSupplier->new(
                supplier => blessed $f ? $f : Supplier->new(
                    f => $f
                )
            )
        )
    }
    sub range ($class, $start, $end, $step=1) {

        $class->new(
            source => Stream::Source::FromRange->new(
                start => $start,
                end   => $end,
                step  => $step,
            )
        )
    }
    sub iterate ($class, $seed, @args) {

        my ($next, $has_next);

        if (scalar @args == 1) {
            $next = blessed $args[0] ? $args[0]
                    : Function->new( f => $args[0] );
        }
        else {
            $has_next = blessed $args[0] ? $args[0]
                      : Predicate->new( f => $args[0] );
            $next     = blessed $args[1] ? $args[1]
                      : Function->new( f => $args[1] );
        }

        $class->new(
            source => Stream::Source::FromIterator->new(
                seed     => $seed,
                next     => $next,
                has_next => $has_next,
            )
        )
    }

    # bend: map $_->source, @sources (D85)
    sub concat ($class, @sources) {

        $class->new(
            source => Stream::Source::FromArray::OfStreams->new(
                sources => [ map { $_->source } @sources ]
            )
        )
    }

    # bend: my sub execute ($self, $terminal), called with $self first (my sub, D160)
    my method execute ($terminal) {

        my (@open, @close);

        my $s = $self;
        while (defined $s) {
            unshift @open  => $s if $s->has_on_open;
            push    @close => $s if $s->has_on_close;
            $s = $s->prev;
        }

        return $terminal->apply if !@open && !@close;

        $_->call_on_open foreach @open;
        return $terminal->apply if !@close;

        my @result = $terminal->apply;
        $_->call_on_close foreach @close;

        return @result; # bend: wantarray ? @result : $result[0] (D18)
    }

    method reduce ($init, $f) {
        $self->&execute(Stream::Operation::Reduce->new(
                source  => $source,
                initial => $init,
                reducer => blessed $f ? $f : BiFunction->new(
                    f => $f
                )
            )
        )
    }

    method foreach ($f) {
        $self->&execute(Stream::Operation::ForEach->new(
                source   => $source,
                consumer => blessed $f ? $f : Consumer->new(
                    f => $f
                )
            )
        )
    }

    method collect ($acc) {
        $self->&execute(Stream::Operation::Collect->new(
                source      => $source,
                accumulator => $acc
            )
        )
    }

    method match ($matcher) {
        $self->&execute(Stream::Operation::Match->new(
                source  => $source,
                matcher => $matcher,
            )
        )
    }

    method gather ($init, $reduce, $finish=undef) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Gather->new(
                source => $source,
                init   => blessed $init   ? $init   : Supplier->new( f => $init   ),
                reduce => blessed $reduce ? $reduce : BiFunction->new( f => $reduce ),
                ($finish ?
                    (finish => blessed $finish ? $finish : Function->new( f => $finish ))
                    : ()),
            )
        )
    }

    method flatten ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Flatten->new(
                source  => $source,
                flatten => blessed $f ? $f : Function->new(
                    f => $f
                )
            )
        )
    }

    method flat_map ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::FlatMap->new(
                source => $source,
                mapper => blessed $f ? $f : Function->new(
                    f => $f
                )
            )
        )
    }

    method recurse ($can_recurse, $recurse) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Recurse->new(
                source      => $source,
                can_recurse => blessed $can_recurse ? $can_recurse : Predicate->new( f => $can_recurse ),
                recurse     => blessed $recurse     ? $recurse     : Function ->new( f => $recurse ),
            )
        )
    }

    method every ($stride, $f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Every->new(
                source  => $source,
                stride  => $stride,
                event   => blessed $f ? $f : Consumer->new(
                    f => $f
                )
            )
        )
    }

    method take ($amount) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Take->new(
                source => $source,
                amount => $amount,
            )
        )
    }

    method take_until ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::TakeUntil->new(
                source    => $source,
                predicate => blessed $f ? $f : Predicate->new(
                    f => $f
                )
            )
        )
    }

    method when ($predicate, $f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::When->new(
                source    => $source,
                consumer  => blessed $f ? $f : Consumer->new(
                    f => $f
                ),
                predicate => blessed $predicate
                    ? $predicate
                    : Predicate->new( f => $predicate )
            )
        )
    }

    method map ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Map->new(
                source => $source,
                mapper => blessed $f ? $f : Function->new(
                    f => $f
                )
            )
        )
    }

    method grep ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Grep->new(
                source    => $source,
                predicate => blessed $f ? $f : Predicate->new(
                    f => $f
                )
            )
        )
    }

    method peek ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Peek->new(
                source   => $source,
                consumer => blessed $f ? $f : Consumer->new(
                    f => $f
                )
            )
        )
    }

    method buffered {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Buffered->new( source => $source )
        )
    }

}

# ---- the tests, t/grey/static/02-stream/: each subtest prints what its
# eq_or_diff or is compared. Their bends: state $x in a supplier is a
# variable the closure sees (D160); sub open and sub close, named for
# builtins (D21, T28) and passed as \&open, are code references in
# variables; a class declared inside a subtest is declared at the top
# level, where step 17a has a class stand; $_[0] is a signature (D17); 'a'
# .. 'e' is a list of the letters (D80, T154); the JoinWith collector's
# string is taken by a list assignment, as its result is a list or a
# string (D18)

sub fmt ($x) { return "undef" unless defined $x; return ref $x eq 'ARRAY' ? "[" . join(",", map { fmt($_) } $x->@*) . "]" : $x }
sub show ($name, @xs) { say "$name: ", join(",", map { fmt($_) } @xs) }

class TreeNode {
    field $value    :param :reader;
    field $children :param :reader = [];
}

say "# 001-basic.t";
for my $case (
    [ 'array',    sub { Stream->of( 1 .. 16 ) } ],
    [ 'range',    sub { Stream->range( 1, 16 ) } ],
    [ 'supplier', sub { my $x = 0; Stream->generate(sub { ++$x })->take(16) } ],
    [ 'infinite iterator', sub { Stream->iterate(0, sub ($x) { $x + 1 })->take(16) } ],
    [ 'finite iterator',   sub { Stream->iterate(0, sub ($x) { $x < 16 }, sub ($x) { $x + 1 }) } ],
    [ 'concat',   sub { Stream->concat( Stream->of( 1 .. 16 ), Stream->of( 1 .. 16 ) ) } ],
) {
    my ($name, $make) = $case->@*;
    my (@all, @after_grep, @after_map);
    my @result = $make->()
        ->peek(sub ($x) { push @all => $x })
        ->grep(sub ($x) { ($x % 2) == 0 })
        ->peek(sub ($x) { push @after_grep => $x })
        ->map(sub ($x) { $x * $x })
        ->peek(sub ($x) { push @after_map => $x })
        ->collect( Stream::Collectors->ToList );
    show("$name all", @all);
    show("$name after grep", @after_grep);
    show("$name after map", @after_map);
    show("$name result", @result);
}

say "# 002-basic.t";
show('flatten', Stream->of(map { [0 .. 5] } 0 .. 5)->flatten(sub ($arr) { $arr->@* })->collect( Stream::Collectors->ToList ));
show('flat_map', Stream->of(map { [0 .. 5] } 0 .. 5)->flat_map(sub ($arr) { Stream->of( $arr->@* ) })->collect( Stream::Collectors->ToList ));

say "# 003-basic.t";
{
    my (@opened, @closed);
    my $open  = sub ($s) { push @opened => blessed $s->source };
    my $close = sub ($s) { push @closed => blessed $s->source };
    my @result = Stream->of( 0 .. 10 )      ->on_open($open)->on_close($close)
        ->grep(sub ($i) { ($i % 2) == 0 }) ->on_open($open)->on_close($close)
        ->map(sub ($i) { $i * 2 })         ->on_open($open)->on_close($close)
        ->peek(sub {})                     ->on_open($open)->on_close($close)
        ->collect( Stream::Collectors->ToList );
    show('opened', @opened);
    show('closed', @closed);
    show('result', @result);
}

say "# 004-basic.t";
show('gather', Stream->of( 1 .. 25 )->gather(
    sub { [] },
    sub ($i, $acc) {
        push $acc->@* => $i;
        return true if scalar $acc->@* == 10;
        return false;
    },
)->collect( Stream::Collectors->ToList ));

say "# 005-reduce.t";
show('sum', Stream->of( 1 .. 10 )->reduce(0, sub ($acc, $x) { $acc + $x }));
show('product', Stream->of( 1 .. 5 )->reduce(1, sub ($acc, $x) { $acc * $x }));
show('concatenation', Stream->of( qw(a b c d e) )->reduce('', sub ($x, $acc) { $acc . $x }));
show('max', Stream->of( 3, 7, 2, 9, 1, 5 )->reduce(0, sub ($acc, $x) { $x > $acc ? $x : $acc }));
show('sum with BiFunction', Stream->of( 1 .. 10 )->reduce(0, BiFunction->new( f => sub ($acc, $x) { $acc + $x } )));

say "# 006-foreach.t";
{
    my @collected;
    Stream->of( 1 .. 10 )->foreach(sub ($x) { push @collected => $x });
    show('foreach', @collected);
    @collected = ();
    Stream->of( 1 .. 10 )->grep(sub ($x) { ($x % 2) == 0 })->foreach(sub ($x) { push @collected => $x });
    show('foreach after grep', @collected);
    @collected = ();
    Stream->of( 1 .. 5 )->foreach(Consumer->new( f => sub ($x) { push @collected => $x * 2 } ));
    show('foreach with Consumer', @collected);
    my $sum = 0;
    Stream->of( 1 .. 10 )->foreach(sub ($x) { $sum += $x });
    show('side effect', $sum);
}

say "# 007-take-until.t";
show('take_until > 5', Stream->of( 1 .. 20 )->take_until(sub ($x) { $x > 5 })->collect( Stream::Collectors->ToList ));
show('take_until Predicate', Stream->of( 1 .. 20 )->take_until(Predicate->new( f => sub ($x) { $x > 10 } ))->collect( Stream::Collectors->ToList ));
{
    my $x = 0;
    show('take_until infinite', Stream->generate(sub { ++$x })->take_until(sub ($x) { $x > 5 })->collect( Stream::Collectors->ToList ));
}
show('take_until never', Stream->of( 1 .. 5 )->take_until(sub ($x) { $x > 100 })->collect( Stream::Collectors->ToList ));
show('take_until at once', Stream->of( 1 .. 10 )->take_until(sub ($x) { true })->collect( Stream::Collectors->ToList ));

say "# 008-every.t";
for my $case ([3, [1 .. 10]], [2, [1 .. 10]], [1, [1 .. 5]]) {
    my ($n, $list) = $case->@*;
    my @collected;
    my @result = Stream->of( $list->@* )->every($n, sub ($x) { push @collected => $x })->collect( Stream::Collectors->ToList );
    show("every $n", @collected);
    show("every $n result", @result);
}
{
    my @collected;
    my @result = Stream->of( qw(a b c d e f g h i j) )->every(5, Consumer->new( f => sub ($x) { push @collected => uc($x) } ))->collect( Stream::Collectors->ToList );
    show('every 5 with Consumer', @collected);
    show('every 5 result', @result);
}

say "# 009-when.t";
{
    my @collected;
    my @result = Stream->of( 1 .. 10 )->when(sub ($x) { ($x % 2) == 0 }, sub ($x) { push @collected => $x })->collect( Stream::Collectors->ToList );
    show('when even', @collected);
    show('when result', @result);
    @collected = ();
    @result = Stream->of( 1 .. 10 )->when(
            Predicate->new( f => sub ($x) { $x > 5 } ),
            Consumer->new( f => sub ($x) { push @collected => $x * 2 } )
        )->collect( Stream::Collectors->ToList );
    show('when Predicate and Consumer', @collected);
    my (@evens, @odds);
    @result = Stream->of( 1 .. 10 )
        ->when(sub ($x) { ($x % 2) == 0 }, sub ($x) { push @evens => $x })
        ->when(sub ($x) { ($x % 2) == 1 }, sub ($x) { push @odds => $x })
        ->collect( Stream::Collectors->ToList );
    show('evens', @evens);
    show('odds', @odds);
    @collected = ();
    @result = Stream->of( 1 .. 5 )->when(sub ($x) { $x > 100 }, sub ($x) { push @collected => $x })->collect( Stream::Collectors->ToList );
    show('when never', @collected);
    show('when never result', @result);
}

say "# 010-recurse.t";
{
    my $tree = TreeNode->new(
        value => 1,
        children => [
            TreeNode->new( value => 2, children => [ TreeNode->new(value => 4) ] ),
            TreeNode->new( value => 3, children => [ TreeNode->new(value => 5) ] ),
        ]
    );
    show('tree', Stream->of($tree)
        ->recurse(
            sub ($node) { scalar $node->children->@* > 0 },
            sub ($node) { Stream::Source::FromArray->new( array => $node->children ) }
        )
        ->map(sub ($node) { $node->value })
        ->collect( Stream::Collectors->ToList ));
    my $nested = [ 1, [2, 3], [4, [5, 6]], 7 ];
    my @all_items = Stream->of($nested->@*)
        ->recurse(
            sub ($item) { ref($item) eq 'ARRAY' },
            sub ($item) { Stream::Source::FromArray->new( array => $item ) }
        )
        ->collect( Stream::Collectors->ToList );
    show('nested scalars', grep { !ref($_) } @all_items);
    show('nested arrays', grep { ref($_) eq 'ARRAY' } @all_items);
    show('no recursion', Stream->of(1, 2, 3)->recurse(sub ($x) { 0 }, sub ($x) { Stream::Source::FromArray->new( array => [] ) })->collect( Stream::Collectors->ToList ));
    show('empty', Stream->of()->recurse(sub ($x) { 1 }, sub ($x) { Stream::Source::FromArray->new( array => [] ) })->collect( Stream::Collectors->ToList ));
    show('conditional', Stream->of(4)
        ->recurse(
            sub ($n) { $n % 2 == 0 && $n > 0 },
            sub ($n) { Stream::Source::FromArray->new( array => [ $n - 1, $n - 2 ] ) }
        )
        ->take(10)
        ->collect( Stream::Collectors->ToList ));
}

say "# 011-buffered.t";
{
    my $source = Stream->of( 1 .. 5 )->buffered->source;
    $source->start_buffering;
    my @first_read;
    push @first_read => $source->next while @first_read < 3;
    show('first read', @first_read);
    $source->rewind;
    my @second_read;
    push @second_read => $source->next while @second_read < 3;
    show('second read', @second_read);
    my @remaining;
    push @remaining => $source->next while $source->has_next;
    show('remaining', @remaining);

    $source = Stream->of( 1 .. 5 )->buffered->source;
    $source->start_buffering;
    my $val1 = $source->next;
    my $val2 = $source->next;
    show('values', $val1, $val2);
    show('buffer', $source->buffer);
    $source->clear_buffer;
    show('cleared', $source->buffer);
    show('third', $source->next);
    show('buffer', $source->buffer);

    $source = Stream->of( 1 .. 5 )->buffered->source;
    $source->start_buffering;
    $source->next;
    $source->next;
    show('buffer', $source->buffer);
    $source->stop_buffering;
    $source->next;
    show('after stop', $source->buffer);
}

say "# 012-collectors.t";
show('ToList', Stream->of( 1 .. 5 )->collect( Stream::Collectors->ToList ));
for my $case ([ '', qw(a b c d e) ], [ ', ', 1 .. 5 ], [ ' | ', 'foo', 'bar', 'baz' ], [ ', ' ]) {
    my ($sep, @items) = $case->@*;
    my ($result) = Stream->of( @items )->collect( Stream::Collectors->JoinWith($sep) );
    say "JoinWith '$sep': '$result'";
}
{
    my ($result) = Stream->of( 1 .. 5 )->map(sub ($x) { $x * $x })->collect( Stream::Collectors->JoinWith('-') );
    say "JoinWith with map: '$result'";
}

say "# 013-edge-cases.t";
show('empty', Stream->of()->collect( Stream::Collectors->ToList ));
show('empty through operations', Stream->of()->map(sub ($x) { $x * 2 })->grep(sub ($x) { true })->collect( Stream::Collectors->ToList ));
show('single', Stream->of(42)->collect( Stream::Collectors->ToList ));
show('single through operations', Stream->of(5)->map(sub ($x) { $x * 2 })->grep(sub ($x) { ($x % 2) == 0 })->collect( Stream::Collectors->ToList ));
show('maps', Stream->of( 1 .. 5 )->map(sub ($x) { $x + 1 })->map(sub ($x) { $x * 2 })->map(sub ($x) { $x - 1 })->collect( Stream::Collectors->ToList ));
show('greps', Stream->of( 1 .. 20 )->grep(sub ($x) { ($x % 2) == 0 })->grep(sub ($x) { $x > 5 })->grep(sub ($x) { $x < 15 })->collect( Stream::Collectors->ToList ));
show('grep nothing', Stream->of( 1 .. 10 )->grep(sub ($x) { false })->collect( Stream::Collectors->ToList ));
show('take more', Stream->of( 1 .. 5 )->take(100)->collect( Stream::Collectors->ToList ));
show('take one', Stream->of( 1 .. 10 )->take(1)->collect( Stream::Collectors->ToList ));
show('reduce empty', Stream->of()->reduce(0, sub ($acc, $x) { $acc + $x }));
show('reduce single', Stream->of(42)->reduce(0, sub ($acc, $x) { $acc + $x }));
{
    my $count = 0;
    Stream->of()->foreach(sub ($x) { $count++ });
    show('foreach empty', $count);
}
show('chain', Stream->of( 1 .. 20 )
    ->grep(sub ($x) { ($x % 2) == 0 })
    ->map(sub ($x) { $x * 2 })
    ->grep(sub ($x) { $x > 10 })
    ->map(sub ($x) { $x / 2 })
    ->take(3)
    ->collect( Stream::Collectors->ToList ));

say "# 014-sources.t";
show('range step 2', Stream->range(0, 10, 2)->collect( Stream::Collectors->ToList ));
show('range step 3', Stream->range(1, 10, 3)->collect( Stream::Collectors->ToList ));
show('range single', Stream->range(5, 5)->collect( Stream::Collectors->ToList ));
show('range step 5', Stream->range(0, 20, 5)->collect( Stream::Collectors->ToList ));
show('concat three', Stream->concat( Stream->of( 1 .. 3 ), Stream->of( 4 .. 6 ), Stream->of( 7 .. 9 ) )->collect( Stream::Collectors->ToList ));
show('concat empty', Stream->concat( Stream->of( 1 .. 3 ), Stream->of(), Stream->of( 4 .. 6 ) )->collect( Stream::Collectors->ToList ));
{
    my $x = 6;
    show('concat kinds', Stream->concat(
        Stream->of( 1 .. 3 ),
        Stream->range(4, 6),
        Stream->generate(sub { ++$x })->take(3)
    )->collect( Stream::Collectors->ToList ));
    my $y = 0;
    show('generate', Stream->generate(sub { ++$y })->take(5)->collect( Stream::Collectors->ToList ));
    my $z = 10;
    show('generate Supplier', Stream->generate( Supplier->new( f => sub { --$z } ) )->take(5)->collect( Stream::Collectors->ToList ));
}
show('iterate Function', Stream->iterate( 1, Function->new( f => sub ($x) { $x * 2 } ) )->take(5)->collect( Stream::Collectors->ToList ));
show('iterate Predicate', Stream->iterate(
        1,
        Predicate->new( f => sub ($x) { $x < 100 } ),
        Function->new( f => sub ($x) { $x * 2 } )
    )->collect( Stream::Collectors->ToList ));
show('of array ref', Stream->of([1 .. 5])->collect( Stream::Collectors->ToList ));
show('of mixed', Stream->of( 1, 'foo', 2.5, undef, 'bar' )->collect( Stream::Collectors->ToList ));

say "# 030-validation.t";
show('FromArray', ref Stream::Source::FromArray->new(array => [1, 2, 3]));
try { Stream::Source::FromArray->new(array => "not an array") } catch ($e) { print $e }
show('FromRange', ref Stream::Source::FromRange->new(start => 1, end => 10));
try { Stream::Source::FromRange->new(start => "not a number", end => 10) } catch ($e) { print $e }
try { Stream::Source::FromRange->new(start => 1, end => "ten") } catch ($e) { print $e }
try { Stream::Source::FromRange->new(start => 1, end => 10, step => 0) } catch ($e) { print $e }
show('FromIterator', ref Stream::Source::FromIterator->new(seed => 0, next => sub ($x) { $x + 1 }, has_next => undef));
show('FromIterator', ref Stream::Source::FromIterator->new(seed => 0, next => Function->new(f => sub ($x) { $x + 1 }), has_next => undef));
try { Stream::Source::FromIterator->new(seed => 0, next => "not callable", has_next => undef) } catch ($e) { print $e }
try { Stream::Source::FromIterator->new(seed => 0, next => sub { 1 }, has_next => 42) } catch ($e) { print $e }

say "# Stream::Match, which no test reaches: a run of 1, 2 and 3 at the head";
for my $list ([1, 2, 3, 4], [1, 2, 4], [2, 3]) {
    my $matcher = Stream::Match::Builder->new
        ->starts_with( predicate => sub ($x) { $x == 1 }, on_match => sub ($x) { "one" } )
        ->followed_by( predicate => sub ($x) { $x == 2 }, on_match => sub ($x) { "two" } )
        ->matches_on(  predicate => sub ($x) { $x == 3 }, on_match => sub ($x) { "found 1, 2, 3" } )
        ->build;
    my @found = Stream->of($list->@*)->match($matcher);
    show(join(" ", $list->@*), @found);
}
try { Stream::Match::Builder->new->followed_by( predicate => sub ($x) { 1 } ) } catch ($e) { print $e }

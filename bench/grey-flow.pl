# bench: port
# sizes: 10000 20000 40000
# grey-static's Flow (examples/grey-flow.pl), pushed: bench/grey-stream.pl's
# work, a log of SIZE lines made, parsed, filtered, keyed and totalled,
# through a publisher, four operations and a subscriber, each with its
# executor; the lines are submitted in batches of 100, the executors run
# after each, as a producer would between reads.
# Made by tools/grey-bench.py from bench/grey/flow.pl and the classes of
# examples/grey-flow.pl, with bench/grey/logs.pl: edit those, not this, and run `make grey-bench`.
use v5.42;
use experimental 'class';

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

my ($numeric_singleton, $alpha_singleton);

class Comparator {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Comparator",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method compare ($l, $r) { return $f->($l, $r) }

    method reversed {
        __CLASS__->new( f => sub ($l, $r) {
            my $result = $f->($l, $r);
            return -1 if $result > 0;
            return  1 if $result < 0;
            return 0;
        })
    }

    # bend: state $singleton = $class->new(...) (state, D160): a variable of
    # the file, above the class
    sub numeric ($class) {
        $numeric_singleton = $class->new( f => sub ($l, $r) { $l <=> $r } ) unless defined $numeric_singleton;
        return $numeric_singleton;
    }

    sub alpha ($class) {
        $alpha_singleton = $class->new( f => sub ($l, $r) { $l cmp $r } ) unless defined $alpha_singleton;
        return $alpha_singleton;
    }
}

class Executor {
    field $next :param :reader = undef;

    field @callbacks;

    ADJUST {
        # Validate $next if provided via constructor
        # This ensures ALL assignments to $next go through validation
        $self->set_next($next);
    }

    method set_next ($n) {
        return $next = undef unless defined $n;

        # Check if setting this would create a cycle
        my $current = $n;
        my %seen;
        my $self_addr = refaddr($self);

        while ($current) {
            my $addr = refaddr($current);
            if ($addr == $self_addr) {
                die "Circular executor chain detected: setting next would create a cycle\n";
            }
            last if $seen{$addr}++;  # Stop if we hit an existing cycle (not involving $self)
            $current = $current->next;
        }

        $next = $n;
    }

    method remaining { scalar @callbacks }
    method is_done   { (scalar @callbacks == 0) ? 1 : 0 }

    method next_tick ($f) {
        push @callbacks => $f
    }

    method tick {
        return $next unless @callbacks;
        my @to_run = @callbacks;
        @callbacks = ();
        while (my $f = shift @to_run) {
            try {
                $f->();
            }
            catch ($e) {
                # Preserve remaining callbacks on exception
                unshift @callbacks, @to_run;
                die $e;  # Re-throw
            }
        }
        return $next;
    }

    method find_next_undone {
        my $current = $self;

        while ($current) {
            return $current if $current->remaining > 0;
            $current = $current->next;
        }
        return undef;
    }

    method run {
        my $t = $self;

        while (blessed $t && $t isa Executor) {
            $t = $t->tick;
            if (!$t) {
                $t = $self->find_next_undone;
            }
        }
        return;
    }

    method shutdown {
        $self->diag;
    }

    method collect_all {
        my @all;
        my $current = $self;

        while ($current) {
            push @all => $current;
            $current = $current->next;
        }

        return @all;
    }

    method diag {
        my @all = $self->collect_all;
        # TODO: do something here ...
    }

    method to_string {
        sprintf 'Executor[%d]' => refaddr $self;
    }
}

# Real-time executor with millisecond-precision scheduling
# Based on Yakt::System::Timers
class ScheduledExecutor :isa(Executor) {

    field $time;
    field $next_timer_id = 1;
    field @timers;  # Array of [end_time, id, callback, cancelled]
    # change: a count of the timers in @timers that are
    # not cancelled, so that _get_next_timer need not grep them all each time
    field $active = 0;
    field %by_id;  # change: id to timer, for cancel_scheduled

    ADJUST {
        # Initialize time to current monotonic clock
        $self->now;
    }

    # Get current monotonic time
    # bend: the monotonic clock of Time::HiRes, and its sleep, are a clock
    # of the executor's own, which waiting moves on (22d; a simulation, so
    # that perl and the language see the same times)
    field $clock = 1;
    method now {
        $time = $clock;
        return $time;
    }

    # Sleep for duration in seconds
    method wait ($duration) {
        $clock += $duration if $duration > 0;
    }

    # Check if there are active timers
    method has_active_timers {
        return !! @timers;
    }

    # Calculate end time for a timer given delay in milliseconds
    method _calculate_end_time ($delay_ms) {
        my $now      = $self->now;
        my $end_time = $now + ($delay_ms / 1000.0);  # Convert ms to seconds
        # Round to millisecond precision
        $end_time = int($end_time * 1000) * 0.001;
        return $end_time;
    }

    # Schedule callback with delay in milliseconds
    method schedule_delayed ($callback, $delay_ms) {
        my $timer_id = $next_timer_id++;
        my $end_time = $self->_calculate_end_time($delay_ms < 1 ? 1 : $delay_ms);

        my $timer = [$end_time, $timer_id, $callback, 0];  # [end_time, id, callback, cancelled]
        $active++;
        $by_id{$timer_id} = $timer;

        if (@timers == 0) {
            # Fast path: first timer
            push @timers, $timer;
        }
        elsif ($timers[-1][0] == $end_time) {
            # Same time as last timer - append
            push @timers, $timer;
        }
        elsif ($timers[-1][0] < $end_time) {
            # Fast path: append to end (common case)
            push @timers, $timer;
        }
        elsif ($timers[-1][0] > $end_time) {
            # Need to sort - insert in correct position
            # change: after the last timer due no later, as the stable sort
            # put it, found by halving rather than by sorting them all
            my ($lo, $hi) = (0, scalar @timers);
            while ($lo < $hi) {
                my $mid = int(($lo + $hi) / 2);
                if ($timers[$mid][0] <= $end_time) { $lo = $mid + 1 } else { $hi = $mid }
            }
            splice(@timers, $lo, 0, $timer);
        }

        return $timer_id;
    }

    # Cancel scheduled callback
    method cancel_scheduled ($timer_id) {
        # Mark as cancelled (lazy deletion)
        my $timer = $by_id{$timer_id};
        return 0 unless $timer;
        $active-- unless $timer->[3];
        $timer->[3] = 1;  # Set cancelled flag
        return 1;
    }

    # Get next timer, cleaning up cancelled ones
    # change: it grepped every timer at each call, and
    # the run loop calls it once for each timer that fires, so that n timers
    # waiting cost n squared; the count says the same, that all are cancelled
    method _get_next_timer {
        # All cancelled: clear them
        if ($active == 0) {
            @timers = ();
            %by_id = ();
        }

        return $timers[0];
    }

    # Calculate how long to wait for next timer
    method should_wait {
        my $wait = 0;

        if (my $next_timer = $self->_get_next_timer) {
            $wait = $next_timer->[0] - $time;
        }

        # Do not wait for negative values
        # change: `< 0.001` made a wait of the float
        # just under a millisecond 0 (1.025 - 1.024 is 0.000999...), and
        # the simulated clock, which moves only by waiting, then never
        # reached the timer: the run loop turned for ever
        if ($wait <= 0) {
            $wait = 0;
        }

        return $wait;
    }

    # Get all pending timers (ready to fire)
    method pending_timers {
        my $now = $self->now;

        my @pending;
        while (@timers && $timers[0][0] <= $now) {
            my $timer = shift @timers;
            $active-- unless $timer->[3];
            delete $by_id{$timer->[1]};
            push @pending, $timer;
        }

        return @pending;
    }

    # Execute a timer's callback
    method _execute_timer ($timer) {
        return if $timer->[3];  # Skip cancelled

        my $callback = $timer->[2];
        # bend: eval { } and $@ (D20)
        try {
            $callback->();
        }
        catch ($e) {
            chomp(my $error = $e);
            warn "Timer callback failed: $error\n";
        }
    }

    # Process pending timers
    method tick {
        return unless @timers;

        my @timers_to_run = $self->pending_timers;
        return unless @timers_to_run;

        foreach my $timer (@timers_to_run) {
            $self->_execute_timer($timer);
        }
    }

    # Override run() to use real time with waiting
    method run {
        while (!$self->is_done || @timers) {
            if ($ENV{DEBUG_EXECUTOR}) {
                say "[executor] Loop: is_done=", $self->is_done, ", timer_count=", scalar(@timers);
            }

            # Process any queued callbacks first before waiting
            if (!$self->is_done) {
                say "[executor] Processing tick" if $ENV{DEBUG_EXECUTOR};
                $self->SUPER::tick;  # Call Executor's tick
                next;
            }

            # No queued callbacks - check if we should wait for timers
            my $wait_duration = $self->should_wait;

            if ($wait_duration > 0) {
                say "[executor] Waiting ${wait_duration}s for next timer" if $ENV{DEBUG_EXECUTOR};
                $self->wait($wait_duration);
            }

            # Process pending timers
            $self->tick;

            # No queued callbacks and no timers - we're done
            if ($self->is_done && !@timers) {
                say "[executor] Done - no callbacks and no timers" if $ENV{DEBUG_EXECUTOR};
                last;
            }
        }
    }

    # For debugging
    method timer_count { scalar @timers }
    method current_time { $time * 1000 }  # Return milliseconds
}

class Promise {
    # bend: use constant IN_PROGRESS, RESOLVED and REJECTED (step 18): class
    # methods for those outside the class (D323), the strings inside it
    sub IN_PROGRESS ($class) { 'in progress' }
    sub RESOLVED    ($class) { 'resolved' }
    sub REJECTED    ($class) { 'rejected' }

    field $executor :param;

    field $result;
    field $error;

    field $status;
    field @resolved;
    field @rejected;

    ADJUST {
        Error->throw(
            message => "Invalid 'executor' parameter for Promise",
            hint => "Expected an Executor object, got: " . (ref($executor) || 'scalar')
        ) unless $executor isa Executor;

        $status = 'in progress';
    }

    method status   { $status }
    method result   { $result }
    method error    { $error  }
    method executor { $executor }

    method is_in_progress { $status eq 'in progress' }
    method is_resolved    { $status eq 'resolved'    }
    method is_rejected    { $status eq 'rejected'    }

    # bend: my sub wrap (D160) is promise_wrap, a sub of the program, after
    # the class (it sees no field, as perl's does not)


    method then ($then, $catch=undef) {
        my $p = __CLASS__->new( executor => $executor ); # bend: $self->new (D173)
        push @resolved => main::promise_wrap( $p, $then );
        push @rejected => main::promise_wrap( $p, $catch // sub ($e) { die "$e\n" } );
        $self->_notify unless $self->is_in_progress;
        $p;
    }

    method resolve ($_result) {
        Error->throw(
            message => "Cannot resolve promise",
            hint => "Promise is already $status"
        ) unless $status eq 'in progress';

        $status = 'resolved';
        $result = $_result;
        $self->_notify;
        $self;
    }

    method reject ($_error) {
        Error->throw(
            message => "Cannot reject promise",
            hint => "Promise is already $status"
        ) unless $status eq 'in progress';

        $status = 'rejected';
        $error  = $_error;
        $self->_notify;
        $self;
    }

    method _notify {

        my ($value, @cbs);

        if ($self->is_resolved) {
            $value = $result;
            @cbs   = @resolved;
        }
        elsif ($self->is_rejected) {
            $value = $error;
            @cbs   = @rejected;
        }
        else {
            die "Bad Notify State ($status)";
        }

        @resolved = ();
        @rejected = ();

        if ($executor) {
            $executor->next_tick(sub { $_->($value) foreach @cbs });
        }
        else {
            $_->($value) foreach @cbs;
        }
    }

    method timeout ($delay_ms, $scheduled_executor) {
        Error->throw(
            message => "Invalid executor for timeout",
            hint => "Expected a ScheduledExecutor, got: " . (ref($scheduled_executor) || 'scalar')
        ) unless $scheduled_executor isa ScheduledExecutor;

        my $timeout_promise = __CLASS__->new(executor => $scheduled_executor); # bend: $self->new (D173)
        my $timer_id;

        # Schedule timeout timer
        $timer_id = $scheduled_executor->schedule_delayed(
            sub {
                # Only timeout if original promise is still pending
                return unless $self->is_in_progress;
                $timeout_promise->reject("Timeout after ${delay_ms}ms");
            },
            $delay_ms
        );

        # Add handlers directly to avoid creating intermediate promise
        # This is critical for proper promise chaining
        push @resolved => sub ($value) {
            # Original promise resolved - cancel timeout and resolve timeout promise
            # Cancel happens first, before any callbacks run
            $scheduled_executor->cancel_scheduled($timer_id);
            return unless $timeout_promise->is_in_progress;
            $timeout_promise->resolve($value);
        };
        # bend: the parameter $error hid the field $error (D178, T430)
        push @rejected => sub ($err) {
            # Original promise rejected - cancel timeout and reject timeout promise
            $scheduled_executor->cancel_scheduled($timer_id);
            return unless $timeout_promise->is_in_progress;
            $timeout_promise->reject($err);
        };

        # If already settled, notify immediately
        $self->_notify unless $self->is_in_progress;

        return $timeout_promise;
    }

    sub delay ($class, $value, $delay_ms, $scheduled_executor) {
        Error->throw(
            message => "Invalid executor for delay",
            hint => "Expected a ScheduledExecutor, got: " . (ref($scheduled_executor) || 'scalar')
        ) unless $scheduled_executor isa ScheduledExecutor;

        my $promise = $class->new(executor => $scheduled_executor);

        $scheduled_executor->schedule_delayed(
            sub { $promise->resolve($value) },
            $delay_ms
        );

        return $promise;
    }

}

sub promise_wrap ($p, $then) {
    return sub ($value) {
        my ($result, $error);
        try {
            $result = $then->( $value );
        } catch ($e) {
            chomp $e;
            $error = $e;
        }

        if ($error) {
            $p->reject( $error );
            return;
        }

        if ( $result isa Promise ) {
            # Recursively flatten promises (handles deeply nested promises)
            my $flatten; $flatten = sub ($promise) {
                $promise->then(
                    sub ($inner) {
                        if ($inner isa Promise) {
                            $flatten->($inner);  # Continue flattening
                        } else {
                            $p->resolve($inner);  # Base case
                        }
                        ()
                    },
                    sub ($e) { $p->reject($e); () } # bend: @_ (D17)
                );
            };
            $flatten->($result);
        }
        else {
            $p->resolve( $result );
        }
        return;
    };
}

# ---- reactive/Flow/Subscription.pm
class Flow::Subscription {
    field $publisher  :param :reader;
    field $subscriber :param :reader;
    field $executor   :param :reader;

    field $requested = 0;
    field @buffer;

    method drain_buffer {
        while (@buffer && $requested) {
            $requested--;
            my $next = shift @buffer;
            $executor->next_tick(sub {
                $self->on_next($next);
            });
        }
    }


    method request ($n) {
        $requested += $n;
        if (@buffer) {
            $executor->next_tick(sub {
                $self->drain_buffer;
            });
        }
    }

    method cancel {
        $executor->next_tick(sub {
            $publisher->unsubscribe( $self );
        });
    }

    method offer ($e) {
        push @buffer => $e;
        if ($requested) {
            $executor->next_tick(sub {
                $self->drain_buffer;
            });
        }
    }

    method on_unsubscribe {
        $executor->next_tick(sub {
            $subscriber->on_unsubscribe;
        });
    }

    method on_next ($e) {
        $executor->next_tick(sub {
            $subscriber->on_next( $e );
        });
    }

    method on_completed {
        $executor->next_tick(sub {
            $subscriber->on_completed;
        });
    }

    method on_error ($e) {
        $executor->next_tick(sub {
            $subscriber->on_error( $e );
        });
    }

    method to_short {
        sprintf '%d@(%s,%s)' => refaddr $self,
        map { ($_ =~ /(\w+)\z/)[0] } blessed $publisher, blessed $subscriber;
    }

    method to_string {
        sprintf 'Subscription[%d]<%s,%s>' => refaddr $self,
        map { ($_ =~ /(\w+)\z/)[0] } blessed $publisher, blessed $subscriber;
    }
}

# ---- reactive/Flow/Subscriber.pm
class Flow::Subscriber {
    field $request_size :param :reader = 1;
    field $consumer     :param :reader;

    field $subscription;
    field $count;

    method on_subscribe ($s) {
        $subscription = $s;
        $count        = $request_size;
        $subscription->request( $request_size );
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        if (--$count <= 0 && $subscription) {
            $count = $request_size;
            $subscription->request( $request_size );
        }
        $consumer->accept( $e );
    }

    method on_completed {
        $subscription->cancel if $subscription;
    }

    method on_error ($e) {
        $subscription->cancel if $subscription;
    }

    method to_string {
        sprintf 'Subscriber[%d]' => refaddr $self;
    }
}

# ---- reactive/Flow/Publisher.pm
class Flow::Publisher {
    field $executor     :reader;
    field $subscription :reader;

    field @buffer;

    ADJUST {
        $executor = Executor->new;
    }

    method drain_buffer {
        while (@buffer && $subscription) {
            my $next = shift @buffer;
            my $sub = $subscription;  # Capture to avoid undefined value if subscription is cleared
            $executor->next_tick(sub {
                $sub->offer( $next ) if $sub;
            });
        }
    }

    method subscribe ($subscriber) {
        $subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $executor,
        );

        $executor->next_tick(sub {
            $subscriber->on_subscribe( $subscription );
        });
    }

    method unsubscribe ($s) {
        $subscription = undef;
        $executor->next_tick(sub {
            $s->on_unsubscribe;
        });
    }

    method submit ($value) {
        push @buffer => $value;
        if ($subscription) {
            $executor->next_tick(sub {
                $self->drain_buffer;
            });
        }
    }

    method start {
        $executor->run;
    }

    method close ($callback = undef) {
        if ($subscription) {
            # Run executor first to complete any pending subscriptions
            $executor->run;

            # Drain any buffered items
            $self->drain_buffer;

            # Capture subscription to avoid undefined value if it's cleared
            my $sub = $subscription;

            # Then schedule completion
            $executor->next_tick(sub {
                $sub->on_completed if $sub;
                $callback->() if $callback;
            });

            $executor->run;
        }
        elsif ($callback) {
            # No subscription but callback provided
            $callback->();
        }
        $executor->shutdown;
    }

    method to_string {
        sprintf 'Publisher[%d]' => refaddr $self;
    }
}

# ---- reactive/Flow/Publisher/Concat.pm
# Concatenates multiple publishers - emits first fully, then second, etc.
class Flow::Publisher::Concat :isa(Flow::Publisher) {
    field $sources :param;  # Arrayref of publishers

    field $current_index = 0;
    field $current_subscriber;
    field $downstream_subscription;

    method subscribe ($subscriber) {
        # Create our subscription to downstream
        $downstream_subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $self->executor,
        );

        # Subscribe to first source
        $self->subscribe_to_current_source();

        $self->executor->next_tick(sub {
            $subscriber->on_subscribe($downstream_subscription);
        });
    }

    method subscribe_to_current_source {
        return unless $current_index < scalar $sources->@*;

        my $source = $sources->[$current_index];

        # Create subscriber for this source
        $current_subscriber = Flow::Subscriber::ConcatSource->new(
            concat => $self,
            downstream_subscription => $downstream_subscription,
        );

        $source->subscribe($current_subscriber);
    }

    method on_source_completed {
        # Move to next source
        $current_index++;

        if ($current_index < scalar $sources->@*) {
            # Subscribe to next source
            $self->subscribe_to_current_source();
        } else {
            # All sources complete
            $downstream_subscription->on_completed if $downstream_subscription;
        }
    }
}

# Helper subscriber class for concat sources
class Flow::Subscriber::ConcatSource {
    field $concat :param;
    field $downstream_subscription :param;
    field $request_size = 1;

    field $subscription;

    method on_subscribe ($s) {
        $subscription = $s;
        # Chain source executor to concat executor so they run together
        $subscription->executor->set_next($downstream_subscription->executor);
        $subscription->request($request_size);
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        # Forward to downstream
        $downstream_subscription->offer($e);

        # Request more from current source
        $subscription->request($request_size) if $subscription;
    }

    method on_completed {
        # Notify concat to move to next source
        $concat->on_source_completed();
        $subscription = undef;
    }

    method on_error ($e) {
        # Propagate error
        $downstream_subscription->on_error($e);
        $subscription = undef;
    }
}

# ---- reactive/Flow/Publisher/Merge.pm
# Merges multiple publishers - emits from any source as soon as available
class Flow::Publisher::Merge :isa(Flow::Publisher) {
    field $sources :param;  # Arrayref of publishers

    field @source_subscriptions;
    field $completed_count = 0;
    field $total_sources;
    field $downstream_subscription;

    ADJUST {
        $total_sources = scalar $sources->@*;
    }

    method subscribe ($subscriber) {
        # Create our subscription to downstream
        $downstream_subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $self->executor,
        );

        # Subscribe to each source publisher
        for my $source ($sources->@*) {
            # Create custom subscriber for this source
            my $source_subscriber = Flow::Subscriber::MergeSource->new(
                merge_subscription => $downstream_subscription,
                completed_count_ref => \$completed_count,
                total_sources => $total_sources,
            );

            $source->subscribe($source_subscriber);
            push @source_subscriptions, $source_subscriber;
        }

        $self->executor->next_tick(sub {
            $subscriber->on_subscribe($downstream_subscription);
        });
    }
}

# Helper subscriber class for merge sources
class Flow::Subscriber::MergeSource {
    field $merge_subscription :param;
    field $completed_count_ref :param;
    field $total_sources :param;
    field $request_size = 1;

    field $subscription;

    method on_subscribe ($s) {
        $subscription = $s;
        # Chain source executor to merge executor so they run together
        $subscription->executor->set_next($merge_subscription->executor);
        $subscription->request($request_size);
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        # Forward to merge subscription
        $merge_subscription->offer($e);

        # Request more from this source
        $subscription->request($request_size) if $subscription;
    }

    method on_completed {
        # Track completion
        ${$completed_count_ref}++;

        # Complete merge when all sources complete
        if (${$completed_count_ref} >= $total_sources) {
            $merge_subscription->on_completed;
        }

        $subscription = undef;
    }

    method on_error ($e) {
        # Propagate error
        $merge_subscription->on_error($e);
        $subscription = undef;
    }
}

# ---- reactive/Flow/Publisher/Zip.pm
# Zips multiple publishers - pairs up corresponding elements
class Flow::Publisher::Zip :isa(Flow::Publisher) {
    field $sources :param;   # Arrayref of publishers
    field $combiner :param;  # BiFunction to combine elements

    field @buffers;          # One buffer per source
    field @source_subscribers;
    field $downstream_subscription;
    field $completed_count = 0;
    field $any_completed = 0;
    field $downstream_completed = 0;

    ADJUST {
        # Initialize buffers
        @buffers = map { [] } $sources->@*;
    }

    method subscribe ($subscriber) {
        # Create our subscription to downstream
        $downstream_subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $self->executor,
        );

        # Subscribe to each source
        my $source_index = 0;
        for my $source ($sources->@*) {
            my $idx = $source_index++;  # Capture for closure

            my $source_subscriber = Flow::Subscriber::ZipSource->new(
                zip => $self,
                source_index => $idx,
                downstream_subscription => $downstream_subscription,
            );

            $source->subscribe($source_subscriber);
            push @source_subscribers, $source_subscriber;
        }

        $self->executor->next_tick(sub {
            $subscriber->on_subscribe($downstream_subscription);
        });
    }

    method on_source_item ($source_index, $item) {
        # Buffer the item
        push @{$buffers[$source_index]}, $item;

        # Check if we can emit a combined tuple
        $self->try_emit();
    }

    method on_source_completed ($source_index) {
        $completed_count++;
        $any_completed = 1;

        # Try to emit any remaining pairs from buffered values
        $self->try_emit();

        # Check if we should complete (after all emissions are done)
        $self->check_for_completion();
    }

    method try_emit {
        # Check if all buffers have at least one element
        my $can_emit = 1;
        for my $buffer (@buffers) {
            if ($buffer->@* == 0) {
                $can_emit = 0;
                last;
            }
        }

        return unless $can_emit;

        # Take first element from each buffer
        my @items = map { shift $_->@* } @buffers;

        # Combine elements (for 2 sources, use BiFunction)
        my $combined;
        if (@items == 2) {
            $combined = $combiner->apply($items[0], $items[1]);
        } else {
            # For N sources, pass all items as array
            # (User's combiner should handle array)
            $combined = \@items;
        }

        # Emit combined result
        if ($downstream_subscription) {
            $downstream_subscription->offer($combined);
        }

        # Check if we can emit more
        $self->try_emit();
    }

    method check_for_completion {
        # Don't complete if no source has finished yet
        return unless $any_completed;

        # Don't complete if we've already completed
        return if $downstream_completed;

        # Check if any buffer still has items (can still form pairs)
        for my $buffer (@buffers) {
            return if $buffer->@* > 0;
        }

        # All buffers are empty and at least one source completed
        # Safe to complete now - all possible pairs have been emitted
        $downstream_completed = 1;

        # Use double next_tick to ensure all pending offer/drain cycles complete
        # Tick 1: Allow any pending drain_buffer to run
        # Tick 2: Allow any pending on_next to run
        # Tick 3: Then signal completion
        $self->executor->next_tick(sub {
            $self->executor->next_tick(sub {
                $downstream_subscription->on_completed if $downstream_subscription;
            });
        });
    }
}

# Helper subscriber class for zip sources
class Flow::Subscriber::ZipSource {
    field $zip :param;
    field $source_index :param;
    field $downstream_subscription :param;
    field $request_size = 1;

    field $subscription;

    method on_subscribe ($s) {
        $subscription = $s;
        # Chain source executor to zip executor so they run together
        $subscription->executor->set_next($downstream_subscription->executor);
        $subscription->request($request_size);
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        # Forward to zip for buffering
        $zip->on_source_item($source_index, $e);

        # Request more from this source
        $subscription->request($request_size) if $subscription;
    }

    method on_completed {
        # Notify zip that this source is done
        $zip->on_source_completed($source_index);
        $subscription = undef;
    }

    method on_error ($e) {
        # Propagate error
        $downstream_subscription->on_error($e);
        $subscription = undef;
    }
}

# ---- reactive/Flow/Operation.pm
class Flow::Operation {
    field $executor   :reader;
    field $downstream :reader;
    field $upstream   :reader;

    field @buffer;

    ADJUST {
        $executor = Executor->new;
    }

    method apply ($e) { ... }

    method submit ($value) {
        push @buffer => $value;
        if ($downstream) {
            while (@buffer && $downstream) {
                my $next = shift @buffer;
                $executor->next_tick(sub {
                    $downstream->offer( $next )
                });
            }
        }
    }

    method subscribe ($subscriber) {
        $downstream = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $executor,
        );

        $executor->next_tick(sub {
            $subscriber->on_subscribe( $downstream );
        });
    }

    # bend: the parameter $downstream hid the field $downstream (D178, T430)
    method unsubscribe ($unused) {
        $upstream->cancel if $upstream;
        $upstream = undef;
    }

    method on_subscribe ($s) {
        $upstream = $s;
        $upstream->executor->set_next( $executor );
        $upstream->request(1);
    }

    method on_unsubscribe {
        $executor->next_tick(sub {
            $downstream->on_unsubscribe;
        });
    }

    method on_next ($e) {
        $upstream->request(1) if $upstream;
        $executor->next_tick(sub {
            $self->apply( $e );
        });
    }

    method on_completed {
        $executor->next_tick(sub {
            $downstream->on_completed;
        });
    }

    method on_error ($e) {
        $executor->next_tick(sub {
            $downstream->on_error($e);
        });
    }

    method to_string {
        sprintf '%s[%d]' => (__CLASS__ =~ /(\w+)\z/)[0], refaddr $self
    }
}

# ---- reactive/Flow/Operation/Map.pm
class Flow::Operation::Map :isa(Flow::Operation) {
    field $f :param;

    method apply ($e) {
        $self->submit( $f->apply( $e ) );
    }
}

# ---- reactive/Flow/Operation/Grep.pm
class Flow::Operation::Grep :isa(Flow::Operation) {
    field $f :param;

    method apply ($e) {
        $self->submit( $e ) if $f->test( $e );
    }
}

# ---- reactive/Flow/Operation/Skip.pm
class Flow::Operation::Skip :isa(Flow::Operation) {
    field $n :param;      # Number of elements to skip
    field $skipped = 0;   # Elements skipped so far

    method apply ($e) {
        if ($skipped < $n) {
            # Still skipping, don't submit
            $skipped++;
        } else {
            # Done skipping, submit all remaining elements
            $self->submit($e);
        }
    }
}

# ---- reactive/Flow/Operation/Take.pm
class Flow::Operation::Take :isa(Flow::Operation) {
    field $n :param;      # Number of elements to take
    field $count = 0;     # Elements taken so far
    field $completed = 0; # Flag to prevent further processing

    method apply ($e) {
        return if $completed;  # Don't process if already completed

        if ($count < $n) {
            $count++;
            $self->submit($e);

            # After taking N elements, complete and cancel upstream
            if ($count >= $n) {
                $completed = 1;
                $self->executor->next_tick(sub {
                    $self->downstream->on_completed if $self->downstream;
                    $self->upstream->cancel if $self->upstream;
                });
            }
        }
    }

    # Override on_next to avoid requesting more after completion
    method on_next ($e) {
        return if $completed;

        if ($self->upstream) {
            $self->upstream->request(1) unless $completed;
        }

        $self->executor->next_tick(sub {
            $self->apply($e) unless $completed;
        });
    }
}

# ---- reactive/Flow/Publishers.pm
# Factory class for creating publishers from multiple sources
class Flow::Publishers {

    # Merge multiple publishers - emit from any as soon as available
    sub merge ($class, @publishers) {
        return Flow::Publisher::Merge->new(
            sources => \@publishers
        );
    }

    # Concatenate publishers - emit first fully, then second, etc.
    sub concat ($class, @publishers) {
        return Flow::Publisher::Concat->new(
            sources => \@publishers
        );
    }

    # Zip publishers - pair up corresponding elements
    sub zip ($class, @args) {
        # Last argument is the combiner function/bifunction
        my $combiner = pop @args;
        my @publishers = @args;

        # Convert combiner to BiFunction if needed
        if (!blessed $combiner) {
            $combiner = BiFunction->new(f => $combiner);
        }

        return Flow::Publisher::Zip->new(
            sources  => \@publishers,
            combiner => $combiner
        );
    }
}

# ---- reactive/Flow.pm
class Flow {
    field $source :param :reader;

    field $sink :reader;
    field @ops  :reader;

    sub from ($class, $publisher) {
        my $self = $class->new( source => $publisher );
        return $self;
    }

    method to ($subscriber, %args) {
        if (blessed $subscriber) {
            if ($subscriber isa Flow::Subscriber) {
                $sink = $subscriber;
            }
            elsif ($subscriber isa Consumer) {
                $sink = Flow::Subscriber->new( consumer => $subscriber, map { ($_ => $args{$_}) } sort keys %args ); # bend, the tests' own: sorted for the oracle's reading rule
            }
        }
        else {
            $sink = Flow::Subscriber->new(
                consumer => Consumer->new( f => $subscriber ),
                map { ($_ => $args{$_}) } sort keys %args # bend, the tests' own, as above
            );
        }
        return $self;
    }

    method map ($f) {
        push @ops => Flow::Operation::Map->new(
            f => blessed $f ? $f : Function->new( f => $f )
        );
        return $self;
    }

    method grep ($f) {
        push @ops => Flow::Operation::Grep->new(
            f => blessed $f ? $f : Predicate->new( f => $f )
        );
        return $self;
    }

    method filter ($f) {
        # Alias for grep (more common name in reactive streams)
        return $self->grep($f);
    }

    method take ($n) {
        push @ops => Flow::Operation::Take->new( n => $n );
        return $self;
    }

    method skip ($n) {
        push @ops => Flow::Operation::Skip->new( n => $n );
        return $self;
    }

    method build {
        my $op = $source;
        foreach my $next (@ops) {
            $op->subscribe( $next );
            $op = $next;
        }
        $op->subscribe( $sink );
        return $source;
    }

    method to_string {
        sprintf 'Flow[%d]' => refaddr $self;
    }
}

# ---- bench/grey/logs.pl: the log that grey-stream and grey-flow both read,
# a line made from its number so that both see the same lines, and the
# steps of the pipeline, so that both do the same work.
my @METHODS  = qw(GET GET GET GET POST POST PUT DELETE);
my @ROUTES   = qw(users orders items health search carts);
my @STATUSES = (200, 200, 200, 200, 201, 204, 301, 304, 404, 500);

sub log_line ($i) {
    my $h = ($i * 2654435761) % 4294967296;
    my $method = $METHODS[$h % 8];
    my $route  = $ROUTES[($h >> 3) % 6];
    my $id     = ($h >> 6) % 1000;
    my $status = $STATUSES[($h >> 16) % 10];
    my $ms     = 1 + ($h >> 20) % 900;
    return "$method /$route/$id $status ${ms}ms";
}

# bend: $1 to $5 (D228): a match in a list gives what it captured
sub parse_line ($line) {
    my @fields = $line =~ /^(\w+) \/(\w+)\/(\d+) (\d+) (\d+)ms$/;
    return @fields ? \@fields : undef;
}

sub served ($r) { return $r->[3] < 500 }

sub keyed ($r) { return ["$r->[0] $r->[1]", $r->[4], $r->[3] >= 400 ? 1 : 0] }

sub tally ($totals, $k) {
    $totals->{$k->[0]} = [0, 0, 0] unless exists $totals->{$k->[0]};
    my $t = $totals->{$k->[0]};
    $t->[0]++;
    $t->[1] += $k->[1];
    $t->[2] += $k->[2];
    return $totals;
}

sub show_totals ($totals) {
    for my $k (sort keys $totals->%*) {
        my $t = $totals->{$k};
        printf "%-14s %7d %10d %6d %7.2f\n", $k, $t->[0], $t->[1], $t->[2], $t->[1] / $t->[0];
    }
}

# ---- the scenario
my $n = 0 + (shift(@ARGV) // 1000);
my $totals = {};
my $publisher = Flow::Publisher->new;
Flow->from($publisher)
    ->map(\&log_line)
    ->map(\&parse_line)
    ->grep(\&served)
    ->map(\&keyed)
    ->to(sub ($k) { tally($totals, $k) }, request_size => 10)
    ->build;
for my $i (1 .. $n) {
    $publisher->submit($i);
    $publisher->start if $i % 100 == 0;
}
$publisher->close;
show_totals($totals);

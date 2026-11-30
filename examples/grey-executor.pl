# grey-static's concurrency, the Executor, the ScheduledExecutor and Promise: from stevan/grey-static (a2f7ad5),
# lib/grey/static/concurrency/util/ and reactive/ (the classes, the same in
# each of grey-executor, grey-flow and grey-flow-more), with the tests of
# t/grey/static/04-concurrency/ 003, 006, 007, 019 to 021, 031 and 032. Not the actors, which wait for
# step 29 (BENDS.md says why).
# The classes are grey-static's text but for the bends (D8), each marked
# "bend:" where it is and recorded in examples/BENDS.md, "grey-static's
# concurrency": above all, ScheduledExecutor's clock is a simulation, so
# that waiting moves it on and perl and the language see the same times;
# besides, @$x is $x->@* (D108, 9 places) and split is a match's capture
# (step 20, 3 places, in the debugging strings), neither marked. The
# functional classes are as examples/grey-functional.pl has them, and the
# Error class is the port's own. The tests are turned into calls of a
# small Test::More of the program's, by docs/briefs/grey-concurrency-tests.py;
# each check prints what it saw, and perl's run is the expected output.
# Besides the bends, four changes to ScheduledExecutor's timers, each
# marked "change:" and recorded in examples/BENDS.md (Stevan asked for the
# second): a wait just short of a millisecond is waited, which the
# simulated clock needs; and a count, a hash and a halving in place of
# three scans of every timer, so that n timers cost about n, not n squared.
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

# ---- Test::More, the part the tests use, in the language: each check
# prints what it saw, so that the program's output, which perl writes,
# holds the values and not only whether they passed. Test::Exception's
# throws_ok prints the message it caught; its pattern waits for step 20.
my $tests = 0;
my %parent = (
    ScheduledExecutor => 'Executor', 'Flow::Operation::Map' => 'Flow::Operation', 'Flow::Operation::Grep' => 'Flow::Operation',
    'Flow::Operation::Skip' => 'Flow::Operation', 'Flow::Operation::Take' => 'Flow::Operation',
);
my $evalerr = '';

sub shown ($x) {
    return 'undef' unless defined $x;
    return '[' . join(', ', map { shown($_) } $x->@*) . ']' if ref $x eq 'ARRAY';
    return '{' . join(', ', map { "$_ => " . shown($x->{$_}) } sort keys $x->%*) . '}' if ref $x eq 'HASH';
    return ref $x if ref $x;
    return "'$x'";
}

sub report ($ok, $name, $saw) {
    $tests++;
    say(($ok ? 'ok' : 'not ok') . " $tests - $name: $saw");
    return $ok;
}

sub ok ($got, $name = '') { return report($got ? 1 : 0, $name, $got ? 'true' : 'false') }

sub is ($got, $want, $name = '') {
    my $same = ref $got || ref $want ? (ref $got && ref $want && $got == $want ? 1 : 0)
             : defined $got && defined $want ? $got eq $want : !defined $got && !defined $want;
    return report($same, $name, shown($got));
}

sub same_deeply ($x, $y) {
    return !defined $y unless defined $x;
    return 0 unless defined $y;
    if (ref $x eq 'ARRAY') {
        return 0 unless ref $y eq 'ARRAY' && scalar($x->@*) == scalar($y->@*);
        for my $i (0 .. $x->$#*) {
            return 0 unless same_deeply($x->[$i], $y->[$i]);
        }
        return 1;
    }
    if (ref $x eq 'HASH') {
        return 0 unless ref $y eq 'HASH';
        my @kx = sort keys $x->%*;
        my @ky = sort keys $y->%*;
        return 0 unless join("\0", @kx) eq join("\0", @ky);
        for my $k (@kx) {
            return 0 unless same_deeply($x->{$k}, $y->{$k});
        }
        return 1;
    }
    return 0 if ref $y;
    return $x eq $y;
}

sub is_deeply ($got, $want, $name = '') { return report(same_deeply($got, $want), $name, shown($got)) }

sub isa_ok ($x, $class, $name = 'the object') {
    my $c = ref $x;
    $c = $parent{$c} while $c ne '' && $c ne $class && exists $parent{$c};
    return report($c eq $class, "$name isa $class", ref $x);
}

sub like ($got, $name = '') { return report(defined $got, $name, shown($got)) }

sub throws_ok ($code, $name = '') {
    try { $code->(); return report(0, $name, 'no error') }
    catch ($e) { chomp(my $m = $e); return report(1, $name, $m) }
}

sub dies_ok ($code, $name = '') { return throws_ok($code, $name) }

sub lives_ok ($code, $name = '') {
    try { $code->(); return report(1, $name, 'lived') }
    catch ($e) { chomp(my $m = $e); return report(0, $name, $m) }
}

sub subtest ($name, $code) {
    say "# $name";
    $code->();
    return;
}

sub pass ($name = '') { return report(1, $name, 'pass') }
sub fail ($name = '') { return report(0, $name, 'fail') }

sub cmp_ok ($got, $op, $want, $name = '') {
    my $ok = $op eq '<'  ? $got <  $want
           : $op eq '<=' ? $got <= $want
           : $op eq '>'  ? $got >  $want
           : $op eq '>=' ? $got >= $want
           : $op eq '==' ? $got == $want
           : $op eq 'eq' ? $got eq $want
           : die "cmp_ok: no operator $op\n";
    return report($ok ? 1 : 0, "$name ($op $want)", shown($got));
}

sub isnt ($got, $want, $name = '') {
    my $same = ref $got || ref $want ? (ref $got && ref $want && $got == $want ? 1 : 0)
             : defined $got && defined $want ? $got eq $want : !defined $got && !defined $want;
    return report(!$same, $name, shown($got));
}



say "# 003-executor.t";
{
my $exe2 = Executor->new;
my $exe1 = Executor->new( next => $exe2 );

my @got;

# bend: sub ping and sub pong, each a code reference in a my
my ($ping, $pong);
$ping = sub ($n) {
    sub {
        push @got => "ping($n)";
        $exe2->next_tick($pong->($n - 1)) if $n;
    }
};

$pong = sub ($n) {
    sub {
        push @got => "pong($n)";
        $exe1->next_tick($ping->($n - 1)) if $n;
    }
};

$exe1->next_tick($ping->(10));
$exe1->run;

is_deeply(
    \@got,
    [qw[
        ping(10)
        pong(9)
        ping(8)
        pong(7)
        ping(6)
        pong(5)
        ping(4)
        pong(3)
        ping(2)
        pong(1)
        ping(0)
    ]],
    '... got the expected data'
);
}

say "# 006-executor-edge-cases.t";
{
# Unit tests for Executor edge cases and fixes

# Test 1: Basic functionality - callbacks execute in order
subtest('basic callback execution', sub {
    my $exe = Executor->new;
    my @executed;

    $exe->next_tick(sub { push @executed => 1 });
    $exe->next_tick(sub { push @executed => 2 });
    $exe->next_tick(sub { push @executed => 3 });

    is($exe->remaining, 3, '... three callbacks queued');
    is($exe->is_done, 0, '... not done yet');

    $exe->tick;

    is($exe->remaining, 0, '... all callbacks executed');
    is($exe->is_done, 1, '... is done');
    is_deeply(\@executed, [1, 2, 3], '... callbacks executed in order');
});

# Test 2: Callbacks added during tick run in next tick
subtest('callbacks added during tick', sub {
    my $exe = Executor->new;
    my @executed;

    $exe->next_tick(sub {
        push @executed => 1;
        $exe->next_tick(sub { push @executed => 3 });
    });
    $exe->next_tick(sub { push @executed => 2 });

    $exe->tick;
    is_deeply(\@executed, [1, 2], '... first tick executed only initial callbacks');

    $exe->tick;
    is_deeply(\@executed, [1, 2, 3], '... second tick executed callback added during first tick');
});

# Test 3: Exception in callback preserves remaining callbacks
subtest('exception handling preserves callbacks', sub {
    my $exe = Executor->new;
    my @executed;

    $exe->next_tick(sub { push @executed => 1 });
    $exe->next_tick(sub { die "callback error\n" });
    $exe->next_tick(sub { push @executed => 3 });

    try {
        $exe->tick;
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... correct exception message');
    }

    is_deeply(\@executed, [1], '... only first callback executed');
    is($exe->remaining, 1, '... remaining callback preserved');

    $exe->tick;
    is_deeply(\@executed, [1, 3], '... remaining callback executed after exception');
});

# Test 4: Multiple exceptions - each preserves remaining callbacks
subtest('multiple exceptions', sub {
    my $exe = Executor->new;
    my @executed;

    $exe->next_tick(sub { push @executed => 1 });
    $exe->next_tick(sub { die "error 1\n" });
    $exe->next_tick(sub { die "error 2\n" });
    $exe->next_tick(sub { push @executed => 4 });

    # First exception
    try {
        $exe->tick;
    }
    catch ($e) {
        like($e, '... first exception caught');
    }

    is($exe->remaining, 2, '... two callbacks remain after first exception');

    # Second exception
    try {
        $exe->tick;
    }
    catch ($e) {
        like($e, '... second exception caught');
    }

    is($exe->remaining, 1, '... one callback remains after second exception');

    # Final successful tick
    $exe->tick;
    is_deeply(\@executed, [1, 4], '... successful callbacks executed');
});

# Test 5: set_next prevents circular chains
subtest('set_next prevents circular chain', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    try {
        $exe2->set_next($exe1);  # Would create cycle: exe1 -> exe2 -> exe1
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... circular chain prevented');
    }

    is($exe2->next, undef, '... exe2->next remains undef');
});

# Test 6: Chain with work executes correctly
subtest('chain with work executes correctly', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    my @executed;

    # Queue work on both executors
    $exe1->next_tick(sub {
        push @executed => "exe1-callback1";
        $exe2->next_tick(sub {
            push @executed => "exe2-callback1";
        });
    });

    $exe1->next_tick(sub {
        push @executed => "exe1-callback2";
    });

    $exe2->next_tick(sub {
        push @executed => "exe2-callback2";
    });

    $exe1->run;

    is_deeply(\@executed,
        ['exe1-callback1', 'exe1-callback2', 'exe2-callback2', 'exe2-callback1'],
        '... chain with work executed correctly');
});

# Test 7: find_next_undone with chain
subtest('find_next_undone with chain', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    # No work - should return undef
    my $found = $exe1->find_next_undone;
    is($found, undef, '... no work found in chain');

    # Add work to exe2
    $exe2->next_tick(sub { });
    $found = $exe1->find_next_undone;
    is($found, $exe2, '... found work in exe2');

    # Clear and add work to exe1
    $exe2->tick;
    $exe1->next_tick(sub { });
    $found = $exe1->find_next_undone;
    is($found, $exe1, '... found work in exe1');
});

# Test 8: collect_all with chain
subtest('collect_all with chain', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    my @all = $exe1->collect_all;
    is(scalar @all, 2, '... collected both executors');

    my %addrs = map { (refaddr($_) => 1) } @all;
    ok($addrs{refaddr($exe1)}, '... exe1 in collection');
    ok($addrs{refaddr($exe2)}, '... exe2 in collection');
});

# Test 9: Long chain without cycle
subtest('long chain without cycle', sub {
    my $last = Executor->new;
    my $first = $last;

    # Create a chain of 100 executors
    for (1..100) {
        $first = Executor->new(next => $first);
    }

    # Add work to the last executor
    $last->next_tick(sub { });

    my $found = $first->find_next_undone;
    is($found, $last, '... found work at end of long chain');

    my @all = $first->collect_all;
    is(scalar @all, 101, '... collected all 101 executors');
});

# Test 10: Ping-pong between executors
subtest('ping-pong between executors', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    my @got;

    my ($ping, $pong);

    $ping = sub ($n) {
        sub {
            push @got => "ping($n)";
            $exe2->next_tick($pong->($n - 1)) if $n > 0;
        }
    };

    $pong = sub ($n) {
        sub {
            push @got => "pong($n)";
            $exe1->next_tick($ping->($n - 1)) if $n > 0;
        }
    };

    $exe1->next_tick($ping->(5));
    $exe1->run;

    is_deeply(
        \@got,
        [qw[ ping(5) pong(4) ping(3) pong(2) ping(1) pong(0) ]],
        '... ping-pong executed correctly'
    );
});

# Test 11: Self-referential executor prevented
subtest('self-referential executor prevented', sub {
    my $exe = Executor->new;

    try {
        $exe->set_next($exe);  # Try to point to itself
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... self-reference prevented');
    }

    is($exe->next, undef, '... next remains undef');
});

# Test 12: Three-way chain (no cycle)
subtest('three-way chain', sub {
    my $exe3 = Executor->new;
    my $exe2 = Executor->new(next => $exe3);
    my $exe1 = Executor->new(next => $exe2);

    my @executed;
    $exe1->next_tick(sub { push @executed => 1 });
    $exe2->next_tick(sub { push @executed => 2 });
    $exe3->next_tick(sub { push @executed => 3 });

    $exe1->run;

    is_deeply([sort @executed], [1, 2, 3], '... all three executors ran');
});

# Test 13: Empty executor chain
subtest('empty executor run', sub {
    my $exe = Executor->new;

    $exe->run;  # Should not hang

    pass('... empty executor run completed');
    is($exe->is_done, 1, '... executor is done');
});

# Test 14: diag method with chain
subtest('diag with chain', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    # Should not hang or crash
    $exe1->diag;

    pass('... diag completed with chain');
});
}

say "# 007-executor-set-next-safety.t";
{
# Unit tests for Executor set_next cycle detection

# Test 1: Setting next to undef should work
subtest('set_next to undef', sub {
    my $exe = Executor->new;
    $exe->set_next(undef);

    is($exe->next, undef, '... next is undef');
});

# Test 2: Simple chain (no cycle) should work
subtest('set_next simple chain', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new;

    $exe1->set_next($exe2);

    is($exe1->next, $exe2, '... exe1->next is exe2');
    is($exe2->next, undef, '... exe2->next is undef');
});

# Test 3: Direct self-reference should fail
subtest('set_next self-reference', sub {
    my $exe = Executor->new;

    try {
        $exe->set_next($exe);
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... correct exception message');
    }
});

# Test 4: Two-executor cycle should fail
subtest('set_next two-executor cycle', sub {
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    try {
        $exe2->set_next($exe1);  # Would create: exe1 -> exe2 -> exe1
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... correct exception message');
    }

    is($exe2->next, undef, '... exe2->next remains undef');
});

# Test 5: Three-executor cycle should fail
subtest('set_next three-executor cycle', sub {
    my $exe3 = Executor->new;
    my $exe2 = Executor->new(next => $exe3);
    my $exe1 = Executor->new(next => $exe2);

    try {
        $exe3->set_next($exe1);  # Would create: exe1 -> exe2 -> exe3 -> exe1
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... correct exception message');
    }

    is($exe3->next, undef, '... exe3->next remains undef');
});

# Test 6: Long chain cycle should fail
subtest('set_next long chain cycle', sub {
    my $exe5 = Executor->new;
    my $exe4 = Executor->new(next => $exe5);
    my $exe3 = Executor->new(next => $exe4);
    my $exe2 = Executor->new(next => $exe3);
    my $exe1 = Executor->new(next => $exe2);

    try {
        $exe5->set_next($exe2);  # Would create cycle at exe2
        fail('... should have thrown exception');
    }
    catch ($e) {
        like($e, '... correct exception message');
    }

    is($exe5->next, undef, '... exe5->next remains undef');
});

# Test 7: Setting to executor with existing (non-conflicting) cycle should work
subtest('set_next to executor with existing cycle', sub {
    my $exe3 = Executor->new;
    my $exe2 = Executor->new;

    # Create a separate cycle: exe2 -> exe3 -> exe2
    $exe2->set_next($exe3);
    try {
        $exe3->set_next($exe2);  # This creates a cycle, should fail
        fail('... should have thrown exception for exe3->exe2');
    }
    catch ($e) {
        like($e, '... correct exception for creating cycle');
    }

    # Now exe1 pointing to exe2 should work (even though exe2 might be part of a cycle)
    my $exe1 = Executor->new;
    $exe1->set_next($exe2);  # This should work

    is($exe1->next, $exe2, '... exe1->next is exe2');
});

# Test 8: Replacing next should work
subtest('replacing next', sub {
    my $exe3 = Executor->new;
    my $exe2 = Executor->new;
    my $exe1 = Executor->new(next => $exe2);

    is($exe1->next, $exe2, '... initially exe1->next is exe2');

    $exe1->set_next($exe3);
    is($exe1->next, $exe3, '... after set_next, exe1->next is exe3');
});

# Test 9: Complex chain rearrangement
subtest('complex chain rearrangement', sub {
    my $exe4 = Executor->new;
    my $exe3 = Executor->new(next => $exe4);
    my $exe2 = Executor->new(next => $exe3);
    my $exe1 = Executor->new(next => $exe2);

    # Initial chain: exe1 -> exe2 -> exe3 -> exe4
    is($exe1->next, $exe2, '... exe1 -> exe2');
    is($exe2->next, $exe3, '... exe2 -> exe3');
    is($exe3->next, $exe4, '... exe3 -> exe4');

    # Rearrange to: exe1 -> exe4, exe2 -> exe3 -> exe4
    $exe1->set_next($exe4);
    is($exe1->next, $exe4, '... exe1 now points to exe4');

    # This should still be safe
    $exe2->set_next($exe3);
    is($exe2->next, $exe3, '... exe2 still points to exe3');
});
}

say "# 019-promise-basic.t";
{
# Basic Promise tests - creation, resolve, reject, then chaining

# Test 1: Promise creation
subtest('promise creation', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    ok($promise, 'created a Promise');
    isa_ok($promise, 'Promise', 'correct type');
    is($promise->status, Promise->IN_PROGRESS, 'starts in IN_PROGRESS state');
    ok($promise->is_in_progress, 'is_in_progress returns true');
    ok(!$promise->is_resolved, 'is_resolved returns false');
    ok(!$promise->is_rejected, 'is_rejected returns false');
    is($promise->result, undef, 'result is undef initially');
    is($promise->error, undef, 'error is undef initially');
});

# Test 2: Promise resolution
subtest('promise resolution', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $resolved_value;
    $promise->then(sub ($value) { $resolved_value = $value });

    $promise->resolve(42);
    $executor->run;

    is($promise->status, Promise->RESOLVED, 'status is RESOLVED');
    ok($promise->is_resolved, 'is_resolved returns true');
    ok(!$promise->is_in_progress, 'is_in_progress returns false');
    ok(!$promise->is_rejected, 'is_rejected returns false');
    is($promise->result, 42, 'result is set correctly');
    is($resolved_value, 42, 'then callback received correct value');
});

# Test 3: Promise rejection
subtest('promise rejection', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $rejected_value;
    $promise->then(
        sub ($value) { },
        sub ($error) { $rejected_value = $error }
    );

    $promise->reject('error message');
    $executor->run;

    is($promise->status, Promise->REJECTED, 'status is REJECTED');
    ok($promise->is_rejected, 'is_rejected returns true');
    ok(!$promise->is_in_progress, 'is_in_progress returns false');
    ok(!$promise->is_resolved, 'is_resolved returns false');
    is($promise->error, 'error message', 'error is set correctly');
    is($rejected_value, 'error message', 'catch callback received correct error');
});

# Test 4: Promise chaining
subtest('promise chaining', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my @results;
    $promise
        ->then(sub ($x) { push @results => "first:$x"; $x * 2 })
        ->then(sub ($x) { push @results => "second:$x"; $x + 1 })
        ->then(sub ($x) { push @results => "third:$x"; $x });

    $promise->resolve(5);
    $executor->run;

    is_deeply(
        \@results,
        ['first:5', 'second:10', 'third:11'],
        'chained promises execute in order with correct values'
    );
});

# Test 5: then with only resolve callback
subtest('then with only resolve callback', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $result;
    $promise->then(sub ($value) { $result = $value });

    $promise->resolve('success');
    $executor->run;

    is($result, 'success', 'resolve callback executed');
});

# Test 6: Multiple then calls on same promise
subtest('multiple then calls on same promise', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my @results;
    $promise->then(sub ($x) { push @results => "a:$x" });
    $promise->then(sub ($x) { push @results => "b:$x" });
    $promise->then(sub ($x) { push @results => "c:$x" });

    $promise->resolve(42);
    $executor->run;

    is_deeply(
        [sort @results],
        ['a:42', 'b:42', 'c:42'],
        'all then callbacks are executed'
    );
});

# Test 7: then called after promise is resolved
subtest('then called after promise is resolved', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    $promise->resolve(10);
    $executor->run;

    my $result;
    $promise->then(sub ($x) { $result = $x });
    $executor->run;

    is($result, 10, 'then callback executes even when added after resolution');
});

# Test 8: then called after promise is rejected
subtest('then called after promise is rejected', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    $promise->reject('error');
    $executor->run;

    my $error;
    $promise->then(
        sub ($x) { },
        sub ($e) { $error = $e }
    );
    $executor->run;

    is($error, 'error', 'catch callback executes even when added after rejection');
});
}

say "# 020-promise-advanced.t";
{
# Advanced Promise tests - flattening, error propagation, edge cases

# Test 1: Promise flattening - then returns a promise
subtest('promise flattening', sub {
    my $executor = Executor->new;
    my $promise1 = Promise->new(executor => $executor);

    my @results;
    $promise1
        ->then(sub ($x) {
            push @results => "first:$x";
            my $inner = Promise->new(executor => $executor);
            $executor->next_tick(sub { $inner->resolve($x * 2) });
            return $inner;
        })
        ->then(sub ($x) {
            push @results => "second:$x";
            return $x + 1;
        });

    $promise1->resolve(5);
    $executor->run;

    is_deeply(
        \@results,
        ['first:5', 'second:10'],
        'promise returned from then is flattened correctly'
    );
});

# Test 2: Error in then callback propagates to catch
subtest('error in then callback propagates', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $caught_error;
    $promise
        ->then(sub ($x) { die "intentional error\n" })
        ->then(
            sub ($x) { fail('should not execute resolve callback') },
            sub ($e) { $caught_error = $e }
        );

    $promise->resolve(42);
    $executor->run;

    is($caught_error, 'intentional error', 'error from then callback caught');
});

# Test 3: Error propagation through chain
subtest('error propagation through chain', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my @results;
    $promise
        ->then(sub ($x) { push @results => "first"; die "error\n" })
        ->then(sub ($x) { push @results => "second:skip"; $x })
        ->then(sub ($x) { push @results => "third:skip"; $x })
        ->then(
            sub ($x) { push @results => "fourth:skip" },
            sub ($e) { push @results => "caught:$e" }
        );

    $promise->resolve(1);
    $executor->run;

    is_deeply(
        \@results,
        ['first', 'caught:error'],
        'error skips intermediate then callbacks until caught'
    );
});

# Test 4: Rejection propagates through chain
subtest('rejection propagation through chain', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my @results;
    $promise
        ->then(sub ($x) { push @results => "skip"; $x })
        ->then(sub ($x) { push @results => "skip2"; $x })
        ->then(
            sub ($x) { push @results => "skip3" },
            sub ($e) { push @results => "caught:$e" }
        );

    $promise->reject('initial error');
    $executor->run;

    is_deeply(
        \@results,
        ['caught:initial error'],
        'rejection propagates directly to catch handler'
    );
});

# Test 5: Catch handler can recover and continue chain
subtest('catch handler recovery', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my @results;
    $promise
        ->then(sub ($x) { die "error\n" })
        ->then(
            sub ($x) { push @results => "skip" },
            sub ($e) {
                push @results => "caught";
                return 100;  # Recover with new value
            }
        )
        ->then(sub ($x) { push @results => "continued:$x"; $x });

    $promise->resolve(1);
    $executor->run;

    is_deeply(
        \@results,
        ['caught', 'continued:100'],
        'catch handler can recover and continue promise chain'
    );
});

# Test 6: Nested promise flattening
subtest('nested promise flattening', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $result;
    $promise
        ->then(sub ($x) {
            my $inner1 = Promise->new(executor => $executor);
            $executor->next_tick(sub {
                my $inner2 = Promise->new(executor => $executor);
                $executor->next_tick(sub { $inner2->resolve($x * 3) });
                $inner1->resolve($inner2);
            });
            return $inner1;
        })
        ->then(sub ($x) { $result = $x });

    $promise->resolve(7);
    $executor->run;

    is($result, 21, 'deeply nested promises are flattened');
});

# Test 7: Promise returned from catch handler
subtest('promise returned from catch handler', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $result;
    $promise
        ->then(sub ($x) { die "error\n" })
        ->then(
            sub ($x) { },
            sub ($e) {
                my $recovery = Promise->new(executor => $executor);
                $executor->next_tick(sub { $recovery->resolve(999) });
                return $recovery;
            }
        )
        ->then(sub ($x) { $result = $x });

    $promise->resolve(1);
    $executor->run;

    is($result, 999, 'promise returned from catch handler is flattened');
});

# Test 8: Empty catch handler (default behavior)
subtest('empty catch handler', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    # Should not crash with default empty catch
    $promise->then(sub ($x) { $x * 2 });

    $promise->reject('error');
    $executor->run;

    pass('promise with rejection and no catch handler does not crash');
});
}

say "# 021-promise-edge-cases.t";
{
# Promise edge cases and error conditions

# Test 1: Cannot resolve a promise twice
subtest('double resolve throws error', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    $promise->resolve(42);

    my $error;
    try {
        $promise->resolve(99);
    } catch ($e) {
        $error = $e;
    }

    like($error, 'double resolve throws error');
    is($promise->result, 42, 'original value preserved');
});

# Test 2: Cannot reject a promise twice
subtest('double reject throws error', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    $promise->reject('first error');

    my $error;
    try {
        $promise->reject('second error');
    } catch ($e) {
        $error = $e;
    }

    like($error, 'double reject throws error');
    is($promise->error, 'first error', 'original error preserved');
});

# Test 3: Cannot resolve after reject
subtest('resolve after reject throws error', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    $promise->reject('error');

    my $error;
    try {
        $promise->resolve(42);
    } catch ($e) {
        $error = $e;
    }

    like($error, 'resolve after reject throws error');
    is($promise->status, Promise->REJECTED, 'status remains REJECTED');
});

# Test 4: Cannot reject after resolve
subtest('reject after resolve throws error', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    $promise->resolve(42);

    my $error;
    try {
        $promise->reject('error');
    } catch ($e) {
        $error = $e;
    }

    like($error, 'reject after resolve throws error');
    is($promise->status, Promise->RESOLVED, 'status remains RESOLVED');
});

# Test 5: Promise requires Executor parameter
# left out: 'promise requires executor', which catches what the language faults on, and a fault is not caught (D13)

# Test 6: Executor parameter must be an Executor
subtest('executor parameter type checking', sub {
    my $error;
    try {
        my $promise = Promise->new(executor => "not an executor");
    } catch ($e) {
        $error = $e;
    }

    like($error, 'invalid executor type throws error');
});

# Test 7: Resolving with undef
subtest('resolving with undef', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $result = "not set";
    $promise->then(sub ($x) { $result = $x });

    $promise->resolve(undef);
    $executor->run;

    is($result, undef, 'can resolve with undef value');
    is($promise->result, undef, 'result is undef');
    ok($promise->is_resolved, 'promise is resolved');
});

# Test 8: Rejecting with undef
subtest('rejecting with undef', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $error = "not set";
    $promise->then(
        sub ($x) { },
        sub ($e) { $error = $e }
    );

    $promise->reject(undef);
    $executor->run;

    is($error, undef, 'can reject with undef error');
    is($promise->error, undef, 'error is undef');
    ok($promise->is_rejected, 'promise is rejected');
});

# Test 9: Promise with no executor callbacks executes synchronously
subtest('promise without executor runs synchronously', sub {
    # Note: This tests the fallback behavior when executor is not running
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $result;
    $promise->then(sub ($x) { $result = $x; return $x * 2 });

    # Resolve but don't run executor
    $promise->resolve(10);

    # The notification should have run synchronously or via next_tick
    # Let's run executor to ensure callbacks execute
    $executor->run;

    is($result, 10, 'callback executed');
});

# Test 10: Multiple levels of promise chaining
subtest('deep promise chaining', sub {
    my $executor = Executor->new;
    my $promise = Promise->new(executor => $executor);

    my $result;
    $promise
        ->then(sub ($x) { $x + 1 })
        ->then(sub ($x) { $x * 2 })
        ->then(sub ($x) { $x - 5 })
        ->then(sub ($x) { $x / 2 })
        ->then(sub ($x) { $x + 10 })
        ->then(sub ($x) { $result = $x });

    $promise->resolve(5);
    $executor->run;

    # (5 + 1) * 2 - 5 / 2 + 10 = 12 - 5 / 2 + 10 = 7 / 2 + 10 = 3.5 + 10 = 13.5
    is($result, 13.5, 'deep chain calculates correctly');
});

# Test 11: Promise resolving to itself (edge case)
subtest('promise resolving to another promise value', sub {
    my $executor = Executor->new;
    my $promise1 = Promise->new(executor => $executor);
    my $promise2 = Promise->new(executor => $executor);

    my $result;
    $promise1->then(sub ($x) { $result = $x });

    # Resolve promise2 first
    $promise2->resolve(100);
    $executor->run;

    # Then resolve promise1 with promise2 (should flatten)
    $promise1->resolve($promise2);
    $executor->run;

    # Since promise2 is already resolved, promise1 should get its value
    # Note: This depends on the implementation - may need adjustment
    ok($promise1->is_resolved, 'promise1 is resolved');
});
}

say "# 031-promise-timeout.t";
{
# Test Promise timeout() and delay() methods

# Test timeout() with promise that resolves before timeout
subtest('timeout - promise resolves before timeout', sub {
    my $executor = ScheduledExecutor->new;
    my $promise = Promise->new(executor => $executor);
    my $result;

    $promise->timeout(100, $executor)
        ->then(
            sub ($value) { $result = "Success: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    # Resolve after 50ms (before 100ms timeout)
    my $start = $executor->current_time;
    $executor->schedule_delayed(sub { $promise->resolve("Done!") }, 50);

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, "Success: Done!", 'promise resolved before timeout');
    cmp_ok($elapsed, '>=', 50, 'at least 50ms elapsed');
    cmp_ok($elapsed, '<', 100, 'less than 100ms elapsed');
});

# Test timeout() with promise that times out
subtest('timeout - promise times out', sub {
    my $executor = ScheduledExecutor->new;
    my $promise = Promise->new(executor => $executor);
    my $result;

    $promise->timeout(30, $executor)
        ->then(
            sub ($value) { $result = "Success: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    # Resolve after 50ms (after 30ms timeout)
    my $start = $executor->current_time;
    $executor->schedule_delayed(sub { $promise->resolve("Too late!") }, 50);

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    like($result, 'promise timed out');
    cmp_ok($elapsed, '>=', 30, 'at least 30ms elapsed (timed out)');
});

# Test timeout() with promise that rejects before timeout
subtest('timeout - promise rejects before timeout', sub {
    my $executor = ScheduledExecutor->new;
    my $promise = Promise->new(executor => $executor);
    my $result;

    $promise->timeout(100, $executor)
        ->then(
            sub ($value) { $result = "Success: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    # Reject after 50ms (before 100ms timeout)
    my $start = $executor->current_time;
    $executor->schedule_delayed(sub { $promise->reject("Failed!") }, 50);

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, "Error: Failed!", 'promise rejected before timeout');
    cmp_ok($elapsed, '>=', 50, 'at least 50ms elapsed');
    cmp_ok($elapsed, '<', 100, 'less than 100ms elapsed');
});

# Test timeout() with immediately resolved promise
subtest('timeout - immediately resolved promise', sub {
    my $executor = ScheduledExecutor->new;
    my $promise = Promise->new(executor => $executor);
    my $result;

    # Resolve immediately
    $promise->resolve("Immediate!");

    my $start = $executor->current_time;
    $promise->timeout(100, $executor)
        ->then(
            sub ($value) { $result = "Success: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, "Success: Immediate!", 'immediately resolved promise works with timeout');
    cmp_ok($elapsed, '<', 5, 'minimal time elapsed (no delays scheduled)');
});

# Test delay() factory method
subtest('delay - basic delayed resolution', sub {
    my $executor = ScheduledExecutor->new;
    my $result;

    my $start = $executor->current_time;
    Promise->delay("Hello", 10, $executor)
        ->then(sub ($msg) { $result = $msg });

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, "Hello", 'delayed promise resolved with correct value');
    cmp_ok($elapsed, '>=', 10, 'at least 10ms elapsed');
    cmp_ok($elapsed, '<', 30, 'less than 30ms elapsed');
});

# Test delay() with promise chaining
subtest('delay - chaining with transformations', sub {
    my $executor = ScheduledExecutor->new;
    my $result;

    my $start = $executor->current_time;
    Promise->delay(5, 10, $executor)
        ->then(sub ($x) { $x * 2 })
        ->then(sub ($x) { $x + 3 })
        ->then(sub ($x) { $result = $x });

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, 13, 'delayed promise chains correctly');
    cmp_ok($elapsed, '>=', 10, 'at least 10ms elapsed');
    cmp_ok($elapsed, '<', 30, 'less than 30ms elapsed');
});

# Test delay() with zero delay
subtest('delay - zero delay', sub {
    my $executor = ScheduledExecutor->new;
    my $result;

    my $start = $executor->current_time;
    Promise->delay("Immediate", 0, $executor)
        ->then(sub ($msg) { $result = $msg });

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, "Immediate", 'zero delay works (enforced minimum of 1ms)');
    # With real-time execution, callback may fire very quickly
    cmp_ok($elapsed, '<', 10, 'completes quickly (< 10ms)');
});

# Test chaining delayed promises
subtest('delay - chaining multiple delays', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    my $start = $executor->current_time;
    Promise->delay("A", 10, $executor)
        ->then(sub ($x) {
            push @results, $x;
            return Promise->delay("B", 5, $executor);
        })
        ->then(sub ($x) {
            push @results, $x;
        });

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is_deeply(\@results, ["A", "B"], 'multiple delays chain correctly');
    cmp_ok($elapsed, '>=', 15, 'at least 15ms elapsed (10+5)');
    cmp_ok($elapsed, '<', 40, 'less than 40ms elapsed');
});

# Test timeout() with delayed promise
subtest('timeout - delayed promise completes before timeout', sub {
    my $executor = ScheduledExecutor->new;
    my $result;

    my $start = $executor->current_time;
    Promise->delay("Success", 20, $executor)
        ->timeout(50, $executor)
        ->then(
            sub ($value) { $result = "Got: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is($result, "Got: Success", 'delayed promise completes before timeout');
    cmp_ok($elapsed, '>=', 20, 'at least 20ms elapsed');
    cmp_ok($elapsed, '<', 50, 'less than 50ms elapsed (no timeout)');
});

# Test timeout() with delayed promise that times out
subtest('timeout - delayed promise times out', sub {
    my $executor = ScheduledExecutor->new;
    my $result;

    my $start = $executor->current_time;
    Promise->delay("Too slow", 100, $executor)
        ->timeout(30, $executor)
        ->then(
            sub ($value) { $result = "Got: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    like($result, 'delayed promise times out');
    cmp_ok($elapsed, '>=', 30, 'at least 30ms elapsed (timed out)');
});

# Test complex promise chain with multiple timeouts
subtest('timeout - complex promise chain', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    my $fetch_user = sub ($id) {
        return Promise->delay("User_$id", 10, $executor)
            ->timeout(20, $executor);
    };

    my $fetch_posts = sub ($user) {
        push @results, $user;
        return Promise->delay(["Post1", "Post2"], 15, $executor)
            ->timeout(25, $executor);
    };

    my $start = $executor->current_time;
    $fetch_user->(123)
        ->then($fetch_posts)
        ->then(
            sub ($posts) { push @results, join(",", $posts->@*) },
            sub ($err)   { push @results, "Failed: $err" }
        );

    $executor->run;

    my $elapsed = $executor->current_time - $start;
    is_deeply(\@results, ["User_123", "Post1,Post2"], 'complex chain with timeouts works');
    cmp_ok($elapsed, '>=', 25, 'at least 25ms elapsed (10+15)');
    cmp_ok($elapsed, '<', 60, 'less than 60ms elapsed');
});

# Test timeout() with invalid executor
subtest('timeout - invalid executor type', sub {
    my $executor = Executor->new;  # Regular Executor, not ScheduledExecutor
    my $promise = Promise->new(executor => $executor);

    $evalerr = ''; try { $promise->timeout(10, $executor) } catch ($e) { $evalerr = $e }

    like($evalerr, 'rejects non-ScheduledExecutor');
});

# Test delay() with invalid executor
subtest('delay - invalid executor type', sub {
    my $executor = Executor->new;  # Regular Executor, not ScheduledExecutor

    $evalerr = ''; try { Promise->delay("test", 10, $executor) } catch ($e) { $evalerr = $e }

    like($evalerr, 'rejects non-ScheduledExecutor');
});

# Test timeout timer is properly cancelled
subtest('timeout - timer cancellation', sub {
    my $executor = ScheduledExecutor->new;
    my $promise = Promise->new(executor => $executor);
    my $result;

    $promise->timeout(100, $executor)
        ->then(
            sub ($value) { $result = "Success: $value" },
            sub ($error) { $result = "Error: $error" }
        );

    # Resolve before timeout
    $executor->schedule_delayed(sub { $promise->resolve("Done!") }, 50);

    $executor->run;

    # Check that timer was cancelled (executor should be empty)
    is($executor->timer_count, 0, 'timeout timer was cancelled after resolution');
    is($result, "Success: Done!", 'promise resolved successfully');
});

# Test multiple handlers on timeout promise
subtest('timeout - multiple handlers', sub {
    my $executor = ScheduledExecutor->new;
    my $promise = Promise->new(executor => $executor);
    my @results;

    my $timeout_promise = $promise->timeout(100, $executor);

    $timeout_promise->then(sub ($x) { push @results, "Handler1: $x" });
    $timeout_promise->then(sub ($x) { push @results, "Handler2: $x" });
    $timeout_promise->then(sub ($x) { push @results, "Handler3: $x" });

    $executor->schedule_delayed(sub { $promise->resolve("Done!") }, 50);

    $executor->run;

    is_deeply(
        [sort @results],
        ["Handler1: Done!", "Handler2: Done!", "Handler3: Done!"],
        'multiple handlers work on timeout promise'
    );
});
}

say "# 032-scheduled-executor.t";
{
# Test ScheduledExecutor - Real-time timer scheduling with Executor

# Test ScheduledExecutor construction
subtest('ScheduledExecutor construction', sub {
    my $executor = ScheduledExecutor->new;

    isa_ok($executor, 'ScheduledExecutor');
    isa_ok($executor, 'Executor', 'ScheduledExecutor extends Executor');
    ok($executor->current_time > 0, 'starts with current monotonic time');
    is($executor->timer_count, 0, 'starts with no timers');
});

# Test basic delayed execution
subtest('schedule_delayed basic functionality', sub {
    my $executor = ScheduledExecutor->new;
    my @results;
    my $start = $executor->now;

    $executor->schedule_delayed(sub { push @results, 'A' }, 100);
    $executor->schedule_delayed(sub { push @results, 'B' }, 50);
    $executor->schedule_delayed(sub { push @results, 'C' }, 150);

    is_deeply(\@results, [], 'callbacks not executed yet');

    $executor->run;

    is_deeply(\@results, ['B', 'A', 'C'], 'callbacks executed in time order');

    my $elapsed = ($executor->now - $start) * 1000;  # Convert to ms
    cmp_ok($elapsed, '>=', 150, 'at least 150ms elapsed');
    cmp_ok($elapsed, '<', 250, 'but less than 250ms (with margin)');
});

# Test now() returns current monotonic time
# left out: 'now() returns current monotonic time', which reads the real clock (Time::HiRes)

# Test wait() actually sleeps
subtest('wait() sleeps for duration', sub {
    my $executor = ScheduledExecutor->new;

    my $start = $executor->now;
    $executor->wait(0.05);  # Wait 50ms
    my $end = $executor->now;

    my $elapsed = ($end - $start) * 1000;
    cmp_ok($elapsed, '>=', 50, 'at least 50ms elapsed');
    cmp_ok($elapsed, '<', 100, 'but less than 100ms');
});

# Test cancel_scheduled
subtest('cancel scheduled callback', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    my $id1 = $executor->schedule_delayed(sub { push @results, 'A' }, 100);
    my $id2 = $executor->schedule_delayed(sub { push @results, 'B' }, 50);
    my $id3 = $executor->schedule_delayed(sub { push @results, 'C' }, 150);

    # Cancel the middle callback
    my $cancelled = $executor->cancel_scheduled($id2);
    is($cancelled, 1, 'cancel_scheduled returns 1 for success');

    $executor->run;

    is_deeply(\@results, ['A', 'C'], 'cancelled callback did not execute');
});

# Test cancelling non-existent timer
subtest('cancel non-existent timer', sub {
    my $executor = ScheduledExecutor->new;

    my $cancelled = $executor->cancel_scheduled(999);
    is($cancelled, 0, 'cancel_scheduled returns 0 for non-existent timer');
});

# Test immediate callbacks (delay = 0)
subtest('immediate callbacks (delay 0)', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    $executor->schedule_delayed(sub { push @results, 'immediate' }, 0);
    $executor->schedule_delayed(sub { push @results, 'delayed' }, 50);

    $executor->run;

    is_deeply(\@results, ['immediate', 'delayed'], 'delay-0 callback executes first');
});

# Test chaining callbacks
subtest('callbacks can schedule more callbacks', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    $executor->schedule_delayed(sub {
        push @results, 'first';
        $executor->schedule_delayed(sub { push @results, 'nested' }, 50);
    }, 50);

    $executor->run;

    is_deeply(\@results, ['first', 'nested'], 'nested callback executes');
});

# Test empty executor completes immediately
subtest('empty executor completes immediately', sub {
    my $executor = ScheduledExecutor->new;

    my $start = $executor->now;
    $executor->run;
    my $end = $executor->now;

    my $elapsed = ($end - $start) * 1000;
    cmp_ok($elapsed, '<', 10, 'completes quickly (< 10ms)');
    pass('run() completed without hanging');
});

# Test multiple timers at same time
subtest('multiple callbacks at same time', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    $executor->schedule_delayed(sub { push @results, 'A' }, 100);
    $executor->schedule_delayed(sub { push @results, 'B' }, 100);
    $executor->schedule_delayed(sub { push @results, 'C' }, 100);

    $executor->run;

    is(scalar @results, 3, 'all three callbacks executed');
    is_deeply([sort @results], ['A', 'B', 'C'], 'all callbacks fired');
});

# Test executor integration with next_tick
subtest('schedule_delayed works with next_tick', sub {
    my $executor = ScheduledExecutor->new;
    my @results;

    # Mix delayed and immediate callbacks
    $executor->next_tick(sub { push @results, 'tick1' });
    $executor->schedule_delayed(sub { push @results, 'delayed1' }, 100);
    $executor->next_tick(sub { push @results, 'tick2' });
    $executor->schedule_delayed(sub { push @results, 'delayed2' }, 50);

    $executor->run;

    is_deeply(\@results, ['tick1', 'tick2', 'delayed2', 'delayed1'],
        'next_tick callbacks run before delayed timers');
});

# Test schedule_delayed returns unique IDs
subtest('schedule_delayed returns unique IDs', sub {
    my $executor = ScheduledExecutor->new;

    my $id1 = $executor->schedule_delayed(sub { }, 100);
    my $id2 = $executor->schedule_delayed(sub { }, 200);
    my $id3 = $executor->schedule_delayed(sub { }, 300);

    isnt($id1, $id2, 'ID 1 and 2 are different');
    isnt($id2, $id3, 'ID 2 and 3 are different');
    isnt($id1, $id3, 'ID 1 and 3 are different');
});

# Test timer tracking
subtest('timer tracking', sub {
    my $executor = ScheduledExecutor->new;

    $executor->schedule_delayed(sub { }, 100);
    $executor->schedule_delayed(sub { }, 200);

    is($executor->timer_count, 2, 'executor tracks scheduled timers');

    $executor->run;

    is($executor->timer_count, 0, 'executor empty after all timers fire');
});

# Test has_active_timers
subtest('has_active_timers', sub {
    my $executor = ScheduledExecutor->new;

    ok(!$executor->has_active_timers, 'no active timers initially');

    $executor->schedule_delayed(sub { }, 100);

    ok($executor->has_active_timers, 'has active timers after scheduling');

    $executor->run;

    ok(!$executor->has_active_timers, 'no active timers after run completes');
});

# Test should_wait calculation
subtest('should_wait calculation', sub {
    my $executor = ScheduledExecutor->new;

    is($executor->should_wait, 0, 'should_wait is 0 with no timers');

    $executor->schedule_delayed(sub { }, 100);

    my $wait = $executor->should_wait;
    cmp_ok($wait, '>', 0, 'should_wait is positive with pending timer');
    cmp_ok($wait, '<=', 0.1, 'should_wait is <= 100ms (0.1s)');
});
}

# ---- the port's own test, not grey-static's: ScheduledExecutor's changes
# (BENDS.md, "grey-static's concurrency"). Sixty promises a millisecond
# apart, where the simulated clock fell just short of a timer and the run
# loop turned for ever; half under a timeout, which is cancelled when the
# promise resolves; one timer scheduled out of order, and two cancelled.
{
subtest('many timers a millisecond apart, some cancelled, one out of order', sub {
    my $executor = ScheduledExecutor->new;
    my @seen;
    for my $i (1 .. 60) {
        my $p = Promise->delay($i, $i, $executor);
        $p = $p->timeout(100, $executor) if $i % 2;
        $p->then(sub ($v) { push @seen, $v; $v });
    }
    my $late  = $executor->schedule_delayed(sub { push @seen, 'late' }, 200);
    my $early = $executor->schedule_delayed(sub { push @seen, 'early' }, 30);
    ok($executor->cancel_scheduled($late), 'the late timer cancelled');
    ok($executor->cancel_scheduled($late), 'and cancelled again');
    ok(!$executor->cancel_scheduled(99999), 'no timer with that id');
    is($executor->timer_count, 92, 'every timer waiting');
    $executor->run;
    is(scalar @seen, 61, 'sixty promises and the early timer');
    is_deeply([grep { $_ ne 'early' } @seen], [1 .. 60], 'in the order of their delays');
    ok(!$executor->has_active_timers, 'no timer left');
    is($executor->timer_count, 0, 'and none counted');
});
}
say "1..$tests";

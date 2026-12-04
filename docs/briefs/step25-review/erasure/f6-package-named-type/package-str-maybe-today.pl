use v5.42;
use experimental "class";
package Str { sub pad($s) { "[$s]" } } say Str::pad("a"); package Maybe { sub f { 1 } } say Maybe::f();

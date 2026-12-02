use v5.42;
package main { sub helper() { return "Sneak's helper"; } sub Util() { return "Other"; } }
package UNIVERSAL { sub describe($self) { return "any object"; } }

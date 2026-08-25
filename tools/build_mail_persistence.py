#!/usr/bin/env python3
"""Migrate MailStore off the STON file onto PharOfficeStorage core DB.
Persist MailAccount objects directly; announcer/folders are transient."""
from genie import G

g = G()

# --- MailAccount: transient runtime state, lazy folders --------------------
g.method("MailAccount class", """soilTransientInstVars
	"announcer and folders are runtime state, not persisted."
	^ #( announcer folders )""")
g.method("MailAccount", """folders
	^ folders ifNil: [ folders := OrderedCollection new ]""")

# --- MailStore: back it with the core database -----------------------------
# key under which the account collection lives in the core DB root
g.method("MailStore class", "accountsKey\n\t^ #mailAccounts")
g.method("MailStore class", "database\n\t^ PharOfficeStorage core")
g.method("MailStore class", """load
	| store loaded |
	store := self new.
	loaded := false.
	[ store accounts addAll: (self database at: self accountsKey ifAbsent: [ #(  ) ]).
	  loaded := true ]
	on: Error do: [ :e | ].
	(loaded not or: [ store accounts isEmpty ]) ifTrue: [
		"fall back to the legacy STON snapshot if the object DB is unreadable"
		| path |
		path := Smalltalk imageDirectory / 'pharoffice-mail-accounts.ston'.
		path exists ifTrue: [
			[ (path readStreamDo: [ :s | STON fromStream: s ])
				do: [ :d | store accounts add: (MailAccount fromStonDictionary: d) ] ]
			on: Error do: [ :e | ] ] ].
	^ store""")
g.method("MailStore", """save
	self class database at: self class accountsKey put: accounts""")

# addAccount:/removeAccount: already call save; leave them.

# Keep a one-time migration path from the legacy STON file, if present.
g.method("MailStore class", """migrateFromStonIfPresent
	| path dicts store |
	path := Smalltalk imageDirectory / 'pharoffice-mail-accounts.ston'.
	path exists ifFalse: [ ^ 0 ].
	(self database at: self accountsKey ifAbsent: [ nil ]) ifNotNil: [ ^ 0 ].
	dicts := [ path readStreamDo: [ :s | STON fromStream: s ] ] on: Error do: [ :e | ^ 0 ].
	store := self new.
	dicts do: [ :d | store accounts add: (MailAccount fromStonDictionary: d) ].
	store save.
	^ store accounts size""")

g.report()

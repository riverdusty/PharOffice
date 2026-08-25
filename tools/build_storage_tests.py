#!/usr/bin/env python3
"""PharOffice-Storage-Tests + baseline update (Soil dep + Storage package)."""
from genie import G

g = G()
TP = "PharOffice-Storage-Tests"

g.klass("PharOfficeDatabaseTest", "TestCase", TP, ["db", "dir"])
g.method("PharOfficeDatabaseTest", """setUp
	super setUp.
	dir := (FileLocator temp / ('pharoffice-dbtest-' , 99 atRandom printString)) asFileReference.
	dir exists ifTrue: [ dir deleteAll ].
	db := (PharOfficeDatabase name: 'test' directory: dir) open""")
g.method("PharOfficeDatabaseTest", """tearDown
	db ifNotNil: [ db close ].
	dir ifNotNil: [ dir exists ifTrue: [ dir deleteAll ] ].
	super tearDown""")
g.method("PharOfficeDatabaseTest", """testAtPutRoundTrip
	db at: #k put: 'v'.
	self assert: (db at: #k) equals: 'v'""")
g.method("PharOfficeDatabaseTest", """testPersistsAcrossReopen
	db at: #k put: 42.
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	self assert: (db at: #k) equals: 42""")
g.method("PharOfficeDatabaseTest", """testIncrementalCollectionEdit
	db commitDo: [ :root | root at: #xs put: (OrderedCollection with: 'a') ].
	db commitDo: [ :root | (root at: #xs) add: 'b' ].
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	self assert: (db at: #xs) asArray equals: #( 'a' 'b' )""")
g.method("PharOfficeDatabaseTest", """testAtIfAbsent
	self assert: (db at: #missing ifAbsent: [ #default ]) equals: #default""")
g.method("PharOfficeDatabaseTest", """testAssetWriteRead
	| bytes |
	bytes := #[ 1 2 3 4 5 ].
	db writeAsset: 'a.bin' bytes: bytes.
	self assert: (db assetExists: 'a.bin').
	self assert: (db readAssetBytes: 'a.bin') asArray equals: bytes asArray""")
g.method("PharOfficeDatabaseTest", """testAssetLivesUnderAssetsDir
	db writeAsset: 'x.dat' bytes: #[ 9 ].
	self assert: ((db assetReference: 'x.dat') parent basename) equals: 'assets'""")

# --- account persistence via the store ---------------------------------------
g.klass("MailStorePersistenceTest", "TestCase", TP, ["dir", "db"])
g.method("MailStorePersistenceTest", """setUp
	"Use a private database instance, not the shared core, to stay isolated."
	super setUp.
	dir := (FileLocator temp / ('pharoffice-mailstore-' , 99 atRandom printString)) asFileReference.
	dir exists ifTrue: [ dir deleteAll ].
	db := (PharOfficeDatabase name: 'test' directory: dir) open""")
g.method("MailStorePersistenceTest", """tearDown
	db ifNotNil: [ db close ].
	dir ifNotNil: [ dir exists ifTrue: [ dir deleteAll ] ].
	super tearDown""")
g.method("MailStorePersistenceTest", """sampleAccount
	^ MailAccount new
		name: 'Work'; email: 'me@here.org'; incomingProtocol: #imap;
		incomingHost: 'imap.here.org'; incomingPort: 993; incomingSecurity: #ssl;
		incomingUser: 'me'; incomingPassword: 'pw'; outgoingHost: 'smtp.here.org';
		outgoingPort: 465; outgoingSecurity: #ssl; yourself""")
g.method("MailStorePersistenceTest", """testAccountRoundTrip
	| a |
	db at: #accounts put: (OrderedCollection with: self sampleAccount).
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	a := (db at: #accounts) first.
	self assert: a name equals: 'Work'.
	self assert: a incomingPort equals: 993.
	self assert: a incomingSecurity equals: #ssl.
	self assert: a incomingPassword equals: 'pw'""")
g.method("MailStorePersistenceTest", """testTransientRebuildsAfterLoad
	| a |
	db at: #accounts put: (OrderedCollection with: self sampleAccount).
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	a := (db at: #accounts) first.
	self assert: a announcer class equals: Announcer.
	self assert: a folders isEmpty.
	self assert: a inbox name equals: 'INBOX'""")

# ------------------------------------------------------------- baseline update
g.method("BaselineOfPharOffice", """baseline: spec
	<baseline>
	spec for: #common do: [
		spec
			baseline: 'Soil'
			with: [ spec repository: 'github://riverdusty/Soil:fix-1005-windows-writes/src' ].
		spec package: 'PharOffice-Core'.
		spec package: 'PharOffice-Storage' with: [ spec requires: #('Soil') ].
		spec package: 'PharOffice-Mail-Model'
			with: [ spec requires: #('PharOffice-Storage') ].
		spec package: 'PharOffice-Mail-UI'
			with: [ spec requires: #('PharOffice-Core' 'PharOffice-Mail-Model') ].
		spec package: 'PharOffice-Mail-Tests'
			with: [ spec requires: #('PharOffice-Mail-Model') ].
		spec package: 'PharOffice-Core-Tests'
			with: [ spec requires: #('PharOffice-Core' 'PharOffice-Mail-UI') ].
		spec package: 'PharOffice-Storage-Tests'
			with: [ spec requires: #('PharOffice-Storage' 'PharOffice-Mail-Model') ].
		spec group: 'Core' with: #('PharOffice-Core' 'PharOffice-Storage').
		spec group: 'Mail' with: #('PharOffice-Core' 'PharOffice-Storage' 'PharOffice-Mail-Model' 'PharOffice-Mail-UI').
		spec group: 'Tests' with: #('PharOffice-Core-Tests' 'PharOffice-Storage-Tests' 'PharOffice-Mail-Tests').
		spec group: 'default' with: #('Mail' 'Tests') ]""")

g.report()

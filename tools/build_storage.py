#!/usr/bin/env python3
"""PharOffice-Storage: multiple named Soil databases, each self-contained
(its own directory + an assets/ folder for static blobs written to the FS)."""
from genie import G

g = G()
PKG = "PharOffice-Storage"

# ============================================================ PharOfficeDatabase
# One Soil database living under <data>/<name>/ :
#   <name>/db/      Soil files
#   <name>/assets/  static files (attachments, images) written alongside
g.klass("PharOfficeDatabase", "Object", PKG, ["name", "directory", "soil"])
g.method("PharOfficeDatabase", "name\n\t^ name")
g.method("PharOfficeDatabase", "name: aString\n\tname := aString")
g.method("PharOfficeDatabase", "directory\n\t^ directory")
g.method("PharOfficeDatabase", "directory: aFileReference\n\tdirectory := aFileReference asFileReference")
g.method("PharOfficeDatabase", "soil\n\t^ soil")
g.method("PharOfficeDatabase class",
         "name: aString directory: aRef\n\t^ self new name: aString; directory: aRef; yourself")

g.method("PharOfficeDatabase", "dbDirectory\n\t^ directory / 'db'")
g.method("PharOfficeDatabase",
         "assetsDirectory\n\t^ directory / 'assets'")

g.method("PharOfficeDatabase", """open
	| dbDir |
	dbDir := self dbDirectory.
	(dbDir exists and: [ dbDir hasChildren ])
		ifTrue: [ self openExisting ]
		ifFalse: [
			soil := Soil new path: dbDir fullName; yourself.
			soil initializeFilesystem.
			self initializeRoot ].
	self assetsDirectory ensureCreateDirectory.
	^ self""")
g.method("PharOfficeDatabase", """openExisting
	"Reopening a Soil DB on Windows after an unclean shutdown can intermittently
	fail with a #flush: primitive error; retry a few times before giving up."
	| attempts lastError |
	attempts := 0.
	[ attempts < 6 ] whileTrue: [
		attempts := attempts + 1.
		[ soil := Soil new path: self dbDirectory fullName; yourself.
		  soil open.
		  ^ self ]
		on: Error
		do: [ :e |
			lastError := e.
			[ soil ifNotNil: [ soil close ] ] on: Error do: [ :e2 | ].
			(Delay forMilliseconds: 200) wait ] ].
	^ lastError signal""")
g.method("PharOfficeDatabase", """initializeRoot
	| tx |
	tx := soil newTransaction.
	tx root: Dictionary new.
	tx commit""")
g.method("PharOfficeDatabase", """isOpen
	^ soil notNil and: [ soil isOpen ]""")
g.method("PharOfficeDatabase", """close
	"Best-effort: on Windows Soil close can fail flushing an already-durable
	buffer; committed data is safe, so never let close throw."
	soil ifNotNil: [ [ soil close ] on: Error do: [ :e | ] ].
	soil := nil""")
g.method("PharOfficeDatabase", """ensureOpen
	self isOpen ifFalse: [ self open ]""")

# --- transactions -----------------------------------------------------------
g.method("PharOfficeDatabase", """readOnlyDo: aBlock
	"Run aBlock with the persistent root; nothing is written."
	| tx result |
	self ensureOpen.
	tx := soil newTransaction.
	result := aBlock value: tx root.
	tx abort.
	^ result""")
g.method("PharOfficeDatabase", """commitDo: aBlock
	"Run aBlock with the persistent root, marking it dirty, then commit."
	| tx result root |
	self ensureOpen.
	tx := soil newTransaction.
	root := tx root.
	result := aBlock value: root.
	tx markDirty: root.
	tx commit.
	^ result""")

# --- named-root convenience (root is a Dictionary) --------------------------
g.method("PharOfficeDatabase", """at: aKey
	^ self readOnlyDo: [ :root | root at: aKey ifAbsent: [ nil ] ]""")
g.method("PharOfficeDatabase", """at: aKey ifAbsent: aBlock
	^ self readOnlyDo: [ :root | root at: aKey ifAbsent: aBlock ]""")
g.method("PharOfficeDatabase", """at: aKey put: aValue
	self commitDo: [ :root | root at: aKey put: aValue ].
	^ aValue""")
g.method("PharOfficeDatabase", """at: aKey ifAbsentPut: aBlock
	^ self commitDo: [ :root | root at: aKey ifAbsentPut: aBlock ]""")
g.method("PharOfficeDatabase", """removeKey: aKey
	self commitDo: [ :root | root removeKey: aKey ifAbsent: [ ] ]""")

# --- static assets on the filesystem ----------------------------------------
g.method("PharOfficeDatabase", """assetReference: aFilename
	^ self assetsDirectory / aFilename""")
g.method("PharOfficeDatabase", """assetExists: aFilename
	^ (self assetReference: aFilename) exists""")
g.method("PharOfficeDatabase", """writeAsset: aFilename bytes: aByteArray
	| ref |
	self assetsDirectory ensureCreateDirectory.
	ref := self assetReference: aFilename.
	ref binaryWriteStreamDo: [ :s | s nextPutAll: aByteArray ].
	^ aFilename""")
g.method("PharOfficeDatabase", """readAssetBytes: aFilename
	^ (self assetReference: aFilename) binaryReadStreamDo: [ :s | s upToEnd ]""")
g.method("PharOfficeDatabase", """deleteAsset: aFilename
	| ref |
	ref := self assetReference: aFilename.
	ref exists ifTrue: [ ref delete ]""")

g.method("PharOfficeDatabase", """printOn: aStream
	aStream nextPutAll: 'PharOfficeDatabase('; nextPutAll: (name ifNil: [ '?' ]); nextPut: $)""")

# ============================================================= PharOfficeStorage
# Facade / registry over the set of named databases.
g.klass("PharOfficeStorage", "Object", PKG)
g.evp("PharOfficeStorage Databases classVar",
      "PharOfficeStorage addClassVarNamed: #Databases. true")
g.method("PharOfficeStorage class", """dataDirectory
	"Root folder that holds one subdirectory per database."
	^ (Smalltalk imageDirectory / 'pharoffice-data') ensureCreateDirectory""")
g.method("PharOfficeStorage class", """databases
	^ Databases ifNil: [ Databases := Dictionary new ]""")
g.method("PharOfficeStorage class", """databaseNamed: aSymbol
	^ self databases at: aSymbol ifAbsentPut: [
		(PharOfficeDatabase name: aSymbol asString directory: (self dataDirectory / aSymbol asString))
			open ]""")
g.method("PharOfficeStorage class", "core\n\t^ self databaseNamed: #core")
g.method("PharOfficeStorage class", "mail\n\t^ self databaseNamed: #mail")
g.method("PharOfficeStorage class", """closeAll
	Databases ifNotNil: [ Databases valuesDo: [ :db | db close ] ].
	Databases := nil""")
g.method("PharOfficeStorage class", """reset
	self closeAll""")

g.report()

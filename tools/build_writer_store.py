#!/usr/bin/env python3
"""PharOffice-Writer persistence: Soil docs library first, Fuel snapshot as the
fallback (per the user's call). Everything stored is the plain-data portable
form from WriterTextCodec -- never a live Text (which crashes Soil/Fuel on
materialise). Individual documents also save/open as Fuel `.paw` files.
"""
from genie import G

g = G()
PKG = "PharOffice-Writer-Model"

# ------------------------------------------------ document file I/O (Fuel) ----
g.method("WriterDocument", """saveToFile: aReference
	"Write this document to a Fuel `.paw` file (plain-data portable form)."
	| ref |
	ref := aReference asFileReference.
	FLSerializer serialize: self asPortable toFileNamed: ref fullName.
	filePath := ref.
	self markClean.
	^ ref""")

g.method("WriterDocument class", """fromFile: aReference
	| ref dict doc |
	ref := aReference asFileReference.
	dict := FLMaterializer materializeFromFileNamed: ref fullName.
	doc := self fromPortable: dict.
	doc filePath: ref.
	^ doc""")

# ----------------------------------------------------------------- store ------
g.klass("WriterStore", "Object", PKG, slots=["documents"])

g.method("WriterStore class", "documentsKey\n\t^ #writerDocuments")
g.method("WriterStore class", """database
	^ PharOfficeStorage databaseNamed: #docs""")
g.method("WriterStore class", """fallbackFile
	^ Smalltalk imageDirectory / 'pharoffice-writer-docs.fuel'""")

g.evp("WriterStore Default classvar",
      "WriterStore class instanceVariableNames: ''. WriterStore addClassVarNamed: #Default. true")
g.method("WriterStore class", """default
	^ Default ifNil: [ Default := self load ]""")
g.method("WriterStore class", """reset
	Default := nil""")

g.method("WriterStore class", """load
	"Load the document library. Soil first; on failure fall back to the Fuel
	snapshot. Stored values are portable plain-data dicts -> decode each."
	| store portables loaded |
	store := self new.
	portables := nil.
	loaded := false.
	[ portables := self database at: self documentsKey ifAbsent: [ #(  ) ].
	  loaded := true ]
		on: Error
		do: [ :e | ].
	(loaded not or: [ portables isNil ]) ifTrue: [
		portables := self loadFallback ].
	(portables ifNil: [ #(  ) ]) do: [ :dict |
		[ store documents add: (WriterDocument fromPortable: dict) ]
			on: Error do: [ :e | ] ].
	^ store""")

g.method("WriterStore class", """loadFallback
	| ref |
	ref := self fallbackFile.
	ref exists ifFalse: [ ^ #(  ) ].
	^ [ FLMaterializer materializeFromFileNamed: ref fullName ]
		on: Error do: [ :e | #(  ) ]""")

g.method("WriterStore", """initialize
	super initialize.
	documents := OrderedCollection new""")

g.method("WriterStore", """documents
	^ documents""")

g.method("WriterStore", """documentWithId: anId
	^ documents detect: [ :d | d id = anId ] ifNone: [ nil ]""")

g.method("WriterStore", """save: aDocument
	"Upsert by id, then persist the whole library."
	| existing |
	existing := self documentWithId: aDocument id.
	existing
		ifNil: [ documents add: aDocument ]
		ifNotNil: [ existing == aDocument ifFalse: [
			documents replaceAll: existing with: aDocument ] ].
	aDocument markClean.
	self persist.
	^ aDocument""")

g.method("WriterStore", """remove: aDocument
	documents removeAllSuchThat: [ :d | d id = aDocument id ].
	self persist""")

g.method("WriterStore", """portables
	^ documents collect: [ :d | d asPortable ]""")

g.method("WriterStore", """persist
	"Write to Soil; always also refresh the Fuel snapshot as a durable fallback."
	| portables |
	portables := self portables asArray.
	[ self class database at: self class documentsKey put: portables ]
		on: Error do: [ :e | ].
	self persistFallback: portables""")

g.method("WriterStore", """persistFallback: portables
	[ FLSerializer serialize: portables toFileNamed: self class fallbackFile fullName ]
		on: Error do: [ :e | ]""")

g.report()

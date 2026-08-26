#!/usr/bin/env python3
"""PharOffice-side ODF tests: Text -> .odt (export) -> WriterDocument (open).
The FULL formatted round-trip (emphasis/colour/font/alignment survive) is the
POD session's test, gated on PODTextDocument>>asPharoText. Here we assert the
wire works today: a valid .odt is produced and re-opened with text + title."""
from genie import G

g = G()
TPKG = "PharOffice-Writer-Tests"

g.klass("WriterOdtTest", "TestCase", TPKG)

g.method("WriterOdtTest", """tempOdt
	^ (FileLocator temp / ('writer-odt-' , UUID new asString36 , '.odt')) asFileReference""")

g.method("WriterOdtTest", """sampleDoc
	| doc |
	doc := WriterDocument new title: 'Odt Sample'.
	doc setBody: ('The quick brown fox' asText
		addAttribute: TextEmphasis bold from: 1 to: 3;
		addAttribute: (TextColor color: Color red) from: 11 to: 15;
		yourself).
	^ doc""")

g.method("WriterOdtTest", """testExportProducesValidOdtZip
	| ref |
	ref := self tempOdt.
	[ self sampleDoc exportOdtTo: ref.
	  self assert: ref exists.
	  self assert: ref size > 0.
	  self assert: (ref binaryReadStreamDo: [ :s | s next: 2 ]) asArray equals: #( 80 75 ) "PK zip header" ]
		ensure: [ ref ensureDelete ]""")

g.method("WriterOdtTest", """testExportOdtToForcesOdtAndReturnsRef
	| ref result |
	ref := self tempOdt.
	[ result := self sampleDoc exportOdtTo: ref.
	  self assert: result equals: ref asFileReference.
	  self assert: ref extension equals: 'odt' ]
		ensure: [ ref ensureDelete ]""")

g.method("WriterOdtTest", """testPodCanReadWhatWriterWrote
	| ref pod |
	ref := self tempOdt.
	[ self sampleDoc exportOdtTo: ref.
	  pod := PODDocument fromFile: ref.
	  self assert: pod class equals: PODTextDocument.
	  self assert: pod text equals: 'The quick brown fox'.
	  self assert: pod metadata title equals: 'Odt Sample' ]
		ensure: [ ref ensureDelete ]""")

g.method("WriterOdtTest", """testOpenOdtRoundTripsTextAndTitle
	| ref doc |
	ref := self tempOdt.
	[ self sampleDoc exportOdtTo: ref.
	  doc := WriterDocument openOdt: ref.
	  self assert: doc title equals: 'Odt Sample'.
	  self assert: doc plainText equals: 'The quick brown fox'.
	  self deny: doc isDirty.
	  self assert: doc filePath isNil "ODF is interchange; internal .paw binding untouched" ]
		ensure: [ ref ensureDelete ]""")

g.method("WriterOdtTest", """testOpenOdtFallsBackToBasenameWhenUntitled
	| ref doc |
	ref := self tempOdt.
	[ PODTextDocument saveText: 'no title here' toFile: ref.
	  doc := WriterDocument openOdt: ref.
	  self assert: doc title equals: ref basenameWithoutExtension.
	  self assert: doc plainText equals: 'no title here' ]
		ensure: [ ref ensureDelete ]""")

g.report()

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

# --- full-fidelity round trips (require POD's asPharoText, now present) --------
g.method("WriterOdtTest", """testFormattedRoundTripSurvives
	"Now that POD provides asPharoText, a full Text->odt->WriterDocument round-trip
	must preserve emphasis, colour and font (family + size)."
	| ref back font |
	ref := self tempOdt.
	[ (WriterDocument new title: 'Rich';
		setBody: ('Bold Ital Undr Red Big' asText
			addAttribute: TextEmphasis bold from: 1 to: 4;
			addAttribute: TextEmphasis italic from: 6 to: 9;
			addAttribute: TextEmphasis underlined from: 11 to: 14;
			addAttribute: (TextColor color: Color red) from: 16 to: 18;
			addAttribute: (TextFontReference toFont: (LogicalFont familyName: 'Arial' pointSize: 24)) from: 20 to: 22;
			yourself);
		yourself) exportOdtTo: ref.
	  back := WriterDocument openOdt: ref.
	  self assert: (((back body attributesAt: 2) detect: [ :a | a isKindOf: TextEmphasis ]) emphasisCode) equals: 1.
	  self assert: (((back body attributesAt: 7) detect: [ :a | a isKindOf: TextEmphasis ]) emphasisCode) equals: 2.
	  self assert: (((back body attributesAt: 12) detect: [ :a | a isKindOf: TextEmphasis ]) emphasisCode) equals: 4.
	  self assert: ((back body attributesAt: 17) anySatisfy: [ :a | (a isKindOf: TextColor) and: [ a color = Color red ] ]).
	  font := (back body attributesAt: 21) detect: [ :a | a isKindOf: TextFontReference ] ifNone: [ nil ].
	  self assert: font notNil.
	  self assert: font font familyName equals: 'Arial'.
	  self assert: font font pointSize equals: 24 ]
		ensure: [ ref ensureDelete ]""")

g.method("WriterOdtTest", """testAlignmentRoundTripSurvives
	| ref s back c ri |
	ref := self tempOdt.
	s := (String cr join: #( 'left para' 'centre para' 'right para' )).
	[ (WriterDocument new
		setBody: (s asText
			addAttribute: TextAlignment centered from: (s indexOfSubCollection: 'centre') to: (s indexOfSubCollection: 'centre') + 5;
			addAttribute: TextAlignment rightFlush from: (s indexOfSubCollection: 'right') to: (s indexOfSubCollection: 'right') + 4;
			yourself);
		yourself) exportOdtTo: ref.
	  back := WriterDocument openOdt: ref.
	  c := back body string indexOfSubCollection: 'centre'.
	  ri := back body string indexOfSubCollection: 'right'.
	  self assert: ((back body attributesAt: c) anySatisfy: [ :a | (a isKindOf: TextAlignment) and: [ a alignment = TextAlignment centered alignment ] ]).
	  self assert: ((back body attributesAt: ri) anySatisfy: [ :a | (a isKindOf: TextAlignment) and: [ a alignment = TextAlignment rightFlush alignment ] ]) ]
		ensure: [ ref ensureDelete ]""")

g.report()

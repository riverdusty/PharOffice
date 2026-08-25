#!/usr/bin/env python3
"""Register Writer in the PharOffice launcher + world menu, and add tests."""
from genie import G

g = G()

# --- register the app ---------------------------------------------------------
g.method("PharOffice class", """registerBuiltInApps
	(Smalltalk includesKey: #MailApplication) ifTrue: [
			Apps add: (PharOfficeApp
					 key: #mail
					 name: 'Mail'
					 description: 'POP3 / SMTP email client'
					 iconName: #mail
					 open: [ (Smalltalk at: #MailApplication) open ]) ].
	(Smalltalk includesKey: #WriterApplication) ifTrue: [
			Apps add: (PharOfficeApp
					 key: #writer
					 name: 'Writer'
					 description: 'Rich text editor'
					 iconName: #edit
					 open: [ (Smalltalk at: #WriterApplication) open ]) ]""")

g.evp("reset registry", "PharOffice reset. (PharOffice apps collect: [ :a | a name ]) asArray printString")

# --- tests: codec -------------------------------------------------------------
TPKG = "PharOffice-Writer-Tests"
g.klass("WriterTextCodecTest", "TestCase", TPKG)

g.method("WriterTextCodecTest", """sampleText
	| t |
	t := 'Hello brave world' asText.
	t addAttribute: TextEmphasis bold from: 1 to: 5.
	t addAttribute: (TextColor color: Color red) from: 7 to: 11.
	t addAttribute: (TextFontReference toFont: (LogicalFont familyName: 'Source Sans Pro' pointSize: 18)) from: 13 to: 17.
	^ t""")

g.method("WriterTextCodecTest", """testRoundTripPreservesRuns
	| t back |
	t := self sampleText.
	back := WriterTextCodec decode: (WriterTextCodec encode: t).
	self assert: back string equals: t string.
	self assert: back runs equals: t runs""")

g.method("WriterTextCodecTest", """testPortableIsPlainData
	"The portable form must contain no live Text/font/colour objects."
	| dict |
	dict := WriterTextCodec encode: self sampleText.
	self assert: (dict at: #string) class equals: ByteString.
	(dict at: #runs) do: [ :spec |
		(spec at: 3) do: [ :desc |
			self assert: (desc first isKindOf: Symbol).
			desc do: [ :part |
				self assert: (part isString or: [ part isSymbol or: [ part isNumber ] ]) ] ] ]""")

g.method("WriterTextCodecTest", """testEmptyText
	| back |
	back := WriterTextCodec decode: (WriterTextCodec encode: Text new).
	self assert: back string isEmpty""")

g.method("WriterTextCodecTest", """testAlignmentRoundTrips
	| t back |
	t := 'centered' asText.
	t addAttribute: TextAlignment centered from: 1 to: 8.
	back := WriterTextCodec decode: (WriterTextCodec encode: t).
	self assert: ((back attributesAt: 3) anySatisfy: [ :a | (a isKindOf: TextAlignment) and: [ a alignment = 2 ] ])""")

# --- tests: document ----------------------------------------------------------
g.klass("WriterDocumentTest", "TestCase", TPKG)

g.method("WriterDocumentTest", """testNewDocumentDefaults
	| doc |
	doc := WriterDocument new.
	self assert: doc title equals: 'Untitled'.
	self deny: doc isDirty.
	self assert: doc characterCount equals: 0""")

g.method("WriterDocumentTest", """testBodyMarksDirty
	| doc |
	doc := WriterDocument new.
	doc body: 'hi' asText.
	self assert: doc isDirty""")

g.method("WriterDocumentTest", """testWordCount
	| doc |
	doc := WriterDocument new.
	doc setBody: 'the quick brown fox' asText.
	self assert: doc wordCount equals: 4""")

g.method("WriterDocumentTest", """testPortableRoundTrip
	| doc back |
	doc := WriterDocument new title: 'Memo'.
	doc setBody: ('Bold' asText addAttribute: TextEmphasis bold from: 1 to: 4; yourself).
	back := WriterDocument fromPortable: doc asPortable.
	self assert: back title equals: 'Memo'.
	self assert: back plainText equals: 'Bold'.
	self deny: back isDirty.
	self assert: ((back body attributesAt: 2) anySatisfy: [ :a | a isKindOf: TextEmphasis ])""")

g.method("WriterDocumentTest", """testFileRoundTrip
	| doc ref back |
	ref := (FileLocator temp / ('writer-test-' , UUID new asString36 , '.paw')) asFileReference.
	[ doc := WriterDocument new title: 'FileDoc'.
	  doc setBody: ('Red' asText addAttribute: (TextColor color: Color red) from: 1 to: 3; yourself).
	  doc saveToFile: ref.
	  back := WriterDocument fromFile: ref.
	  self assert: back plainText equals: 'Red'.
	  self assert: back filePath notNil.
	  self assert: ((back body attributesAt: 2) anySatisfy: [ :a | a isKindOf: TextColor ]) ]
		ensure: [ ref ensureDelete ]""")

g.report()

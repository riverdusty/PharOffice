Class {
	#name : 'WriterDocumentTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Writer-Tests',
	#package : 'PharOffice-Writer-Tests'
}

{ #category : 'as yet unclassified' }
WriterDocumentTest >> testBodyMarksDirty [

	| doc |
	doc := WriterDocument new.
	doc body: 'hi' asText.
	self assert: doc isDirty
]

{ #category : 'as yet unclassified' }
WriterDocumentTest >> testFileRoundTrip [

	| doc ref back |
	ref := (FileLocator temp / ('writer-test-' , UUID new asString36 , '.paw')) asFileReference.
	[
		doc := WriterDocument new title: 'FileDoc'.
		doc setBody: ('Red' asText
				 addAttribute: (TextColor color: Color red) from: 1 to: 3;
				 yourself).
		doc saveToFile: ref.
		back := WriterDocument fromFile: ref.
		self assert: back plainText equals: 'Red'.
		self assert: back filePath notNil.
		self assert: ((back body attributesAt: 2) anySatisfy: [ :a | a isKindOf: TextColor ]) ] ensure: [ ref ensureDelete ]
]

{ #category : 'as yet unclassified' }
WriterDocumentTest >> testNewDocumentDefaults [

	| doc |
	doc := WriterDocument new.
	self assert: doc title equals: 'Untitled'.
	self deny: doc isDirty.
	self assert: doc characterCount equals: 0
]

{ #category : 'as yet unclassified' }
WriterDocumentTest >> testPortableRoundTrip [

	| doc back |
	doc := WriterDocument new title: 'Memo'.
	doc setBody: ('Bold' asText
			 addAttribute: TextEmphasis bold from: 1 to: 4;
			 yourself).
	back := WriterDocument fromPortable: doc asPortable.
	self assert: back title equals: 'Memo'.
	self assert: back plainText equals: 'Bold'.
	self deny: back isDirty.
	self assert: ((back body attributesAt: 2) anySatisfy: [ :a | a isKindOf: TextEmphasis ])
]

{ #category : 'as yet unclassified' }
WriterDocumentTest >> testWordCount [

	| doc |
	doc := WriterDocument new.
	doc setBody: 'the quick brown fox' asText.
	self assert: doc wordCount equals: 4
]
